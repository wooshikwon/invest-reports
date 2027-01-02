// @ts-nocheck
import { homeAsk } from "../shared/account";
import { homeHeld, why } from "../shared/homefeed";
import { surface } from "./chat-screen";
// 대화의 말과 화면, 요청 하나의 진행을 맡는다. 음성 모드(`chat-voice.ts`)와 글 모드(`chat-text.ts`)가 함께 쓴다.
// 요청(open, hear, say, press)은 `id`를 붙여 보내고 `stage`가 `done`이 될 때까지 `EVERY`마다 상태를 받는다. 답을 받지 못하면 같은 `id`로 다시 보내므로 서버는 한 번만 실행한다.
const EVERY = 700, WATCH = 4000, LATE = 30000, TRIES = 4;
const pause = (ms) => new Promise((done) => setTimeout(done, ms));
const late = () => pause(LATE).then(() => { throw new Error(504); });

// `view()`는 지금 모드다. 모드는 요청을 시작할 때 `begin(run)`, 소리가 올 때 `sound(run, sounds)`, 상태가 바뀔 때 `draw()`, 끝났을 때 `end(run)`을 받는다. `voice`가 참인 모드의 요청에만 소리가 온다.
// `run`은 마지막 요청이다. `state`는 받은 상태, `text`와 `photos`는 미리 그릴 내 말과 붙인 사진, `lost`는 답을 받지 못한 이유, `again`은 다시 보내는 함수다.
// 말과 화면은 보고 있는 대화(`talk`) 하나의 것만 갖는다. `title`은 그 대화의 제목이고, 새 대화이거나 서버가 제목을 짓는 중이면 빈 글, 아직 받지 못했으면 `null`이다. `talk`이 `null`이면 서버가 `page`(대화를 연 화면)에서 하던 대화를 고르고, 0이면 첫 말을 보낼 때 새 대화가 생긴다. 대화를 바꾸면 `age`가 늘어, 앞 대화에서 늦게 온 답을 버린다.
export function conversation({ signal, feed, view, page, deny }) {
  const turns = new Map(), screens = new Map();
  let rev = 0, more = false, asking = null, edited = null, undoing = "", age = 0, watching = 0;
  const core = {
    run: null, talk: null, title: null, unread: false, jobs: [], deck: [], screens, notes: new Map(),
    turns: () => [...turns.values()].sort((a, b) => a.id - b.id),
    busy: () => !!core.run && !core.run.done,
    // 멈출 수 있는 부탁을 처리하고 있으면 참이고, 서버가 아직 받지 않았거나 멈춰 달라고 이미 보냈으면 `stopping`이다. 대화를 여는 요청과 서버에 닿지 못한 요청은 멈출 것이 없다.
    working: () => core.busy() && core.run.kind !== "open" && !core.run.lost && core.run.state?.stage !== "speak" && (core.run.state && !core.run.stopping ? true : "stopping"),
    // 사용자가 값을 고친 화면 가운데 마지막 것. 서버가 새로 보낸 화면은 고치지 않은 것이 된다.
    edited: () => (edited && screens.has(edited) ? core.shown(edited) : null),
    shown: (id) => ({ id, data: structuredClone(screens.get(id).data) }),
  };
  const build = ({ id, title, messages }) => {
    const { surfaceId, components, dataModel } = messages[0].createSurface;
    const screen = { id, title, data: structuredClone(dataModel) };
    screens.get(id)?.stop();
    Object.assign(screen, surface(components, screen.data, {
      edit: () => { edited = id; },
      press: (action, text) => {
        if (!core.busy()) core.send({ kind: "press", action: { surfaceId, timestamp: new Date().toISOString().replace(/\.\d+/, ""), ...action }, screen: core.shown(id) }, { text });
      },
      say: (text) => view().fill?.(text),
    }));
    if (edited === id) edited = null;
    screens.set(id, screen);
  };
  const leave = () => { clearTimeout(watching); screens.forEach((screen) => screen.stop()); };
  signal.addEventListener("abort", leave);
  // 받은 말과 화면을 더한다. `whole`이 아니면 가진 말보다 앞의 말은 버린다. 어느 말에도 없고 넘길 화면(`deck`)에도 없는 화면은 지운다. 이번에 되돌려진 말을 돌려준다.
  const take = (value, whole) => {
    const first = whole ? 0 : Math.min(...turns.keys()), undone = [];
    for (const turn of value.turns) {
      const old = turns.get(turn.id);
      if (turn.id < first && !old && turns.size || old?.rev > turn.rev) continue;
      if (old && turn.changes.some((one) => one.undone && !old.changes.find(({ id }) => id === one.id)?.undone)) undone.push(turn);
      turns.set(turn.id, turn);
    }
    value.screens.filter(({ messages }) => messages).forEach(build);
    if (value.deck) core.deck = value.deck.filter((id) => screens.has(id));
    if (value.rev > rev) rev = value.rev;
    if (whole) more = value.more;
    if (value.stage) [core.talk, core.title, core.unread, core.jobs] = [value.talk ?? (core.talk || 0), value.title ?? null, value.unread, value.jobs ?? []];
    follow();
    const used = new Set([...core.deck, ...core.turns().map(({ screen }) => screen)]);
    [...screens.entries()].filter(([id]) => !used.has(id)).forEach(([id, screen]) => { screen.stop(); screens.delete(id); });
    return undone;
  };
  // 맡긴 일을 하고 있거나 서버가 대화의 제목을 짓는 동안에는 `WATCH`마다 진행 글과 결과, 제목을 받는다.
  const follow = () => {
    clearTimeout(watching);
    if (core.jobs.length || core.talk && core.title === "") watching = setTimeout(() => (signal.aborted || document.hidden ? 0 : core.renew().then(follow)), WATCH);
  };
  const once = (body) => homeAsk("/chat", body);
  core.ask = once;
  const gone = (run) => signal.aborted || core.run !== run, moved = (was) => signal.aborted || age !== was;
  // 답을 받을 때까지 보낸다. `TRIES`번 받지 못하면 이유를 보이고 다시 보내기를 기다린다. 요청의 형식이 틀렸거나 미니 앱을 연 지 하루가 지났으면 다시 보내지 않는다.
  const reach = async (run, body) => {
    for (let tries = 1; ; tries++) {
      try { return await Promise.race([once(body), late()]); }
      catch (error) {
        if (gone(run)) return null;
        if (/^4|^stale$/.test(error.message)) throw error;
        if (tries % TRIES) await pause(1000 * 2 ** (tries % TRIES - 1));
        else {
          run.lost = why(error);
          const asked = new Promise((done) => (run.again = done));
          view().draw();
          await asked;
          [run.lost, run.again] = ["", null];
          if (!gone(run)) view().draw();
        }
        if (gone(run)) return null;
      }
    }
  };
  core.send = async (body, { text = "", photos = [], id = crypto.randomUUID(), state = null } = {}) => {
    const run = { id, kind: body.kind, text, photos, voice: view().voice, got: 0, state: null, undone: [], lost: "", again: null, done: false };
    const was = age;
    core.run = run;
    view().begin(run);
    view().draw();
    try {
      let whole = !rev, last = state ?? await reach(run, { ...body, id, rev, ...(body.kind === "state" ? {} : { voice: run.voice, talk: core.talk, page }) });
      for (;;) {
        if (gone(run)) return;
        if (!last) return deny();
        const fresh = last.sounds.filter(({ n }) => n >= run.got).sort((a, b) => a.n - b.n);
        if (fresh.length) run.got = fresh.at(-1).n + 1;
        run.undone.push(...take(last, whole));
        run.state = last;
        run.done = last.stage === "done";
        view().draw();
        if (fresh.length && run.voice) view().sound(run, fresh);
        // 마지막 소리까지 받았다고 알려 서버의 소리를 지운다.
        if (run.done && fresh.length) once({ kind: "state", id, rev, got: run.got }).then((value) => { if (value && !moved(was)) take(value, false); }, () => {});
        if (run.done) break;
        await pause(EVERY);
        if (gone(run)) return;
        whole = !rev;
        last = await reach(run, { kind: "state", id, rev, got: run.got });
      }
      if (run.state.changed || (run.kind === "open" && homeHeld()?.unread)) feed.load();
    } catch (error) {
      if (gone(run)) return;
      [run.done, run.lost] = [true, error.said || why(error)];
      view().draw();
    }
    // 처리하는 동안 화면을 떠났다가 다시 열면, 답이 없는 마지막 말의 요청을 이어서 받는다.
    const last = core.turns().at(-1);
    if (run.kind === "open" && !run.lost && last?.who === "user") return core.send({ kind: "state", got: 0 }, { id: last.request });
    view().end(run);
  };
  // 상태를 한 번 받아 바뀐 말을 그린다. 다른 요청을 처리하는 동안에는 그 요청이 받는다.
  core.renew = async () => {
    const { run } = core, was = age;
    if (!run?.done) return;
    const value = await once({ kind: "state", id: run.id, rev, got: run.got }).catch(() => null);
    if (!value || moved(was)) return;
    take(value, false);
    view().draw();
  };
  // 다른 대화(`talk`)를 연다. 0이면 새 대화다. 앞 대화의 부탁은 서버가 이어 처리하고, 그 대화를 다시 열면 이어서 받는다.
  core.open = (talk) => {
    age += 1;
    leave();
    [turns, screens, core.notes].forEach((held) => held.clear());
    [core.talk, core.title, core.deck, core.jobs, rev, more, asking, edited] = [talk, talk ? null : "", [], [], 0, false, null, null];
    return core.send({ kind: "open" });
  };
  // 대화의 목록. 마지막 말이 새것부터다.
  core.talks = () => once({ kind: "talks" }).then((value) => value.talks);
  // 대화를 지우고 남은 목록을 받는다.
  core.drop = (talk) => once({ kind: "drop", talk }).then((value) => value.talks);
  // 앞의 말 30개를 받는다.
  core.past = () => {
    if (!more || asking) return asking;
    const was = age, asked = once({ kind: "history", before: Math.min(...turns.keys()) }).then((value) => {
      if (!value || moved(was)) return;
      take(value, true);
      view().draw();
    }, () => {}).finally(() => { if (asking === asked) asking = null; });
    return (asking = asked);
  };
  // 처리하고 있는 부탁을 멈춘다. 멈춘 답은 그 부탁의 상태를 받을 때 함께 온다. 서버에 닿지 못했으면 다시 누를 수 있게 한다.
  core.stop = () => {
    const { run } = core;
    if (core.working() !== true) return;
    run.stopping = true;
    view().draw();
    once({ kind: "stop", id: run.id, rev, got: run.got }).catch(() => { run.stopping = false; if (!gone(run)) view().draw(); });
  };
  const note = (id, text) => { core.notes.set(id, text); view().draw(); };
  // 말 하나에서 바꾼 것을 모두 되돌린다. 되돌리지 못한 이유는 그 말에 적는다(`notes`).
  core.undo = async (request) => {
    if (undoing === request) return;
    undoing = request;
    const was = age;
    if (core.notes.delete(request)) view().draw();
    try {
      const value = await once({ kind: "undo", id: request, rev });
      if (!value || moved(was)) return;
      take(value, false);
      if (core.run.id === request) core.run.state = { ...core.run.state, changes: value.changes };
      view().draw();
      feed.load();
    } catch (error) { if (!moved(was)) note(request, error.said || why(error)); }
    finally { undoing = ""; }
  };
  return core;
}

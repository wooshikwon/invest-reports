// @ts-nocheck
import { homeAsk } from "../shared/account";
import { homeHeld, why } from "../shared/homefeed";
import { surface } from "./chat-screen";
// 대화의 말과 화면, 요청 하나의 진행을 맡는다. 음성 모드(`chat-voice.ts`)와 글 모드(`chat-text.ts`)가 함께 쓴다.
// 요청(open, hear, say, press)은 `id`를 붙여 보내고 `stage`가 `done`이 될 때까지 `EVERY`마다 상태를 받는다. 답을 받지 못하면 같은 `id`로 다시 보내므로 서버는 한 번만 실행한다.
const EVERY = 700, LATE = 30000, TRIES = 4;
const pause = (ms) => new Promise((done) => setTimeout(done, ms));
const late = () => pause(LATE).then(() => { throw new Error(504); });

// `view()`는 지금 모드다. 모드는 요청을 시작할 때 `begin(run)`, 소리가 올 때 `sound(run, sounds)`, 상태가 바뀔 때 `draw()`, 끝났을 때 `end(run)`을 받는다. `voice`가 참인 모드의 요청에만 소리가 온다.
// `run`은 마지막 요청이다. `state`는 받은 상태, `text`는 미리 그릴 내 말, `lost`는 답을 받지 못한 이유, `again`은 다시 보내는 함수다.
export function conversation({ signal, feed, view, deny }) {
  const turns = new Map(), screens = new Map();
  let rev = 0, more = false, asking = null, edited = null, undoing = "";
  const core = {
    run: null, deck: [], screens, notes: new Map(),
    turns: () => [...turns.values()].sort((a, b) => a.id - b.id),
    busy: () => !!core.run && !core.run.done,
    // 사용자가 값을 고친 화면 가운데 마지막 것. 서버가 새로 보낸 화면은 고치지 않은 것이 된다.
    edited: () => (edited && screens.has(edited) ? core.shown(edited) : null),
    shown: (id) => ({ id, data: structuredClone(screens.get(id).data) }),
  };
  const build = ({ id, title, messages }) => {
    const { surfaceId, components, dataModel } = messages[0].createSurface;
    const screen = { id, title, data: structuredClone(dataModel) };
    screen.node = surface(components, screen.data, {
      edit: () => { edited = id; },
      press: (action, text) => {
        if (!core.busy()) core.send({ kind: "press", action: { surfaceId, timestamp: new Date().toISOString().replace(/\.\d+/, ""), ...action }, screen: core.shown(id) }, { text });
      },
    });
    if (edited === id) edited = null;
    screens.set(id, screen);
  };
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
    const used = new Set([...core.deck, ...core.turns().map(({ screen }) => screen)]);
    [...screens.keys()].forEach((id) => used.has(id) || screens.delete(id));
    return undone;
  };
  const once = (body) => homeAsk("/chat", body);
  const gone = (run) => signal.aborted || core.run !== run;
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
  core.send = async (body, { text = "", id = crypto.randomUUID(), state = null } = {}) => {
    const run = { id, kind: body.kind, text, voice: view().voice, got: 0, state: null, undone: [], lost: "", again: null, done: false };
    core.run = run;
    view().begin(run);
    view().draw();
    try {
      let whole = !rev, last = state ?? await reach(run, { ...body, id, rev, ...(body.kind === "state" ? {} : { voice: run.voice }) });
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
        if (run.done && fresh.length) once({ kind: "state", id, rev, got: run.got }).then((value) => { if (value && !signal.aborted) take(value, false); }, () => {});
        if (run.done) break;
        await pause(EVERY);
        if (gone(run)) return;
        whole = !rev;
        last = await reach(run, { kind: "state", id, rev, got: run.got });
      }
      if (run.state.changed || (run.kind === "open" && homeHeld()?.asks)) feed.load();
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
    const run = core.run;
    if (!run?.done) return;
    const value = await once({ kind: "state", id: run.id, rev, got: run.got }).catch(() => null);
    if (!value || signal.aborted) return;
    take(value, false);
    view().draw();
  };
  // 앞의 말 30개를 받는다.
  core.past = () => {
    if (!more || asking) return asking;
    return (asking = once({ kind: "history", before: Math.min(...turns.keys()) }).then((value) => {
      if (!value || signal.aborted) return;
      take(value, true);
      view().draw();
    }, () => {}).finally(() => { asking = null; }));
  };
  const note = (id, text) => { core.notes.set(id, text); view().draw(); };
  // 말 하나에서 바꾼 것을 모두 되돌린다. 되돌리지 못한 이유는 그 말에 적는다(`notes`).
  core.undo = async (request) => {
    if (undoing === request) return;
    undoing = request;
    if (core.notes.delete(request)) view().draw();
    try {
      const value = await once({ kind: "undo", id: request, rev });
      if (signal.aborted || !value) return;
      take(value, false);
      if (core.run.id === request) core.run.state = { ...core.run.state, changes: value.changes };
      view().draw();
      feed.load();
    } catch (error) { if (!signal.aborted) note(request, error.said || why(error)); }
    finally { undoing = ""; }
  };
  // 물음의 답을 고른다. 홈과 텔레그램에서 답할 때와 같은 기록이 바뀐다.
  core.answer = async ({ request, question }, choice) => {
    const done = await feed.act({ action: "answer", id: question.id, choice });
    if (signal.aborted) return;
    if (done !== true) return note(request, "답을 적지 못했어요. 다시 눌러 주세요.");
    core.notes.delete(request);
    return core.renew();
  };
  return core;
}

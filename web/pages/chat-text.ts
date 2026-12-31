// @ts-nocheck
import { changed, el, rich, sources } from "./chat-screen";
import { feelPress } from "../shared/telegram";
// 글 모드. 아래가 최신이고, 내 말은 오른쪽 말풍선에, 답은 왼쪽에 쓴다. 화면이 없는 물음과 먼저 보낸 제안은 옅은 상자에 담는다. 날이 바뀌는 곳에 날짜를 쓴다.
// 말마다 글, A2UI 화면, 물음의 답 단추, 바뀐 것, 출처를 차례로 둔다. 같은 화면이 여러 말에 있으면 마지막 말에만 둔다.
const MIC = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.5a3 3 0 0 1 3 3v5a3 3 0 0 1-6 0v-5a3 3 0 0 1 3-3ZM5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3"/></svg>';
const SEND = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19.5V5M5.5 11.5 12 5l6.5 6.5"/></svg>';
// 서버는 한 번에 1000자까지 받는다. 위쪽 끝에서 `NEAR`만큼 안에 들어오면 앞의 말을 받고, 아래쪽 끝에서 `NEAR`만큼 안에 있으면 새 말을 따라 내려간다.
const LONGEST = 1000, NEAR = 120, BRIEF = 7000;
const dayName = (at, more = {}) => new Date(at).toLocaleDateString("ko-KR", { timeZone: "Asia/Seoul", month: "long", day: "numeric", weekday: "long", ...more });
const yearOf = (at) => new Date(at).toLocaleDateString("en", { timeZone: "Asia/Seoul", year: "numeric" });
const day = (at) => dayName(at, yearOf(at) === yearOf(Date.now()) ? {} : { year: "numeric" });

export function textMode(core, signal, turn) {
  const list = el("div", "chat-list"), box = el("div", "chat-text"), brief = el("p", "chat-brief", { hidden: true });
  const area = el("textarea", "chat-input", { rows: 1, maxLength: LONGEST, placeholder: "무엇이든 말해 주세요" }), key = el("button", "chat-tool", { type: "button" });
  list.setAttribute("aria-live", "polite");
  brief.setAttribute("role", "status");
  box.append(list);

  // 입력 칸이 비었으면 오른쪽 단추는 음성 모드로 바꾸고, 글이 있으면 보낸다. 처리하는 동안에는 적을 수만 있다.
  const ready = () => {
    const full = !!area.value.trim();
    if (key.dataset.does !== (full ? "send" : "voice")) {
      key.dataset.does = full ? "send" : "voice";
      key.innerHTML = full ? SEND : MIC;
      key.setAttribute("aria-label", full ? "보내기" : "음성으로 대화하기");
    }
    key.disabled = full && core.busy();
    area.style.height = "auto";
    area.style.height = `${area.scrollHeight}px`;
  };
  const send = () => {
    const text = area.value.trim();
    if (!text || core.busy()) return;
    area.value = "";
    pinned = true;
    core.send({ kind: "say", text, screen: core.edited() }, { text });
    ready();
  };
  area.addEventListener("input", ready);
  // 자판이 따로 있는 기기에서는 Enter로 보내고 Shift+Enter로 줄을 바꾼다.
  area.addEventListener("keydown", (event) => {
    if (event.key !== "Enter" || event.shiftKey || event.isComposing || !matchMedia("(pointer: fine)").matches) return;
    event.preventDefault();
    send();
  });
  key.addEventListener("pointerdown", (event) => { if (key.dataset.does === "send") event.preventDefault(); });
  key.addEventListener("click", () => {
    if (key.dataset.does === "voice") return turn();
    feelPress();
    send();
  });

  // 말 하나의 마디. 새 `rev`로 다시 온 말만 다시 만든다.
  const made = new Map();
  const choices = (one) => {
    const { choices, answer } = one.question, node = el("div", "tabs");
    (answer === null ? choices : [answer]).forEach((choice) => {
      const pick = node.appendChild(el("button", answer === null ? "" : "on", { type: "button", textContent: choice, disabled: answer !== null }));
      pick.addEventListener("click", () => {
        feelPress();
        node.querySelectorAll("button").forEach((other) => (other.disabled = true));
        pick.classList.add("on");
        pinned = true;
        core.answer(one, choice);
      });
    });
    return node;
  };
  const said = (one) => {
    const note = core.notes.get(one.request) ?? "", mark = `${one.rev} ${note}`;
    let node = made.get(one.id);
    if (node?.mark === mark) return node;
    node ||= Object.assign(el("div"), { seat: el("div", "seat") });
    node.mark = mark;
    node.className = `turn ${one.who} ${one.kind}`;
    const words = el("div", "said");
    if (one.who === "user") words.textContent = one.text; else words.append(...rich(one.text));
    const more = [];
    if (one.question && (one.question.answer !== null || one.question.choices.length)) more.push(choices(one));
    if (one.changes.length) more.push(changed(one.changes, () => core.undo(one.request), note));
    else if (note) more.push(el("p", "note", { textContent: note }));
    if (one.links.length) more.push(sources(one.links));
    [...node.children].forEach((child) => child === node.seat || child.remove());
    if (node.seat.isConnected) { node.seat.before(words); node.seat.after(...more); } else node.append(words, node.seat, ...more);
    made.set(one.id, node);
    return node;
  };
  const days = new Map();
  const dated = (name) => days.get(name) || days.set(name, el("p", "day", { textContent: name })).get(name);

  // 보내고 아직 받지 못한 내 말과, 답을 기다리는 줄.
  const mine = el("div", "turn user"), wait = el("div", "turn agent wait", { innerHTML: "<i></i><span></span>" }), lost = el("div", "turn agent lost");
  mine.append(el("div", "said"));
  let on = false, pinned = true, timer = 0;
  const draw = () => {
    if (!on) return;
    const { run } = core, turns = core.turns(), want = [], last = new Map(turns.filter(({ screen }) => core.screens.has(screen)).map((one) => [one.screen, one.id]));
    const height = box.scrollHeight, top = box.scrollTop, first = list.querySelector(".turn");
    let name = "";
    for (const one of turns) {
      if (day(one.at) !== name) want.push(dated(name = day(one.at)));
      const node = said(one), screen = last.get(one.screen) === one.id ? core.screens.get(one.screen).node : null;
      if (screen && node.seat.firstChild !== screen) node.seat.replaceChildren(screen); else if (!screen) node.seat.replaceChildren();
      want.push(node);
    }
    const here = run ? turns.filter(({ request }) => request === run.id) : [];
    if (run?.text && (!run.done || run.lost) && !here.some(({ who }) => who === "user")) {
      mine.firstChild.textContent = run.text;
      want.push(mine);
    }
    if (run && !run.done && !run.lost && run.kind !== "open" && !here.some(({ who }) => who === "agent")) {
      wait.lastChild.textContent = run.state?.doing ?? "";
      want.push(wait);
    }
    if (run?.lost) {
      lost.replaceChildren(el("p", "note", { textContent: run.lost }));
      if (run.again) lost.appendChild(el("button", "chat-again", { type: "button", textContent: "다시 시도" })).addEventListener("click", () => { feelPress(); run.again(); });
      want.push(lost);
    }
    // 자리가 바뀐 마디만 옮겨, 고르던 값과 그림이 그대로 있게 한다.
    let at = list.firstChild;
    for (const node of want) {
      if (node === at) at = at.nextSibling; else list.insertBefore(node, at);
    }
    while (at) { const next = at.nextSibling; at.remove(); at = next; }
    [...made.keys()].forEach((id) => turns.some((one) => one.id === id) || made.delete(id));
    list.querySelectorAll("[data-send]").forEach((node) => (node.disabled = core.busy()));
    ready();
    // 앞의 말을 위에 더하면 보던 말이 제자리에 있게 내린다.
    if (pinned) box.scrollTop = box.scrollHeight; else if (first && list.querySelector(".turn") !== first) box.scrollTop = top + box.scrollHeight - height;
  };
  // 높이가 바뀌어 밀린 것은 사용자가 민 것이 아니므로 `watch`가 제자리로 옮긴다.
  let size = "";
  const tall = () => `${box.clientHeight} ${box.scrollHeight}`;
  box.addEventListener("scroll", () => {
    if (size !== tall()) return;
    pinned = box.scrollHeight - box.scrollTop - box.clientHeight < NEAR;
    if (box.scrollTop < NEAR) core.past();
  }, { passive: true });
  // 그림을 받거나 자판이 올라와 높이가 바뀌어도 마지막 말을 보인다.
  const watch = new ResizeObserver(() => {
    size = tall();
    if (on && pinned) box.scrollTop = box.scrollHeight;
  });
  [box, list].forEach((node) => watch.observe(node));
  signal.addEventListener("abort", () => watch.disconnect(), { once: true });

  // 말로 남지 않은 답(`reply`)은 잠깐 보인다.
  const tell = (text) => {
    clearTimeout(timer);
    brief.textContent = text;
    brief.hidden = !text;
    if (text) timer = setTimeout(() => { brief.hidden = true; }, BRIEF);
  };
  return {
    voice: false, nodes: [box, brief], tools: [area, key], draw,
    enter: () => { on = true; pinned = true; tell(""); },
    leave: () => { on = false; area.blur(); clearTimeout(timer); },
    hide: () => {},
    begin: () => { pinned = true; tell(""); },
    sound: () => {},
    end: (run) => {
      const turns = core.turns(), last = turns.at(-1);
      if (run.state?.failed && run.kind !== "state" && !turns.some(({ request, who }) => request === run.id && who === "agent")) tell(run.state.reply);
      // 처리하는 동안 화면을 떠났다가 다시 열면, 답이 없는 마지막 말의 요청을 이어서 받는다.
      if (run.kind === "open" && last?.who === "user") core.send({ kind: "state", got: 0 }, { id: last.request });
      draw();
    },
  };
}

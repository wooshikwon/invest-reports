// @ts-nocheck
import { changed, el, rich, sources } from "./chat-screen";
import { fill, ready, unfocus } from "../shared/dock";
import { motion } from "../shared/motion";
import { develop, forget } from "../shared/photo";
import { feelPress } from "../shared/telegram";
import { viewer } from "../shared/viewer";
// 글 모드. 아래가 최신이고, 내 말은 오른쪽 말풍선에, 답은 왼쪽에 쓴다. 화면이 없는 먼저 보낸 제안은 옅은 상자에 담는다. 날이 바뀌는 곳에 날짜를 쓴다.
// 말마다 붙인 사진, 글, A2UI 화면, 바뀐 것, 출처를 차례로 둔다. 같은 화면이 여러 말에 있으면 마지막 말에만 둔다.
// 위쪽 끝에서 `NEAR`만큼 안에 들어오면 앞의 말을 받고, 아래쪽 끝에서 `NEAR`만큼 안에 있으면 새 말을 따라 내려간다. 그보다 위를 보고 있으면 마지막 말로 내려가는 단추(`down`)를 입력 칸 위에 둔다.
const NEAR = 120, BRIEF = 7000;
const DOWN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5.5 12.5 12 19l6.5-6.5"/></svg>';
const dayName = (at, more = {}) => new Date(at).toLocaleDateString("ko-KR", { timeZone: "Asia/Seoul", month: "long", day: "numeric", weekday: "long", ...more });
const yearOf = (at) => new Date(at).toLocaleDateString("en", { timeZone: "Asia/Seoul", year: "numeric" });
const day = (at) => dayName(at, yearOf(at) === yearOf(Date.now()) ? {} : { year: "numeric" });

export function textMode(core, signal) {
  const list = el("div", "chat-list"), box = el("div", "chat-text"), brief = el("p", "chat-brief", { hidden: true }), down = el("button", "chat-down", { type: "button", innerHTML: DOWN, hidden: true, ariaLabel: "마지막 말로" });
  list.setAttribute("aria-live", "polite");
  brief.setAttribute("role", "status");
  box.append(list);

  // 내 말의 사진과 글. 사진은 누르면 크게 보인다.
  const told = ({ text, photos }) => {
    const shots = el("div", "shots"), words = el("div", "said", { textContent: text });
    shots.append(...photos.map((id) => {
      const box = el("button", "shot", { type: "button", innerHTML: '<img alt="">', ariaLabel: "사진 크게 보기" });
      box.dataset.photo = id;
      box.addEventListener("click", () => { feelPress(); if (box.classList.contains("lost")) develop(box); else if (box.firstChild.src) viewer(box.firstChild); });
      develop(box);
      return box;
    }));
    return [...(photos.length ? [shots] : []), ...(text ? [words] : [])];
  };
  // 말 하나의 마디. 새 `rev`로 다시 온 말만 다시 만든다.
  const made = new Map();
  const said = (one) => {
    const note = core.notes.get(one.request) ?? "", mark = `${one.rev} ${note}`;
    let node = made.get(one.id);
    if (node?.mark === mark) return node;
    node ||= Object.assign(el("div"), { seat: el("div", "seat") });
    node.mark = mark;
    node.className = `turn ${one.who} ${one.kind}`;
    const words = one.who === "user" ? told(one) : [el("div", "said")];
    if (one.who !== "user") words[0].append(...rich(one.text));
    const more = [];
    if (one.changes.length) more.push(changed(one.changes, () => core.undo(one.request), core.go, note));
    else if (note) more.push(el("p", "note", { textContent: note }));
    if (one.links.length) more.push(sources(one.links, core.screens.get(one.screen)?.node));
    [...node.children].forEach((child) => child === node.seat || child.remove());
    if (node.seat.isConnected) { node.seat.before(...words); node.seat.after(...more); } else node.append(...words, node.seat, ...more);
    made.set(one.id, node);
    return node;
  };
  const days = new Map();
  const dated = (name) => days.get(name) || days.set(name, el("p", "day", { textContent: name })).get(name);

  // 보내고 아직 받지 못한 내 말과, 답을 기다리는 줄.
  const mine = el("div", "turn user"), wait = el("div", "turn agent wait", { innerHTML: "<i></i><span></span>" }), lost = el("div", "turn agent lost");
  const jobs = new Map();     // 맡겨서 하고 있는 일의 번호 → 진행을 보이는 줄. 누르면 그 작업을 연다
  let on = false, pinned = true, gliding = false, timer = 0;
  // 끝을 넘겨 민 화면은 스스로 튕겨 돌아오므로 건드리지 않는다.
  const sink = () => { if (box.scrollHeight - box.scrollTop - box.clientHeight > 1) box.scrollTop = box.scrollHeight; };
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
    if ((run?.text || run?.photos.length) && (!run.done || run.lost) && !here.some(({ who }) => who === "user")) {
      if (mine.run !== run) { mine.run = run; mine.replaceChildren(...told(run)); }
      want.push(mine);
    }
    if (run && !run.done && !run.lost && run.kind !== "open" && !here.some(({ who }) => who === "agent")) {
      wait.lastChild.textContent = run.state?.doing ?? "";
      want.push(wait);
    }
    jobs.forEach((node, id) => core.jobs.some((one) => one.id === id) || jobs.delete(id));
    for (const { id, title, text } of core.jobs) {
      if (!jobs.has(id)) jobs.set(id, el("button", "job-now", { type: "button", innerHTML: "<i></i><div><strong></strong><span></span></div>" })).get(id).addEventListener("click", () => { feelPress(); core.go({ job: id }); });
      const node = jobs.get(id);
      node.querySelector("strong").textContent = title;
      node.querySelector("span").textContent = text || "곧 시작해요";
      want.push(node);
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
    if (pinned) sink(); else if (first && list.querySelector(".turn") !== first) box.scrollTop = top + box.scrollHeight - height;
  };
  // 높이가 바뀌어 밀린 것은 사용자가 민 것이 아니므로 `watch`가 제자리로 옮긴다.
  let size = "";
  const tall = () => `${box.clientHeight} ${box.scrollHeight}`;
  box.addEventListener("scroll", () => {
    if (size !== tall()) return;
    const near = box.scrollHeight - box.scrollTop - box.clientHeight < NEAR;
    if (near) gliding = false;
    pinned = near || gliding;
    down.hidden = pinned;
    if (box.scrollTop < NEAR) core.past();
  }, { passive: true });
  // 단추로 내려가는 동안에는 끝에 닿은 것으로 보고, 손을 대면 그 자리에 멈춘다.
  down.addEventListener("click", () => {
    feelPress();
    pinned = gliding = down.hidden = true;
    box.scrollTo({ top: box.scrollHeight, behavior: motion.matches ? "auto" : "smooth" });
  });
  box.addEventListener("touchstart", () => { gliding = false; }, { passive: true });
  // 그림을 받거나 자판이 올라오거나 입력 칸이 늘어 높이가 바뀌어도 마지막 말을 보인다.
  const watch = new ResizeObserver(() => {
    size = tall();
    if (on && pinned) sink();
  });
  [box, list].forEach((node) => watch.observe(node, { box: "border-box" }));
  signal.addEventListener("abort", () => { watch.disconnect(); forget(); }, { once: true });

  // 말로 남지 않은 답(`reply`)은 잠깐 보인다.
  const tell = (text) => {
    clearTimeout(timer);
    brief.textContent = text;
    brief.hidden = !text;
    if (text) timer = setTimeout(() => { brief.hidden = true; }, BRIEF);
  };
  return {
    voice: false, nodes: [box, brief, down], tools: null, draw, fill, spare: () => true,
    send: (text, photos = []) => { pinned = true; core.send({ kind: "say", text, photos, screen: core.edited() }, { text, photos }); },
    enter: () => { on = true; pinned = down.hidden = true; tell(""); },
    leave: () => { on = false; unfocus(); clearTimeout(timer); },
    hide: () => {},
    begin: () => { pinned = down.hidden = true; tell(""); },
    sound: () => {},
    end: (run) => {
      const turns = core.turns();
      if (run.state?.failed && run.kind !== "state" && !turns.some(({ request, who }) => request === run.id && who === "agent")) tell(run.state.reply);
      draw();
    },
  };
}

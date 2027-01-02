// @ts-nocheck
import "./chat-side.css";
import { homeAsk } from "../shared/account";
import { mark } from "../shared/chrome";
import { make as el } from "../shared/dock";
import { EASE, GLIDE, motion } from "../shared/motion";
import { descend } from "../shared/route";
import { scroller } from "../shared/scroller";
import { feelPress, feelSlide } from "../shared/telegram";
// 대화의 사이드바. 오른쪽 위의 대화 목록 단추(`shared/chrome.ts` `ownIcons`)를 누르거나 대화 화면을 왼쪽으로 밀면 보던 화면 위에 오른쪽에서 들어온다. 맨 위의 "맡긴 일"은 맡긴 일 화면(`chat-jobs.ts`)을 연다. 그 아래에 대화의 제목과 마지막으로 말을 건 앱 화면을 마지막 말이 새것부터 쓰고, 오른쪽 아래에 새 대화 단추를 둔다.
// 제목 앞의 점은 대화의 상태다. 답변 대기(읽지 않은 말이나 답하지 않은 물음, 제안, 승인이 있다)는 주황, 작업 중은 깜빡이는 초록, 나머지는 회색이다. 사이드바가 열려 있는 동안 `EVERY`(ms)마다 목록을 새로 받는다. 읽지 않은 말이 있으면 목록 단추에도 주황 점을 둔다. 제목이 없는 곳을 누르거나 오른쪽으로 밀면 닫는다. 대화 화면에서는 닫힌 채 오른쪽으로 밀면 다른 화면처럼 뒤로 간다.
// 대화를 `HOLD`(ms) 동안 누르고 있으면 그 줄의 오른쪽에 지우기 단추(×)가 나온다. ×를 누르면 대화를 지우고, 다른 곳을 누르면 ×를 거둔다. 보고 있던 대화를 지웠으면 사이드바를 닫을 때 새 대화를 연다.
const CROSS = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="m5.5 5.5 9 9m0-9-9 9"/></svg>';
const CLOCK = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.2"/><path d="M12 7.4V12l3.1 1.9"/></svg>';
const PEN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12.5 4.5H7A2.5 2.5 0 0 0 4.5 7v10A2.5 2.5 0 0 0 7 19.5h10a2.5 2.5 0 0 0 2.5-2.5v-5.5M9.5 14.5l.6-3 7.7-7.7a1.7 1.7 0 0 1 2.4 2.4l-7.7 7.7Z"/></svg>';
// 가로로 `SLOP`만큼 움직이면 미는 손길로 본다. 손을 뗄 때 폭의 `FAR`를 넘겼거나 `FAST`보다 빠르게(px/ms) 밀었으면 열거나 닫는다. 사이드바의 폭은 화면의 `WIDE`배이고, 넘친 만큼은 왼쪽 가장자리의 번짐이다. 뒤로가기는 오른쪽으로 `BACK`(px)보다 많이, 세로 이동의 1.5배 넘게 민 때다(`shared/back.ts`).
const SLOP = 8, FAR = .25, FAST = .4, BACK = 60, HOLD = 500, EVERY = 3000;
const STATE = { wait: "답변 대기", work: "작업 중" };

// `page`는 사이드바가 덮는 화면이고, 열려 있는 동안 누르지 못하게 한다. `core`는 대화를 받고 열고 지우는 일(`chat-core.ts`), `jobs()`는 맡긴 일 화면을 여는 일이다.
// 대화 화면은 밀기도 사이드바가 맡는다(`pull`). `pull.view()`는 지금 모드이고, 민 쪽으로 넘길 화면이 있으면(`spare(dx)`가 거짓이면) 사이드바를 열거나 뒤로 가지 않는다. `pull.back`은 뒤로가기 단추다.
export function sidebar(page, core, jobs, signal, pull = null) {
  const side = el("aside", "chat-side", { hidden: true, inert: true }), list = el("nav", "talks"), fresh = el("button", "fresh", { type: "button", innerHTML: `${PEN}<span>새 대화</span>` });
  side.setAttribute("aria-label", "대화 목록");
  const work = el("button", "work", { type: "button", innerHTML: `${CLOCK}<span>맡긴 일</span>` });
  side.append(work, el("h2", "", { textContent: "대화" }), list, fresh);
  document.body.append(side);
  signal.addEventListener("abort", () => { clearTimeout(press); clearTimeout(next); side.remove(); }, { once: true });

  let on = false, drag = null, moved = false, timer = 0, press = 0, next = 0, talks = null, said = "", held = 0, gone = 0, drawn = "";
  // 사이드바를 연 정도(0~1)에 맞춰 옮긴다. `move`이면 그 자리까지 미끄러진다.
  const put = (share, move) => {
    clearTimeout(timer);
    side.hidden = false;
    side.offsetWidth;
    side.style.transition = move && !motion.matches ? `transform ${GLIDE}ms ${EASE}` : "none";
    side.style.transform = `translateX(${(1 - share) * 100}%)`;
    if (!share) timer = setTimeout(() => { side.hidden = true; }, move && !motion.matches ? GLIDE + 40 : 0);
  };
  const now = () => JSON.stringify([talks, said, held, core.talk]);
  const write = () => {
    drawn = now();
    const rows = (talks || []).map((one) => {
      const row = el("button", one.id === core.talk ? "on" : "", { type: "button" });
      const dot = el("i");
      dot.dataset.state = one.state;
      const name = el("span", "", { textContent: one.title });
      if (one.page) name.append(el("small", "", { textContent: one.page }));
      row.append(dot, name);
      if (STATE[one.state]) row.setAttribute("aria-label", `${one.title}, ${STATE[one.state]}`);
      row.dataset.talk = one.id;
      row.addEventListener("click", () => { feelPress(); held ? hold(0) : go(one.id); });
      if (one.id !== held) return row;
      const box = el("div", "held"), cross = el("button", "drop", { type: "button", innerHTML: CROSS });
      cross.setAttribute("aria-label", `${one.title} 지우기`);
      cross.addEventListener("click", () => { feelPress(); cross.disabled = true; drop(one.id); });
      box.append(row, cross);
      return box;
    });
    if (said) rows.unshift(el("p", "", { textContent: said }));
    else if (talks && !rows.length) rows.push(el("p", "", { textContent: "아직 대화가 없어요." }));
    list.replaceChildren(...rows);
  };
  const LOST = "대화 목록을 받지 못했어요.";
  const load = () => core.talks().then((found) => { [talks, said] = [found, ""]; }, () => { said = LOST; }).then(() => { if (!signal.aborted) write(); });
  // 열려 있는 동안 목록을 이어서 받는다. 누르고 있거나 ×가 나와 있으면 줄을 바꾸지 않고, 받지 못한 회차는 그린 목록을 그대로 둔다.
  const follow = () => {
    clearTimeout(next);
    if (on && !signal.aborted) next = setTimeout(() => (document.hidden || drag || held ? Promise.resolve() : core.talks().then((found) => {
      if (!on || signal.aborted || drag || held) return;
      [talks, said] = [found, ""];
      if (now() !== drawn) write();
    }, () => {})).then(follow), EVERY);
  };
  const hold = (talk) => { held = talk; said = ""; write(); };
  const drop = (talk) => core.drop(talk).then((found) => {
    [talks, said] = [found, ""];
    if (talk === core.talk) gone = talk;
  }, (error) => { said = error.said || "대화를 지우지 못했어요. 다시 눌러 주세요."; }).then(() => { held = 0; if (!signal.aborted) write(); });
  const turn = (open) => {
    if (open && !on) {
      document.activeElement?.blur();
      write();
      load();
    }
    if (!open) held = 0;
    on = open;
    side.inert = !open;
    page.inert = open;
    follow();
    put(open ? 1 : 0, true);
  };
  // 다른 대화를 고르지 않고 닫는다.
  const shut = () => {
    turn(false);
    if (gone && gone === core.talk) core.open(0);
    gone = 0;
  };
  const go = (talk) => {
    turn(false);
    gone = 0;
    if (talk !== core.talk || !talk && core.turns().length) core.open(talk);
  };
  work.addEventListener("click", () => { feelPress(); shut(); jobs(); });
  fresh.addEventListener("click", () => { feelPress(); go(0); });
  side.addEventListener("click", (event) => { if (!event.target.closest("button")) held ? hold(0) : shut(); });
  side.addEventListener("contextmenu", (event) => event.preventDefault());

  const down = (event) => {
    moved = false;
    clearTimeout(press);
    const row = event.isPrimary && event.target.closest("[data-talk]");
    if (row) press = setTimeout(() => {
      // 손을 뗄 때 오는 누르기는 대화를 열지 않는다.
      [drag, moved] = [null, true];
      feelSlide();
      hold(Number(row.dataset.talk));
    }, HOLD);
    drag = event.isPrimary && !event.target.closest("input, textarea") ? { x: event.clientX, y: event.clientY, at: performance.now(), dx: 0 } : null;
  };
  const move = (event) => {
    if (!drag) return;
    const dx = event.clientX - drag.x, dy = event.clientY - drag.y;
    if (!moved) {
      if (Math.hypot(dx, dy) < SLOP) return;
      clearTimeout(press);
      if (Math.abs(dx) < Math.abs(dy) * 1.2 || (on ? dx < 0 : !pull.view().spare(dx))) return void (drag = null);
      moved = true;
      drag.leave = !on && dx > 0;
      if (!on && dx < 0) { write(); load(); }
      try { event.currentTarget.setPointerCapture(event.pointerId); } catch {}
    }
    [drag.dx, drag.dy] = [dx, dy];
    if (!drag.leave) put(Math.min(1, Math.max(0, (on ? 1 : 0) - dx / page.clientWidth)) || .001, false);
  };
  const lift = (event) => {
    clearTimeout(press);
    if (!drag || !moved) return void (drag = null);
    const { dx, dy, at, leave } = drag, far = Math.abs(dx) > page.clientWidth * FAR || Math.abs(dx) / (performance.now() - at) > FAST, toward = on ? dx > 0 : dx < 0;
    drag = null;
    if (leave) {
      if (event.type !== "pointerup" || dx <= BACK || dx <= 1.5 * Math.abs(dy)) return;
      moved = false;
      return pull.back.click();
    }
    if (event.type === "pointerup" && far && toward) { feelSlide(); on ? shut() : turn(true); } else turn(on);
  };
  (pull ? [page, side] : [side]).forEach((node) => {
    node.addEventListener("pointerdown", down, { signal });
    node.addEventListener("pointermove", move, { signal });
    ["pointerup", "pointercancel"].forEach((type) => node.addEventListener(type, lift, { signal }));
    // 밀고 난 뒤에 오는 누르기는 단추에 넘기지 않는다.
    node.addEventListener("click", (event) => { if (moved) { moved = false; event.stopPropagation(); event.preventDefault(); } }, { capture: true, signal });
  });
  return { open: () => turn(true), draw: () => mark("chat-menu", core.unread) };
}
// 대화 밖의 화면에서 여는 사이드바. 대화를 고르면 그 대화로 대화 화면을 열고, 맡긴 일을 누르면 맡긴 일 화면부터 연다. 화면 하나(`signal`)에 하나만 만든다.
let drawn = null;
export const drawer = (signal) => {
  if (drawn?.signal !== signal) {
    const ask = (body) => homeAsk("/chat", body).then(({ talks }) => talks);
    const core = { talk: null, turns: () => [], talks: () => ask({ kind: "talks" }), drop: (talk) => ask({ kind: "drop", talk }), open: (talk) => descend({ chat: 1 }, { talk }) };
    drawn = { signal, side: sidebar(scroller, core, () => descend({ chat: 1 }, { jobs: true }), signal) };
  }
  drawn.side.open();
};

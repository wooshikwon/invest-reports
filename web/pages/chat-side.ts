// @ts-nocheck
import { el } from "./chat-screen";
import { EASE, GLIDE, motion } from "../shared/motion";
import { feelPress, feelSlide } from "../shared/telegram";
// 대화의 사이드바. 화면을 오른쪽으로 밀거나 제목 띠의 목록 단추를 누르면 왼쪽에서 들어온다. 맨 위의 "예약 작업"은 예약 작업 화면(`chat-jobs.ts`)을 연다. 그 아래에 대화의 제목을 마지막 말이 새것부터 쓰고, 왼쪽 아래에 새 대화 단추를 둔다.
// 읽지 않은 제안이나 예약 작업의 결과가 있는 대화의 제목과 목록 단추에는 빨간 점을 둔다. 제목이 없는 곳을 누르거나 왼쪽으로 밀면 닫는다.
const LIST = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 6.4h14M3 13.6h9"/></svg>';
const CLOCK = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.2"/><path d="M12 7.4V12l3.1 1.9"/></svg>';
const PEN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12.5 4.5H7A2.5 2.5 0 0 0 4.5 7v10A2.5 2.5 0 0 0 7 19.5h10a2.5 2.5 0 0 0 2.5-2.5v-5.5M9.5 14.5l.6-3 7.7-7.7a1.7 1.7 0 0 1 2.4 2.4l-7.7 7.7Z"/></svg>';
// 가로로 `SLOP`만큼 움직이면 미는 손길로 본다. 손을 뗄 때 폭의 `FAR`를 넘겼거나 `FAST`보다 빠르게(px/ms) 밀었으면 열거나 닫는다. 사이드바의 폭은 화면의 `WIDE`배이고, 넘친 만큼은 오른쪽 가장자리의 번짐이다.
const SLOP = 8, FAR = .25, FAST = .4, WIDE = 1.35;

// `view()`는 지금 모드다. 오른쪽으로 넘길 화면이 있으면(`spare()`가 거짓이면) 사이드바를 열지 않는다.
export function sidebar(page, bar, core, signal, view, jobs) {
  const side = el("aside", "chat-side", { hidden: true, inert: true }), list = el("nav", "talks"), fresh = el("button", "fresh", { type: "button", innerHTML: `${PEN}<span>새 대화</span>` });
  const menu = el("button", "chat-menu", { type: "button", innerHTML: LIST });
  side.setAttribute("aria-label", "대화 목록");
  const work = el("button", "work", { type: "button", innerHTML: `${CLOCK}<span>예약 작업</span>` });
  side.append(work, el("h2", "", { textContent: "대화" }), list, fresh);
  bar.append(menu);
  document.body.append(side);
  signal.addEventListener("abort", () => { side.remove(); menu.remove(); }, { once: true });

  let on = false, drag = null, moved = false, timer = 0, talks = null, lost = false;
  // 사이드바를 연 정도(0~1)에 맞춰 옮긴다. `move`이면 그 자리까지 미끄러진다.
  const put = (share, move) => {
    clearTimeout(timer);
    side.hidden = false;
    side.offsetWidth;
    side.style.transition = move && !motion.matches ? `transform ${GLIDE}ms ${EASE}` : "none";
    side.style.transform = `translateX(${(share - 1) * 100}%)`;
    if (!share) timer = setTimeout(() => { side.hidden = true; }, move && !motion.matches ? GLIDE + 40 : 0);
  };
  const write = () => {
    const rows = (talks || []).map((one) => {
      const row = el("button", `${one.id === core.talk ? "on" : ""}${one.unread ? " new" : ""}`.trim(), { type: "button" });
      row.append(el("span", "", { textContent: one.title }));
      if (one.unread) row.setAttribute("aria-label", `${one.title}, 읽지 않은 말 있음`);
      row.addEventListener("click", () => { feelPress(); go(one.id); });
      return row;
    });
    if (lost) rows.unshift(el("p", "", { textContent: "대화 목록을 받지 못했어요." }));
    else if (talks && !rows.length) rows.push(el("p", "", { textContent: "아직 대화가 없어요." }));
    list.replaceChildren(...rows);
  };
  const load = () => core.talks().then((found) => { [talks, lost] = [found, false]; }, () => { lost = true; }).then(() => { if (!signal.aborted) write(); });
  const turn = (open) => {
    if (open && !on) {
      document.activeElement?.blur();
      write();
      load();
    }
    on = open;
    side.inert = !open;
    page.inert = open;
    put(open ? 1 : 0, true);
  };
  const go = (talk) => {
    turn(false);
    if (talk !== core.talk || !talk && core.turns().length) core.open(talk);
  };
  menu.addEventListener("click", () => { feelPress(); turn(true); });
  work.addEventListener("click", () => { feelPress(); turn(false); jobs(); });
  fresh.addEventListener("click", () => { feelPress(); go(0); });
  side.addEventListener("click", (event) => { if (!event.target.closest("button")) turn(false); });

  const down = (event) => {
    moved = false;
    drag = event.isPrimary && !event.target.closest("input, textarea") ? { x: event.clientX, y: event.clientY, at: performance.now(), dx: 0 } : null;
  };
  const move = (event) => {
    if (!drag) return;
    const dx = event.clientX - drag.x, dy = event.clientY - drag.y;
    if (!moved) {
      if (Math.hypot(dx, dy) < SLOP) return;
      if (Math.abs(dx) < Math.abs(dy) * 1.2 || (on ? dx > 0 : dx < 0 || !view().spare())) return void (drag = null);
      moved = true;
      if (!on) { write(); load(); }
      try { event.currentTarget.setPointerCapture(event.pointerId); } catch {}
    }
    drag.dx = dx;
    put(Math.min(1, Math.max(0, (on ? 1 : 0) + dx / page.clientWidth)) || .001, false);
  };
  const lift = (event) => {
    if (!drag || !moved) return void (drag = null);
    const { dx, at } = drag, far = Math.abs(dx) > page.clientWidth * FAR || Math.abs(dx) / (performance.now() - at) > FAST, toward = on ? dx < 0 : dx > 0;
    drag = null;
    if (event.type === "pointerup" && far && toward) { feelSlide(); turn(!on); } else turn(on);
  };
  [page, side].forEach((node) => {
    node.addEventListener("pointerdown", down, { signal });
    node.addEventListener("pointermove", move, { signal });
    ["pointerup", "pointercancel"].forEach((type) => node.addEventListener(type, lift, { signal }));
    // 밀고 난 뒤에 오는 누르기는 단추에 넘기지 않는다.
    node.addEventListener("click", (event) => { if (moved) { moved = false; event.stopPropagation(); event.preventDefault(); } }, { capture: true, signal });
  });
  return {
    draw: () => {
      menu.classList.toggle("new", core.unread);
      menu.setAttribute("aria-label", core.unread ? "대화 목록 열기, 읽지 않은 말 있음" : "대화 목록 열기");
    },
  };
}

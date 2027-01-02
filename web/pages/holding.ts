// @ts-nocheck
import { ask } from "../shared/dock";
import { toast } from "../shared/motion";
import { feelPress, feelSlide } from "../shared/telegram";
// 문서와 모음의 항목 화면에서 한 부분(`data-block`)을 길게 누르면, 그 부분에 테두리를 두르고 할 일을 고르는 상자를 띄운다. 그 부분을 대상으로 대화를 열거나 글을 복사한다.
// 절의 제목(`h2`)을 길게 누르면 그 절 전체가 대상이다. 손길을 직접 받는 컴포넌트는 제목으로 고른다.
// `about`은 부분의 이름을 대화에 넘길 대상(`dock.ts` `point`)으로 바꾼다.
// 누른 채 `SLOP`보다 움직이거나 화면이 움직이면 세지 않는다. 길게 누른 손을 뗄 때 생기는 누름은 부분 안의 단추와 링크로 넘기지 않는다.
const LONG = 450, SLOP = 8, GAP = 14;
const TALK = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 1.7c.8 5.2 3.1 7.5 8.3 8.3-5.2.8-7.5 3.1-8.3 8.3-.8-5.2-3.1-7.5-8.3-8.3 5.2-.8 7.5-3.1 8.3-8.3Z"/></svg>';
const COPY = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M7 7V4.2A1.7 1.7 0 0 1 8.7 2.5h7.1a1.7 1.7 0 0 1 1.7 1.7v7.1a1.7 1.7 0 0 1-1.7 1.7H13M4.2 7h7.1A1.7 1.7 0 0 1 13 8.7v7.1a1.7 1.7 0 0 1-1.7 1.7H4.2a1.7 1.7 0 0 1-1.7-1.7V8.7A1.7 1.7 0 0 1 4.2 7Z"/></svg>';
export const holding = (body, about, signal) => {
  let press = null, timer = 0, held = false, menu = null;
  body.classList.add("holds");
  const drop = () => { clearTimeout(timer); press = null; };
  const close = () => {
    menu?.remove();
    menu = null;
    body.querySelector(".held")?.classList.remove("held");
  };
  const open = (block, name, { x, y }) => {
    feelSlide();
    held = true;
    block.classList.add("held");
    menu = Object.assign(document.createElement("div"), { className: "hold-menu", innerHTML: `<div role="menu"><button type="button" role="menuitem">${TALK}이 부분으로 대화하기</button><button type="button" role="menuitem">${COPY}복사</button></div>` });
    const box = menu.firstChild, [talk, copy] = box.children;
    talk.addEventListener("click", () => { feelPress(); const to = about(name); close(); ask(to); });
    copy.addEventListener("click", () => { feelPress(); const text = block.innerText.trim(); close(); navigator.clipboard.writeText(text).then(() => toast("복사했어요"), () => toast("복사하지 못했어요")); });
    menu.addEventListener("click", ({ target }) => { if (target === menu) close(); });
    document.body.append(menu);
    // 손가락 위에 띄우고, 위에 자리가 없으면 아래에 띄운다.
    const { offsetWidth: wide, offsetHeight: tall } = box, above = y - tall - GAP, top = document.getElementById("issue-bar").offsetHeight + 8;
    Object.assign(box.style, { left: `${Math.max(12, Math.min(innerWidth - wide - 12, x - wide / 2))}px`, top: `${above < top ? y + GAP * 2 : above}px` });
  };
  body.addEventListener("pointerdown", (event) => {
    drop();
    held = false;
    const title = event.target.closest("h2"), block = event.target.closest("[data-block]") ?? title?.closest(".part"), name = block?.dataset.block ?? title?.innerText.trim();
    if (!block || !event.isPrimary || event.button || event.target.closest("input, textarea, .map")) return;
    press = { x: event.clientX, y: event.clientY };
    timer = setTimeout(() => { const at = press; drop(); open(block, name, at); }, LONG);
  }, { signal });
  body.addEventListener("pointermove", ({ clientX, clientY }) => { if (press && Math.hypot(clientX - press.x, clientY - press.y) > SLOP) drop(); }, { signal });
  ["pointerup", "pointercancel", "pointerleave"].forEach((type) => body.addEventListener(type, drop, { signal }));
  body.addEventListener("click", (event) => {
    if (!held) return;
    held = false;
    event.preventDefault();
    event.stopPropagation();
  }, { capture: true, signal });
  // 휴대폰이 길게 누른 글과 링크에 띄우는 기본 메뉴는 띄우지 않는다.
  body.addEventListener("contextmenu", (event) => { if (event.target.closest("[data-block], h2") && !event.target.closest("input, textarea")) event.preventDefault(); }, { signal });
  signal.addEventListener("abort", () => { drop(); close(); }, { once: true });
  return close;
};

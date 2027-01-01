// @ts-nocheck
import { feelPress } from "../shared/telegram";
// 문서와 모음의 항목 화면에서 고칠 부분을 고르는 단추(`고치기`). 누르면 고를 수 있는 부분(`data-block`)에 점선을 두르고, 부분을 누르면 `ask(부분의 이름)`을 부른다.
// `node`는 화면에 넣을 단추이고, `stop`은 고르기를 그만둔다.
const PEN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20l1-4L16.5 4.5l3 3L8 19l-4 1ZM14 7l3 3"/></svg>';
export const fixing = (page, body, ask) => {
  const node = Object.assign(document.createElement("button"), { type: "button", className: "doc-fix", innerHTML: `${PEN}<span></span>` });
  const choosing = (on) => {
    page.classList.toggle("choosing", on);
    node.querySelector("span").textContent = on ? "고칠 곳을 눌러 주세요" : "고치기";
  };
  node.addEventListener("click", () => { feelPress(); choosing(!page.classList.contains("choosing")); });
  // 고칠 곳을 고르는 동안의 누름은 화면의 다른 단추보다 먼저 받아, 단추와 링크가 움직이지 않게 한다.
  body.addEventListener("click", (event) => {
    if (!page.classList.contains("choosing")) return;
    event.preventDefault();
    event.stopPropagation();
    const block = event.target.closest("[data-block]");
    if (!block) return;
    feelPress();
    choosing(false);
    ask(block.dataset.block);
  }, true);
  choosing(false);
  return { node, stop: () => choosing(false) };
};

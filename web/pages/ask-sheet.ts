// @ts-nocheck
import "./ask-sheet.css";
import { assetText } from "./asset-view";
import { confirming } from "./home-view";
import { descend, life } from "../shared/route";
import { feelPress } from "../shared/telegram";
// 문서를 고치거나 만들어 달라는 말을 적는 상자. 보내기를 누르면 대화 화면을 글 모드로 열어 `told(적은 글)`을 보낸다. 문서를 고치는 일은 대화가 한다.
// `quote`는 고를 부분의 이름이고, `hints`는 누르면 글 칸에 넣는 말이다. `value`는 글 칸에 미리 적는 말이다.
export const askSheet = ({ title, value = "", quote = "", placeholder, hints, told }) => {
  const sheet = Object.assign(document.createElement("div"), { className: "help-card home home-note ask-sheet" }), { signal } = life;
  sheet.innerHTML = `<div class="card" role="dialog" aria-modal="true" aria-label="${title}"><h3>${title}<button type="button" class="close" aria-label="닫기">✕</button></h3>${quote ? `<p class="quote">${assetText(quote)}</p>` : ""}<textarea maxlength="500" placeholder="${placeholder}" aria-label="${title}"></textarea>`
    + `<div class="hints">${hints.map((text) => `<button type="button" data-hint>${text}</button>`).join("")}</div><div class="act one"><button type="button" class="send" disabled>보내기</button></div></div>`;
  const area = sheet.querySelector("textarea"), send = sheet.querySelector(".send"), ready = () => { send.disabled = !area.value.trim(); };
  let quit = () => {};
  area.value = value;
  ready();
  const room = () => Object.assign(sheet.style, { top: `${visualViewport.offsetTop}px`, height: `${visualViewport.height}px` });
  const shut = () => {
    quit();
    sheet.remove();
    signal.removeEventListener("abort", shut);
    ["resize", "scroll"].forEach((type) => visualViewport.removeEventListener(type, room));
  };
  area.addEventListener("input", ready);
  sheet.addEventListener("click", (event) => {
    const hit = (name) => event.target.closest(name), hint = hit("[data-hint]");
    if (event.target === sheet || hit(".close")) {
      if (!area.value.trim() || [value, ...hints].includes(area.value)) return shut();
      quit = confirming("보내지 않고 닫을까요?", "", shut);
      return;
    }
    if (hint) { feelPress(); area.value = hint.textContent; return ready(); }
    if (!hit(".send")) return;
    feelPress();
    const text = told(area.value.trim().replace(/\s+/g, " "));
    shut();
    descend({ chat: 1 }, { ask: text });
  });
  signal.addEventListener("abort", shut);
  ["resize", "scroll"].forEach((type) => visualViewport.addEventListener(type, room));
  document.body.append(sheet);
  room();
};

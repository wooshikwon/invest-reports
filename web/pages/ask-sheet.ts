// @ts-nocheck
import "./ask-sheet.css";
import { assetText } from "./asset-view";
import { confirming } from "./home-view";
import { homeAsk } from "../shared/account";
import { hold, shrink } from "../shared/photo";
import { PLAIN } from "../shared/plain";
import { descend, life } from "../shared/route";
import { feelPress } from "../shared/telegram";
// 문서와 모음을 고치거나 만들어 달라는 말을 적는 상자. 보내기를 누르면 대화 화면을 글 모드로 열어 `told(적은 글)`을 보낸다. 고치는 일은 대화가 한다.
// `quote`는 고를 부분의 이름이고, `hints`는 누르면 글 칸에 넣는 말이다. `value`는 글 칸에 미리 적는 말이다. `photos`가 참이면 사진도 고를 수 있다. 사진은 서버에 먼저 보내고, 대화에 보내는 말에 붙인다.
const LONG = 3900, MOST = 6;
export const askSheet = ({ title, value = "", quote = "", placeholder, hints, photos = false, told }) => {
  const sheet = Object.assign(document.createElement("div"), { className: "help-card home home-note ask-sheet" }), { signal } = life;
  sheet.innerHTML = `<div class="card" role="dialog" aria-modal="true" aria-label="${title}"><h3>${title}<button type="button" class="close" aria-label="닫기">✕</button></h3>${quote ? `<p class="quote">${assetText(quote)}</p>` : ""}<textarea maxlength="${LONG}" ${PLAIN} placeholder="${placeholder}" aria-label="${title}"></textarea>`
    + `<div class="hints">${hints.map((text) => `<button type="button" data-hint>${text}</button>`).join("")}</div>${photos ? '<div class="photos"><label class="add">사진 추가<input type="file" accept="image/*" multiple></label><div class="shots"></div></div><p role="status" hidden></p>' : ""}<div class="act one"><button type="button" class="send" disabled>보내기</button></div></div>`;
  const area = sheet.querySelector("textarea"), send = sheet.querySelector(".send"), state = sheet.querySelector("[role=status]"), ready = () => { send.disabled = busy || !area.value.trim() && !shots.length; };
  // 고른 사진의 번호와 data 주소(`shots`). 서버에 보낸 사진은 `sent`가 참이다.
  let quit = () => {}, shots = [], busy = false;
  area.value = value;
  ready();
  const tell = (text) => { state.textContent = text; state.hidden = !text; };
  const draw = () => {
    sheet.querySelector(".shots").innerHTML = shots.map(({ id, src }) => `<span class="photo"><img alt="" src="${src}"><button type="button" class="drop" data-drop="${id}" aria-label="사진 빼기">✕</button></span>`).join("");
    ready();
  };
  const pick = async (files) => {
    let bad = 0;
    tell("사진을 준비하고 있어요.");
    for (const file of files.slice(0, MOST - shots.length)) await shrink(file).then((src) => shots.push({ id: crypto.randomUUID(), src }), () => (bad += 1));
    draw();
    tell(bad ? `사진 ${bad}장은 열 수 없는 형식이에요.` : files.length > MOST ? `사진은 ${MOST}장까지 보낼 수 있어요.` : "");
  };
  const deliver = async () => {
    for (const [i, one] of shots.entries()) {
      tell(`사진을 보내고 있어요. ${i + 1}/${shots.length}`);
      one.sent ||= await homeAsk("/act", { action: "shelf", do: "send", photo: one.id, data: one.src.split(",")[1] }).then(Boolean, () => false);
      if (!one.sent) throw new Error("photo");
    }
  };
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
      if (!shots.length && (!area.value.trim() || [value, ...hints].includes(area.value))) return shut();
      quit = confirming("보내지 않고 닫을까요?", "", shut);
      return;
    }
    if (hint) { feelPress(); area.value = hint.textContent; return ready(); }
    if (hit("[data-drop]")) { feelPress(); shots = shots.filter(({ id }) => id !== hit("[data-drop]").dataset.drop); return draw(); }
    if (!hit(".send")) return;
    feelPress();
    busy = true;
    ready();
    deliver().then(() => {
      if (!sheet.isConnected) return;
      const text = told(area.value.trim().replace(/\s+/g, " "));
      shots.forEach(({ id, src }) => hold(id, src));
      shut();
      descend({ chat: 1 }, { ask: text, photos: shots.map(({ id }) => id) });
    }, () => { busy = false; ready(); tell("사진을 보내지 못했어요. 다시 눌러 주세요."); });
  });
  sheet.addEventListener("change", ({ target }) => {
    if (!target.files?.length) return;
    busy = true;
    ready();
    pick([...target.files]).finally(() => { target.value = ""; busy = false; ready(); });
  });
  signal.addEventListener("abort", shut);
  ["resize", "scroll"].forEach((type) => visualViewport.addEventListener(type, room));
  document.body.append(sheet);
  room();
};

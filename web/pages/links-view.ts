// @ts-nocheck
import "./links-view.css";
import { CARET, assetText } from "./asset-view";
import { rows, since } from "./home-view";
import { HOME_APP, cardKey } from "../shared/device";
import { feelPress } from "../shared/telegram";
// 연결 조각. 연결된 서버 화면의 글씨는 모두 이 파일에 있고, 공개 화면(`links.ts`)은 Worker가 연결 상태를 건넨 뒤에만 이 파일을 `import()`로 불러온다.
// 항목의 이름과 묶음, 상태는 claude-svr의 home-agent가 정하고, 이 파일은 받은 값을 그린다.
// 상태마다 신호등 색과 이름. 신호등 색이 없는 상태는 회색이다. `CHECK`는 확인할 상태를 급한 순서로 적은 것이다.
const STATE = { ok: ["green", "정상"], late: ["orange", "늦음"], error: ["red", "오류"], wait: ["", "기다리는 중"], off: ["", "꺼 둠"] };
const CHECK = ["error", "late", "wait"];
const lamp = (state, text = STATE[state][1]) => `<span class="state"><i class="lamp ${STATE[state][0]}"></i>${text}</span>`;
const urgent = (items) => CHECK.flatMap((state) => items.filter((item) => item.state === state));
// 항목 한 줄. 이름 아래에 값을 주는 앱이나 서비스와 쓰임을, 오른쪽에 상태와 마지막으로 받은 시각을 쓴다. 확인할 항목은 그 아래에 이유나 할 일을 쓴다.
const link = ({ name, via, use, state, last, note }) => `<div class="link"><div class="asset-item"><div><strong>${assetText(name)}</strong><small><span>${assetText(via)}</span><span>${assetText(use)}</span></small></div>`
  + `<div>${lamp(state)}${last ? `<small>${since({ at: last })}</small>` : ""}</div></div>${note ? `<p>${assetText(note)}</p>` : ""}</div>`;
// 묶음 단추. 묶음의 이름 아래에 항목의 이름을, 오른쪽에 가장 급한 상태의 신호등과 확인할 항목의 수를 쓴다.
const group = ({ id, name, items }, open) => {
  const [worst] = urgent(items), count = urgent(items).length;
  return `<button type="button" class="cycle" data-group="${id}" aria-expanded="${open}"><span>${assetText(name)}<small>${items.map((item) => assetText(item.name)).join(", ")}</small></span>`
    + `${worst ? lamp(worst.state, `${count}개 확인`) : lamp(items.some(({ state }) => state === "ok") ? "ok" : "off")}${CARET}</button>${open ? rows(items.map(link)) : ""}`;
};

// 연결된 서버 화면(`page`)을 그리는 함수를 돌려준다. `links.ts`가 연결 상태(`data`)와 홈 서버와 끊긴 이유(`failed`)로 이 함수를 부른다.
// 홈 서버 항목은 이 화면이 서버와 알림 묶음의 맨 앞에 더한다. 받은 값은 홈 서버가 답한 값이므로, 끊긴 것은 앱만 안다.
// 홈 화면 앱에서는 맨 아래에 카드 열쇠를 확인하는 단추를 둔다. 카드는 Face ID를 마쳐야 나오는 열쇠(`device.ts` `cardKey`)로 암호화하므로, 두 번 눌러 같은 열쇠가 나오는지 본다. 견줄 값은 이 화면의 메모리에만 둔다.
// 맨 위에 정상인 항목의 수와 확인한 시각을 쓰고, 확인할 항목이 있으면 그 아래에 급한 순서로 모은다. 묶음은 접어 두고, 누르면 항목을 펼친다.
export function linksPage(page) {
  const open = new Set();
  let last = null, seen = "", note = "", busy = false;
  const KEY = { none: "이 휴대폰에서는 카드 열쇠를 만들지 못했어요.", once: "열쇠가 나왔어요. 한 번 더 눌러 같은 열쇠인지 확인해 주세요.", same: "두 번 모두 같은 열쇠가 나왔어요. 카드를 Face ID로 보관할 수 있어요.", other: "두 번째 열쇠가 처음과 달라요.", stop: "Face ID를 마치지 못했어요. 다시 눌러 주세요." };
  const check = async () => {
    busy = true;
    draw();
    try {
      const key = (await cardKey())?.join();
      note = !key ? KEY.none : !seen ? KEY.once : key === seen ? KEY.same : KEY.other;
      seen ||= key || "";
    } catch { note = KEY.stop; }
    busy = false;
    if (page.isConnected) draw();
  };
  const draw = () => {
    const { data, failed } = last, server = { name: "홈 서버", via: "claude-svr", use: "홈, 목표, 라이프의 값", state: failed ? "error" : "ok", last: data.time, note: failed && `${failed} 다시 연결하고 있어요. 앱에는 마지막으로 받은 값이 보여요.` };
    const groups = data.groups.map((one) => (one.id === "server" ? { ...one, items: [server, ...one.items] } : one)), items = groups.flatMap((one) => one.items), used = items.filter(({ state }) => state !== "off"), off = items.length - used.length, checks = urgent(items);
    page.innerHTML = `<h2>연결된 서버</h2>`
      + `<p class="links-sum">${checks.length ? `${used.length}개 가운데 ${used.length - checks.length}개가 정상이에요` : `${used.length}개가 모두 정상이에요`}</p><p class="links-note">${since({ at: data.time })}에 확인했어요.${off ? ` 꺼 둔 ${off}개는 빼고 셌어요.` : ""}</p>`
      + `${checks.length ? `<h2>확인할 연결</h2>${rows(checks.map(link))}` : ""}<h2>모든 연결</h2>${groups.map((one) => group(one, open.has(one.id))).join("")}`
      + `${HOME_APP ? `<h2>카드 열쇠</h2><div class="card-key"><p role="status">${note || "Face ID로만 열리는 카드 열쇠를 이 휴대폰에서 만들 수 있는지 확인해요."}</p><button type="button" data-key${busy ? " disabled" : ""}>확인</button></div>` : ""}`;
  };
  page.addEventListener("click", (event) => {
    if (event.target.closest("[data-key]")) { feelPress(); return void check(); }
    const id = event.target.closest("[data-group]")?.dataset.group;
    if (!id) return;
    feelPress();
    if (!open.delete(id)) open.add(id);
    draw();
  });
  return (value) => { last = value; draw(); };
}

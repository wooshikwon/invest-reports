// @ts-nocheck
import { homeAsk } from "./account";
import { shrink, hold } from "./photo";
import { feelPress } from "./telegram";
// 말에 붙일 사진을 고르는 단추(`plus`)와, 고른 사진을 늘어놓는 줄(`row`). 사진은 고르자마자 줄여서 서버에 보낸다. 서버가 받지 못했으면 사진을 눌러 다시 보낸다.
// `changed`는 사진이 늘거나 줄거나 서버에 닿았을 때 부른다.
const MOST = 6;
const PLUS = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>';
const SAYS = { send: "", bad: "열 수 없는 사진", lost: "다시 보내기", sent: "" };
const make = (tag, more) => Object.assign(document.createElement(tag), more);

export const tray = (changed) => {
  const row = make("div", { className: "chat-tray", hidden: true }), file = make("input", { type: "file", accept: "image/*", multiple: true, hidden: true });
  const plus = make("button", { type: "button", className: "chat-plus", innerHTML: PLUS, ariaLabel: "사진 붙이기" });
  // 사진마다 번호 `id`, data 주소 `src`, 상태 `state`(`SAYS`의 이름), 마디 `node`가 있다.
  let shots = [];
  const draw = () => {
    for (const { node, src, state } of shots) {
      if (src) node.querySelector("img").src = src;
      node.dataset.state = state;
      node.querySelector("span").textContent = SAYS[state];
    }
    row.replaceChildren(...shots.map(({ node }) => node));
    row.hidden = !shots.length;
    plus.disabled = shots.length >= MOST;
    changed();
  };
  const turn = (one, state) => { one.state = state; if (shots.includes(one)) draw(); };
  const deliver = (one) => {
    turn(one, "send");
    homeAsk("/act", { action: "shelf", do: "send", photo: one.id, data: one.src.split(",")[1] }).then((kept) => turn(one, kept ? "sent" : "lost"), () => turn(one, "lost"));
  };
  const add = (one) => shrink(one.file).then((src) => { one.src = src; if (shots.includes(one)) deliver(one); }, () => turn(one, "bad"));
  plus.addEventListener("click", () => { feelPress(); file.click(); });
  file.addEventListener("change", async () => {
    const fresh = [...file.files].slice(0, MOST - shots.length).map((picked) => ({ id: crypto.randomUUID(), file: picked, state: "send", node: make("div", { className: "shot", innerHTML: '<img alt="붙인 사진"><span role="status"></span><button type="button" aria-label="사진 빼기">✕</button>' }) }));
    file.value = "";
    shots.push(...fresh);
    draw();
    for (const one of fresh) await add(one);
  });
  row.addEventListener("click", ({ target }) => {
    const one = shots.find(({ node }) => node.contains(target));
    if (!one) return;
    if (target.closest("button")) shots = shots.filter((other) => other !== one); else if (one.state !== "lost") return; else deliver(one);
    feelPress();
    draw();
  });
  return {
    row, plus, file,
    count: () => shots.length,
    ready: () => shots.every(({ state }) => state === "sent"),
    // 붙인 사진의 번호를 꺼내고 줄을 비운다.
    take: () => {
      const ids = shots.map(({ id, src }) => { hold(id, src); return id; });
      shots = [];
      draw();
      return ids;
    },
  };
};

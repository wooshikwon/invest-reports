// @ts-nocheck
import { ASSET, GOAL, HOME, HOME_DENIED, LIFE, assetFlagged, refused } from "./account";
import { locked } from "./device";
import { HELD, homeHeld } from "./homefeed";
import { descend, life, query, rise } from "./route";
import { feelPress } from "./telegram";
import { wake } from "./voice";
// 본인 화면의 아래에 늘 두는 두 줄(`.dock`). 윗줄(`.chat-row`)에는 대화의 입력 칸을, 아랫줄에는 페이지마다의 아이콘(`nav.jump`)을 둔다.
// 화면을 바꿔도 이 마디와 입력 칸은 그대로 남는다. 입력 칸을 누르면 그 자리에서 대화 화면을 열고, 자판과 적던 글이 이어진다.
// 대화 화면에서는 아이콘 줄을 감추고, 입력 칸은 글 아래에 꼬리표와 단추의 줄이 있는 상자로 커진다(`styles.css`).
// 본인이 아닌 화면에는 만들지 않는다. 두 줄이 가리는 높이는 뿌리의 `--low`에 적고, 본문의 끝과 떠 있는 단추는 그만큼 위에 둔다.
export const MARKET = "시장";
const PAGES = [HOME, GOAL, LIFE, ASSET, MARKET];
// 페이지마다의 아이콘이다. 홈은 모서리와 지붕 꼭대기가 둥글고 아래 가운데에 문이 파인 채운 집이고, 나머지는 선 아이콘이다. 목표는 비스듬히 선 과녁에 화살이 꽂힌 그림이다. 라이프는 아래 끝이 뾰족한 하트다. 투자는 오른쪽 변에 여밈 단추가 붙은 지갑이다. 시장은 고리를 두른 행성이다. 행성은 앞쪽 고리 둘레를 마스크로 비워 고리가 행성 앞을 지나게 그리고, 뒤쪽 고리는 행성 원판 자리를 비운 마스크로 가려 행성 뒤를 지나게 그린다.
// 과녁은 맨 위와 맨 아래를 집의 지붕 꼭대기, 바닥과 같은 높이에 두고, 화살만 24칸 밖으로 나가게 한다. 행성은 다른 아이콘보다 작아 보여 1.05배로 키우고, 선 굵기는 다른 아이콘과 같게 둔다.
const PAGE_ICONS = {
  홈: '<path class="house" d="M10.34 4.73Q12 3.35 13.66 4.73L18.62 8.96Q19.82 9.98 19.82 11.54V17.43Q19.82 19.82 17.43 19.82H14.85V16.23Q14.85 13.47 12 13.47Q9.15 13.47 9.15 16.23V19.82H6.57Q4.18 19.82 4.18 17.43V11.54Q4.18 9.98 5.38 8.96Z"/>',
  목표: '<g class="board"><g transform="rotate(-24 10.4 11.9)"><ellipse cx="10.4" cy="11.9" rx="7.4" ry="8"/><ellipse cx="10.4" cy="11.9" rx="3.3" ry="3.7"/></g></g><path class="arrow" d="M10.6 11.7L17.8 5.5M17.8 5.5L17.5 2.5L20.4 0.1L20.8 3.0L23.6 3.5L20.7 6.0Z"/>',
  라이프: '<path class="heart" d="M12 20S3.5 15 3.5 9.2A4.6 4.6 0 0 1 12 6.8a4.6 4.6 0 0 1 8.5 2.4C20.5 15 12 20 12 20Z"/>',
  투자: '<rect x="3" y="5.5" width="18" height="13" rx="3"/><path class="clasp" d="M21 9.5h-3.5a2.5 2.5 0 0 0 0 5H21"/>',
  시장: '<g transform="translate(12 12) scale(1.05) rotate(-28)"><mask id="market-ring" maskUnits="userSpaceOnUse" x="-12" y="-12" width="24" height="24"><rect x="-12" y="-12" width="24" height="24" fill="#fff" stroke="none"/><path class="ring" d="M10.6 0A10.6 4.2 0 0 1 -10.6 0" stroke="#000" stroke-width="3.2"/></mask><mask id="market-body" maskUnits="userSpaceOnUse" x="-30" y="-30" width="60" height="60"><rect x="-30" y="-30" width="60" height="60" fill="#fff" stroke="none"/><circle r="7.5" fill="#000" stroke="none"/></mask><circle r="6.8" mask="url(#market-ring)" vector-effect="non-scaling-stroke"/><g mask="url(#market-body)"><path class="ring" vector-effect="non-scaling-stroke" d="M-10.6 0A10.6 4.2 0 0 1 10.6 0"/></g><path class="ring" vector-effect="non-scaling-stroke" d="M10.6 0A10.6 4.2 0 0 1 -10.6 0"/></g>',
};
// 아이콘 단추의 안. 이름은 화면에는 보이지 않고 읽어 주는 데 쓴다.
export const pageIcon = (name) => `<svg viewBox="0 0 24 24" aria-hidden="true">${PAGE_ICONS[name]}</svg><span>${name}</span>`;
const STAR = '<svg class="star" viewBox="0 0 20 20" aria-hidden="true"><path d="M10 1.7c.8 5.2 3.1 7.5 8.3 8.3-5.2.8-7.5 3.1-8.3 8.3-.8-5.2-3.1-7.5-8.3-8.3 5.2-.8 7.5-3.1 8.3-8.3Z"/></svg>';
const MIC = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.5a3 3 0 0 1 3 3v5a3 3 0 0 1-6 0v-5a3 3 0 0 1 3-3ZM5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3"/></svg>';
const SEND = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19.5V5M5.5 11.5 12 5l6.5 6.5"/></svg>';
const STOP = '<svg viewBox="0 0 14 14" aria-hidden="true"><rect width="14" height="14" rx="3"/></svg>';
// 대화 화면의 맨 오른쪽 단추가 하는 일마다의 그림과 이름.
const DOES = { send: [SEND, "보내기"], stop: [STOP, "멈추기"] };
// 입력 칸 하나에 적는 글자 수.
export const LONGEST = 1000;

const make = (tag, className = "", more = {}) => Object.assign(document.createElement(tag), { className, ...more });
// `dock`은 두 줄의 마디, `talk`은 입력 칸(`area`), 무엇에 관한 말인지 쓰는 꼬리표(`chip`), 음성 모드를 여는 단추(`mic`), 보내거나 멈추는 단추(`tool`)가 든 상자다.
// `chat`은 열려 있는 대화 화면이 입력 칸에서 받는 일이다. `topic`은 보고 있는 화면이 정한 대상, `about`은 적는 말이 가리키는 대상이고, 대상은 꼬리표에 쓰는 이름(`label`)과 서버에 보내는 말(`words`)이다. `last`는 마지막에 본 페이지다.
let dock = null, talk, area, mic, tool, chip, chat = null, topic = null, about = null, last = "";
const bar = () => dock?.querySelector("nav.jump");

// `tool`은 대화 화면에서 적은 글이 있으면 보내고, 답을 처리하는 동안에는 적는 글과 상관없이 그 일을 멈춘다. 할 일이 없으면 감춘다.
export const ready = () => {
  if (!dock) return;
  const working = chat?.working(), does = working ? "stop" : chat && area.value.trim() ? "send" : "";
  tool.hidden = !does;
  if (does && tool.dataset.does !== does) {
    tool.dataset.does = does;
    tool.innerHTML = DOES[does][0];
    tool.setAttribute("aria-label", DOES[does][1]);
  }
  tool.disabled = working === "stopping" || does === "send" && !!chat?.busy();
  area.style.height = "auto";
  area.style.height = `${area.scrollHeight}px`;
};
// 적는 말이 가리키는 대상을 정한다. 대화 화면에서는 꼬리표로 보인다.
export const point = (to) => {
  about = to ?? null;
  if (!dock) return;
  chip.hidden = !about;
  chip.firstChild.textContent = about?.label ?? "";
};
// 대상을 서버에 보낼 말로 꺼내고 지운다. 첫 말에만 붙는다.
export const pointed = () => {
  const words = about ? `${about.words}: ` : "";
  point(null);
  return words;
};
const open = (voice) => {
  if (voice) wake();
  descend({ chat: 1 }, { voice, about: about ?? topic ?? undefined });
};
const send = () => {
  const text = area.value.trim();
  if (!text || !chat || chat.busy()) return;
  area.value = "";
  chat.send(pointed() + text);
  ready();
};
const measure = () => { if (dock.isConnected) document.documentElement.style.setProperty("--low", `${dock.offsetHeight}px`); };
// 자판이 올라온 동안(`typing`)에는 아이콘 줄을 감추고 입력 칸을 자판의 위 끝에 붙인다. 다른 입력 칸의 자판에는 따라 올라가지 않는다. 대화 화면은 통째로 자판 위의 높이에 맞추므로 늘 함께 올라간다.
// 홈 화면에 둔 앱에서는 자판이 올라오면 `innerHeight`도 함께 줄므로, 같은 폭에서 글을 적기 시작하기 전의 높이와 견준다.
let wide = 0, tall = 0;
const lift = () => {
  if (!dock) return;
  const { offsetTop, height } = visualViewport;
  const at = document.activeElement, writing = at === area || !!chat && at.matches("input, textarea");
  if (wide !== innerWidth || !writing) [wide, tall] = [innerWidth, 0];
  tall = Math.max(tall, innerHeight, height);
  const up = writing && tall - height > 120;
  dock.classList.toggle("typing", up);
  dock.style.top = up ? `${offsetTop + height}px` : "";
};
const build = () => {
  dock = make("div", "dock");
  const row = dock.appendChild(make("div", "chat-row"));
  talk = row.appendChild(make("div", "talk", { innerHTML: STAR }));
  area = talk.appendChild(make("textarea", "chat-input", { rows: 1, maxLength: LONGEST, placeholder: "무엇이든 말해 주세요" }));
  chip = talk.appendChild(make("div", "chip", { hidden: true, innerHTML: '<span></span><button type="button" aria-label="이 대상 빼기">✕</button>' }));
  mic = talk.appendChild(make("button", "chat-mic", { type: "button", innerHTML: MIC, ariaLabel: "음성으로 대화하기" }));
  tool = talk.appendChild(make("button", "chat-tool", { type: "button" }));
  area.addEventListener("input", ready);
  area.addEventListener("focus", () => { if (chat) return chat.focus(); if (!query.get("chat")) { feelPress(); open(false); } });
  // 자판이 따로 있는 기기에서는 Enter로 보내고 Shift+Enter로 줄을 바꾼다.
  area.addEventListener("keydown", (event) => {
    if (event.key !== "Enter" || event.shiftKey || event.isComposing || !matchMedia("(pointer: fine)").matches) return;
    event.preventDefault();
    send();
  });
  // 상자의 어디를 눌러도 입력 칸을 누른 것과 같다. 자판이 올라온 동안 단추를 눌러도 자판은 그대로 둔다.
  talk.addEventListener("pointerdown", (event) => { if (event.target !== area && document.activeElement === area) event.preventDefault(); });
  talk.addEventListener("click", ({ target }) => { if (!target.closest("button, textarea")) area.focus(); });
  tool.addEventListener("click", () => {
    feelPress();
    if (tool.dataset.does === "stop") chat.stop(); else send();
  });
  mic.addEventListener("click", () => { feelPress(); if (chat) chat.voice(); else open(true); });
  chip.lastChild.addEventListener("click", () => { feelPress(); point(null); });
  ["resize", "scroll"].forEach((type) => visualViewport.addEventListener(type, lift));
  area.addEventListener("blur", lift);
  new ResizeObserver(measure).observe(dock);
};
const show = (on) => {
  if (on === !!dock?.isConnected) return;
  if (on) {
    if (!dock) build();
    document.body.append(dock);
    ready();
    measure();
  } else {
    dock.remove();
    document.documentElement.style.removeProperty("--low");
  }
};
// 대화 상자(`talk`)는 본인을 확인했거나 확인한 적이 있는 기기에만 둔다. 로그인하지 않은 홈 화면 앱에는 아이콘 줄만 둔다.
const mine = () => !locked() && !refused(HOME_DENIED) && !!(homeHeld() || assetFlagged());
export const own = (on) => {
  if (on) show(true);
  dock?.classList.toggle("mine", on);
  if (dock && !on && !bar()) show(false);
};
// 리포트 화면의 아이콘 줄을 둔다(`report.ts` `jump`). `null`이면 걷는다.
export const lay = (nav) => {
  bar()?.remove();
  if (!nav) return own(!!dock?.classList.contains("mine"));
  show(true);
  dock.append(nav);
  measure();
};
// 리포트 화면에서 보고 있는 페이지를 적어 둔다.
export const seen = (page) => { last = page; };
// 세부 화면의 두 줄. 아이콘을 누르면 그 페이지로 돌아간다. 마지막에 본 페이지의 아이콘을 밝게 두고, 주소로 바로 연 화면이면 `page`의 아이콘을 밝게 둔다.
// 본인을 확인하기 전이면 확인한 뒤에 둔다.
export const deepen = (page) => {
  const { signal } = life;
  const settle = () => {
    if (signal.aborted || !mine() || bar()) return;
    own(true);
    const nav = make("nav", "jump"), lever = nav.appendChild(make("i", "lever"));
    PAGES.forEach((name) => {
      const on = name === (last || page), button = nav.appendChild(make("button", on ? "on" : "", { type: "button", innerHTML: pageIcon(name) }));
      button.addEventListener("click", () => { feelPress(); rise(name); });
    });
    lay(nav);
    const on = nav.querySelector(".on");
    Object.assign(lever.style, { width: `${on.offsetWidth}px`, transform: `translateX(${on.offsetLeft}px)` });
  };
  settle();
  document.addEventListener(HELD, settle, { signal });
};
// 새 화면을 그리기 직전에 앞 화면의 아이콘 줄과 대상을 걷는다.
export const clear = () => {
  topic = null;
  if (!dock) return;
  bar()?.remove();
  point(null);
  ready();
};
// 보고 있는 화면이 정하는 대상. 이 화면에서 대화를 열면 첫 말에 붙는다.
export const regard = (to) => { topic = to; };
// 대상(`to`)을 정해 대화를 연다. 누른 손길 안에서 불러야 자판이 올라온다.
export const ask = (to) => { point(to); area.focus(); };

// 대화 화면이 쓰는 것. `join`은 입력 칸이 받는 일(`given`)을 넘기고, 화면을 떠날 때 `null`을 넘긴다.
export const join = (given) => {
  chat = given;
  if (!given) swap(null);
  lift();
  ready();
};
// 입력 칸 대신 둘 마디(`nodes`)를 정한다. `null`이면 입력 칸을 다시 둔다.
export const swap = (nodes) => {
  if (!dock) return;
  [...talk.parentNode.children].forEach((node) => node === talk || node.remove());
  talk.hidden = !!nodes;
  if (nodes) talk.after(...nodes);
};
export const fill = (text) => { area.value = text.slice(0, LONGEST); ready(); area.focus(); };
export const unfocus = () => area?.blur();
// 읽지 않은 제안이 있으면 입력 칸의 별에 빨간 점을 붙인다.
export const unreadDot = (unread) => {
  talk?.classList.toggle("new", unread > 0);
  area?.setAttribute("aria-label", unread > 0 ? "대화, 읽지 않은 제안 있음" : "대화");
};

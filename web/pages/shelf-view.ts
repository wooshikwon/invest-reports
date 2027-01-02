// @ts-nocheck
import "./shelf-view.css";
import { askSheet } from "./ask-sheet";
import { assetText } from "./asset-view";
import { more } from "./home-view";
import { homeAsk } from "../shared/account";
import { PLAIN } from "../shared/plain";
// 목표 페이지의 모음. 모음은 나중에 다시 꺼내 볼 것을 쌓아 두는 곳이라 기한과 진행 막대가 없다. 모든 모음이 같은 줄(이름, 한 줄 설명, 꼬리표, 사진)을 쓰고, 항목 안쪽은 항목 화면(`item-view.ts`)이 모음의 형식대로 그린다.
// 모음과 항목은 홈 값의 `shelves`에 있다. 넣고 고치는 일은 대화가 하고, 이 파일은 대화에 보낼 말을 적는 상자를 연다.
export const MANY = 30;     // 한 번에 보이는 항목의 수
const SEARCH = 8, BATCH = 60, STACK = 3;     // 검색 칸을 두는 항목의 수, 한 번에 받는 사진의 수, 모음 한 줄에 겹쳐 보이는 사진의 수
const quoted = (text) => assetText(text).replaceAll('"', "&quot;"), plain = (text) => text.toLowerCase().replace(/\s/g, "");
const shot = ({ photo }) => (photo ? `<img data-thumb="${photo}" alt="">` : "");
// `전체` 쪽에서 모음 하나의 줄.
export const shelfRow = ({ id, name, items }) => `<button type="button" class="shelf-row" data-shelf-turn="${id}"><span class="words"><strong>${assetText(name)}<b>${items.length}개</b></strong><small>${items.length ? `최근에 넣은 것: ${assetText(items[0].name)}` : "아직 넣은 것이 없어요"}</small></span><span class="stack">${items.filter(({ photo }) => photo).slice(0, STACK).map(shot).join("")}</span></button>`;
const itemRow = (item) => `<button type="button" class="shelf-row" data-item="${item.id}"><span class="words"><strong>${assetText(item.name)}</strong>${item.says ? `<small>${assetText(item.says)}</small>` : ""}${item.tags ? `<small class="tags">${assetText(item.tags.join(", "))}</small>` : ""}</span>${shot(item)}</button>`;
// 고른 꼬리표(`tag`)와 찾는 말(`find`)에 맞는 항목의 줄. `count`개까지 보인다.
export const shelfRows = ({ items }, { tag = "", find = "", count = MANY }) => {
  const words = plain(find), list = items.filter((item) => (!tag || item.tags?.includes(tag)) && (!words || plain([item.name, item.says, ...(item.tags ?? []), item.words].join(" ")).includes(words)));
  if (!list.length) return `<p class="shelf-none">${items.length ? "찾는 것이 없어요" : "아직 넣은 것이 없어요<br>링크나 사진, 글을 보내면 정리해서 넣어요"}</p>`;
  return `<div class="goal-box">${list.slice(0, count).map(itemRow).join("")}</div>${more(list, "shelf", count)}`;
};
// 모음 하나의 쪽. 꼬리표는 많이 쓴 것부터 쓴다.
export const shelfPage = (shelf, picked) => {
  const { items, name } = shelf, count = new Map();
  items.forEach(({ tags = [] }) => tags.forEach((tag) => count.set(tag, (count.get(tag) ?? 0) + 1)));
  const tags = [...count].sort((a, b) => b[1] - a[1]).map(([tag]) => tag);
  return `<div class="goal-sub"><span>최근에 넣은 순서</span><span>${items.length}개</span></div>${items.length >= SEARCH ? `<input class="shelf-find" type="search" ${PLAIN} enterkeyhint="search" placeholder="이름이나 내용으로 찾기" aria-label="${quoted(name)}에서 찾기" value="${quoted(picked.find ?? "")}">` : ""}`
    + `${tags.length > 1 ? `<div class="shelf-tags">${["", ...tags].map((tag) => `<button type="button" data-tag="${quoted(tag)}" class="${tag === (picked.tag ?? "") ? "on" : ""}" aria-pressed="${tag === (picked.tag ?? "")}">${assetText(tag) || "전체"}</button>`).join("")}</div>` : ""}<div class="shelf-list">${shelfRows(shelf, picked)}</div>`;
};
// 목록에 쓰는 작은 사진의 번호와 data 주소. 사진의 내용은 바뀌지 않으므로 다시 받지 않는다.
const held = new Map(), asked = new Set();
// `node` 안의 사진 칸을 채운다. 받지 못한 사진은 다음에 그릴 때 다시 받는다.
export const thumbs = (node) => {
  const boxes = () => node.querySelectorAll("img[data-thumb]:not([src])"), fill = () => boxes().forEach((img) => { const src = held.get(img.dataset.thumb); if (src) img.src = src; });
  fill();
  const left = [...new Set([...boxes()].map(({ dataset }) => dataset.thumb))].filter((id) => !asked.has(id));
  for (let i = 0; i < left.length; i += BATCH) {
    const ids = left.slice(i, i + BATCH);
    ids.forEach((id) => asked.add(id));
    homeAsk("/act", { action: "shelf", do: "thumbs", ids }).then((found) => found && Object.entries(found.photos).forEach(([id, data]) => held.set(id, `data:image/jpeg;base64,${data}`)), () => {}).finally(() => { ids.forEach((id) => asked.delete(id)); fill(); });
  }
};
export const putIn = ({ name }) => askSheet({ title: `${assetText(name)}에 넣기`, placeholder: "링크나 글을 붙여 넣어 주세요", hints: [], photos: true, told: (text) => `${name} 모음에 넣어 줘${text ? `: ${text}` : ""}` });
export const newShelf = () => askSheet({ title: "무엇을 모을까요?", placeholder: "예: 읽고 싶은 책", hints: ["읽고 싶은 책", "선물 아이디어", "마셔 본 와인"], told: (text) => `새 모음을 만들어 줘: ${text}` });

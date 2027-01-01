// @ts-nocheck
import "./brief.css";
import { CARET, assetText } from "./asset-view";
import { pageName } from "../shared/chrome";
import { keep, kept } from "../shared/keep";
import { motion } from "../shared/motion";
import { TURNED, life } from "../shared/route";
import { feelPress } from "../shared/telegram";
// 탭마다 맨 위에 두는 요약 카드. 홈의 오늘 브리핑, 라이프, 목표, 투자의 요약이 함께 쓴다. 글은 claude-svr의 home-agent가 쓴다.
// 카드의 제목 줄을 누르면 카드가 머리 상자의 페이지 이름 옆 점으로 줄어들고, 점을 누르면 카드가 그 자리에서 다시 커진다.
// 접은 카드마다 접을 때의 글이 쓰인 때(`at`)를 기기의 `FOLDED`에 남기고 글은 남기지 않는다. 접은 뒤에 새 글을 받으면 점을 밝게 한다.
const FOLDED = "briefs-folded", TIME = { duration: 340, easing: "cubic-bezier(.4, 0, .15, 1)" };
const folded = () => kept(FOLDED) || {};
// 페이지 이름마다 접은 카드. 보고 있는 페이지에 접은 카드가 있을 때만 점을 단다.
const held = new Map();
const dot = Object.assign(document.createElement("button"), { type: "button", className: "brief-dot", innerHTML: "<i></i>" });
const mark = () => {
  const one = held.get(pageName.textContent);
  if (!one) return dot.remove();
  dot.classList.toggle("new", one.fresh);
  dot.setAttribute("aria-label", `${one.title} 펴기${one.fresh ? ", 새 글" : ""}`);
  if (dot.parentNode !== pageName) pageName.append(dot);
};
dot.addEventListener("click", () => { feelPress(); held.get(pageName.textContent)?.open(); });
// 카드(`box`)를 점의 자리로 옮기고 점의 크기로 줄이는 변형.
const shrunk = (box) => {
  const to = dot.firstChild.getBoundingClientRect();
  return { transform: `translate(${to.left - box.left}px, ${to.top - box.top}px) scale(${to.width / box.width}, ${to.height / box.height})`, opacity: .4 };
};
const shift = (nodes, by) => nodes.forEach((node) => node.animate([{ transform: `translateY(${by}px)` }, { transform: "none" }], TIME));
// 페이지(`page`)에 요약 카드를 두게 한다. `tab`은 페이지의 이름이고, `draw`는 페이지를 다시 그린다.
// 돌려주는 함수는 카드의 HTML을 만들고, 글이 없거나 접은 카드면 빈 글자를 돌려준다. `name`은 카드를 가리는 이름, `at`은 쓴 때, `more`는 한 줄 요약(`lead`) 아래에 쓸 HTML이다.
export const briefs = (page, tab, draw) => {
  const { signal } = life;
  const below = (card) => {
    let at = card;
    while (at.parentNode !== page) at = at.parentNode;
    return [...page.children].slice([...page.children].indexOf(at) + 1);
  };
  const open = (name) => {
    const { [name]: _, ...rest } = folded();
    keep(FOLDED, rest);
    const from = motion.matches ? null : dot.firstChild.getBoundingClientRect();
    draw();
    const card = page.querySelector(".brief");
    if (!card) return;
    const box = card.getBoundingClientRect();
    if (box.top < 0 || box.bottom > innerHeight - 100) card.scrollIntoView({ block: "center", behavior: from ? "smooth" : "instant" });
    if (!from) return;
    card.animate([{ transform: `translate(${from.left - box.left}px, ${from.top - box.top}px) scale(${from.width / box.width}, ${from.height / box.height})`, opacity: .4 }, { transform: "none", opacity: 1 }], TIME);
    shift(below(card), -box.height);
  };
  const fold = (card) => {
    const { brief, at } = card.dataset, box = card.getBoundingClientRect(), next = below(card), was = next[0]?.getBoundingClientRect().top;
    keep(FOLDED, { ...folded(), [brief]: at });
    draw();
    if (motion.matches) return;
    // 줄어드는 카드는 다시 그린 페이지 위에 겹쳐 띄우고, 점에 닿으면 지운다.
    Object.assign(card.style, { position: "fixed", left: `${box.left}px`, top: `${box.top}px`, width: `${box.width}px` });
    card.classList.add("leaving");
    document.body.append(card);
    card.animate([{ transform: "none", opacity: 1 }, shrunk(box)], { ...TIME, fill: "forwards" }).finished.finally(() => card.remove());
    const now = next[0]?.isConnected ? next : [...page.children];
    if (now.length) shift(now, was - now[0].getBoundingClientRect().top);
  };
  page.addEventListener("click", ({ target }) => {
    const head = target.closest(".brief h3 button");
    if (!head) return;
    feelPress();
    fold(head.closest(".brief"));
  });
  document.addEventListener(TURNED, mark, { signal });
  signal.addEventListener("abort", () => { held.delete(tab); dot.remove(); }, { once: true });
  return (one) => {
    const was = one && folded()[one.name];
    if (was == null) held.delete(tab);
    else held.set(tab, { title: one.title, fresh: was !== one.at, open: () => open(one.name) });
    mark();
    if (!one || was != null) return "";
    const { name, title, at, lead, more } = one;
    return `<div class="brief" data-brief="${name}" data-at="${at}"><h3><button type="button" aria-label="${title} 접기"><b>${title}</b><time>${at.length > 10 ? `${at.slice(5, 10).replace("-", "/")} ${at.slice(11, 16)}` : ""}</time>${CARET}</button></h3><p>${assetText(lead)}</p>${more}</div>`;
  };
};
export const briefText = (text) => `<p class="more">${assetText(text)}</p>`;

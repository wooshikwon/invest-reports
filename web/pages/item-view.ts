// @ts-nocheck
import "./doc-view.css";
import "./parts.css";
import "./item-view.css";
import { askSheet } from "./ask-sheet";
import { CHECK, assetText } from "./asset-view";
import { fixing } from "./fixing";
import { dayText } from "./goal-figures";
import { develop } from "./home-view";
import { homeAsk } from "../shared/account";
import { keep, kept } from "../shared/keep";
import { feelPress } from "../shared/telegram";
import { viewer } from "../shared/viewer";
// 항목 조각. 사진과 소개 아래에 모음의 형식(`form`)대로 절을 잇는다. 절의 종류와 칸은 claude-svr의 home-agent(`shelves.py` `PARTS`)가 정하고 검사한다.
// 목록에 쓰는 칸은 홈 값의 `shelves`에 있고, 절의 내용은 따로 받는다. 내용이 바뀌어 홈 값의 `sign`이 달라지면 다시 받는다. 글은 대화가 고친다.
// 고른 인분(`serves`)과 마친 단계(`done`)는 기기의 `USED`에 항목의 번호마다 남긴다. 마친 단계는 `STALE`이 지나면 지워, 다음에 만들 때 처음부터 체크한다.
const USED = "item-used", STALE = 12 * 36e5, MOST = 20, TOP = 30;
// 인분을 바꾼 양은 잴 수 있는 단위로 맞춘다. g과 ml은 1, L과 kg은 0.01, 스푼과 큰술, 국자, 꼬집은 1/4, 나머지는 1/2이다. 바꾸지 않은 양은 적힌 값 그대로 쓴다.
const PART = { .25: "1/4", .33: "1/3", .5: "1/2", .67: "2/3", .75: "3/4" }, near = (value, step) => Math.max(step, Math.round(value / step) * step), cut = (value) => Math.round(value * 100) / 100;
const figure = (value, unit, times) => {
  if (/^(g|ml|cc)$/i.test(unit)) return `${times === 1 ? value : near(value * times, value * times < 10 ? .5 : 1)}`;
  if (/^(l|kg)$/i.test(unit)) return `${cut(value * times)}`;
  const now = cut(times === 1 ? value : near(value * times, /스푼|술|국자|꼬집/.test(unit) ? .25 : .5)), whole = Math.floor(now), rest = cut(now - whole);
  return rest && !PART[rest] ? `${now}` : [whole || "", PART[rest]].filter(Boolean).join(" ") || "0";
};
const amountOf = ({ amount, to, unit = "", text }, times) => (text ? `<b class="loose">${assetText(text)}</b>` : amount == null ? "" : `<b>${[amount, to].filter((value) => value != null).map((value) => figure(value, unit, times)).join("~")}${assetText(unit)}</b>`);
// 순서의 글에 `{210|g}`처럼 적힌 양도 인분에 맞춘다.
const stepText = (text, times) => assetText(text).replace(/\{([\d.]+)\|([^{}|]+)\}/g, (_, value, unit) => `<b>${figure(+value, unit, times)}${unit}</b>`);
const heading = (text, tail = "") => `<div class="headed"><h2>${assetText(text)}</h2>${tail}</div>`, group = ({ name }) => (name ? `<h3 class="group">${assetText(name)}</h3>` : "");
const host = (url) => new URL(url).hostname.replace(/^www\./, "");
export function itemPage(page, feed, id, signal) {
  const bar = document.getElementById("issue-bar"), body = Object.assign(document.createElement("div"), { className: "item-body" }), now = Date.now();
  // `item`은 받은 항목, `shelf`는 그 항목의 모음, `sign`은 받은 내용의 표식이다.
  let item = null, shelf = null, sign = "", failed = false, busy = false, { serves = 0, done = [], at = 0 } = kept(USED)?.[id] ?? {};
  if (now - at > STALE) done = [];
  const fix = fixing(page, body, (part) => askSheet({ title: "어떻게 고칠까요?", quote: `${item.name} › ${part}`, placeholder: "바꾸고 싶은 점을 적어 주세요", hints: part === "소개" ? ["더 짧게", "꼬리표를 바꿔 줘", "사진을 빼 줘", "모음에서 지워 줘"] : ["더 짧게", "원본을 다시 확인해 줘", "틀린 곳이 있어"], told: (text) => `${shelf.name} 모음의 ${item.name} 가운데 ${part}: ${text}` }));
  page.replaceChildren(body, fix.node);
  const note = () => {
    const { [id]: _, ...rest } = kept(USED) ?? {}, recent = Object.entries(rest).sort((a, b) => b[1].at - a[1].at).slice(0, MOST - 1);
    keep(USED, Object.fromEntries([...recent, [id, { serves, done, at: Date.now() }]]));
  };
  const base = () => item.parts.find((part) => part.kind === "amounts" && part.serves)?.serves ?? 0, times = () => (serves && base() ? serves / base() : 1);
  const total = () => item.parts.filter(({ kind }) => kind === "steps").reduce((n, { groups }) => n + groups.reduce((m, { items }) => m + items.length, 0), 0);
  const people = ({ serves: first }) => { const now = serves || first; return `<div class="servings"><button type="button" data-serve="-1" aria-label="인분 줄이기"${now <= 1 ? " disabled" : ""}>−</button><span>${now}인분</span><button type="button" data-serve="1" aria-label="인분 늘리기"${now >= TOP ? " disabled" : ""}>+</button></div>`; };
  const DRAW = {
    amounts: (part) => heading(part.name, part.serves ? people(part) : "") + part.groups.map((one) => `${group(one)}<div class="sheet-box amounts">${one.rows.map((row) => `<p><span>${assetText(row.name)}</span>${amountOf(row, times())}</p>`).join("")}</div>`).join("")
      + (times() !== 1 ? `<p class="meta foot">원본 ${base()}인분을 ${serves}인분으로 다시 계산했어요. 불의 세기와 시간은 그대로예요.</p>` : part.note ? `<p class="meta foot">${assetText(part.note)}</p>` : ""),
    steps: (part, count) => heading(part.name, done.length ? `<span><small>${done.length} / ${total()}</small><button type="button" class="again">처음부터</button></span>` : "<small>마친 단계를 누르세요</small>")
      + part.groups.map((one) => `${group(one)}<div class="sheet-box">${one.items.map((text) => { const n = count(), on = done.includes(n); return `<button type="button" class="step${on ? " on" : ""}" data-step="${n}" aria-pressed="${on}">${CHECK}<span>${stepText(text, times())}</span></button>`; }).join("")}</div>`).join(""),
    list: (part) => `${heading(part.name)}<ul class="sheet-box plain">${part.items.map((text) => `<li>${assetText(text)}</li>`).join("")}</ul>`,
    rows: (part) => `${heading(part.name)}<div class="sheet-box pairs">${part.items.map(({ name, text }) => `<p><span>${assetText(name)}</span><b>${assetText(text)}</b></p>`).join("")}</div>`,
    text: (part) => `${heading(part.name)}<div class="prose">${part.text.split(/\n+/).map((line) => `<p>${assetText(line)}</p>`).join("")}</div>`,
  };
  const draw = () => {
    let n = 0;
    const { name, about, tags = [], at: day, url, photo } = item, attr = (text) => assetText(text).replaceAll('"', "&quot;");
    bar.textContent = document.title = shelf.name;
    fix.node.hidden = false;
    body.innerHTML = `${photo ? `<button type="button" class="photo" data-photo="${photo}" aria-label="사진 크게 보기"><img alt=""></button>` : ""}<div class="part item-head" data-block="소개"><h1>${assetText(name)}</h1>${about ? `<p class="about">${assetText(about)}</p>` : ""}`
      + `<p class="from">${tags.map((tag) => `<span class="mark">${assetText(tag)}</span>`).join("")}<span>${dayText(day)}에 넣음</span>${url ? `<a href="${attr(url)}" target="_blank" rel="noopener" aria-label="원본 보기, ${attr(host(url))}">원본 보기</a>` : ""}</p></div>`
      + item.parts.map((part) => `<div class="part" data-block="${attr(part.name)}">${DRAW[part.kind](part, () => n++)}</div>`).join("");
    const box = body.querySelector("[data-photo]");
    if (box) develop(box);
  };
  // 절의 글만 바꿔 사진이 깜빡이지 않게 한다.
  const redraw = () => {
    let n = 0;
    body.querySelectorAll(".part:not(.item-head)").forEach((node, i) => { const part = item.parts[i], html = DRAW[part.kind](part, () => n++); if (["amounts", "steps"].includes(part.kind)) node.innerHTML = html; });
  };
  const say = (text, tail = "") => { fix.node.hidden = true; body.innerHTML = `<p class="status">${text}</p>${tail}`; };
  const load = (next) => {
    if (busy) return;
    busy = true;
    homeAsk("/act", { action: "shelf", do: "read", id: +id }).then((found) => {
      if (signal.aborted || !found) return;
      ({ item } = found);
      sign = next;
      failed = false;
      done = done.filter((n) => n < total());
      draw();
    }, () => {
      if (signal.aborted) return;
      failed = true;
      if (!item) say("내용을 불러오지 못했어요.", '<div class="news-box"><button type="button" class="more" data-again>다시 시도</button></div>');
    }).finally(() => { busy = false; if (item && !signal.aborted) fill(last); });
  };
  const listed = (data) => { for (const one of data.shelves) { const held = one.items.find((other) => other.id === +id); if (held) return [one, held]; } return []; };
  let last = null;
  const fill = (data) => {
    const [one, held] = listed(last = data);
    if (!held) { item = null; sign = ""; fix.stop(); return say("지운 항목이에요."); }
    if (item && shelf.name !== one.name) bar.textContent = document.title = one.name;
    shelf = one;
    if (held.sign === sign) return;
    if (!item && !failed) say("내용을 불러오고 있어요.");
    load(held.sign);
  };
  body.addEventListener("click", (event) => {
    const hit = (name) => event.target.closest(name), photo = hit("[data-photo]"), serve = hit("[data-serve]"), step = hit("[data-step]");
    if (hit("[data-again]")) { feelPress(); failed = false; return fill(last); }
    if (photo) return photo.classList.contains("lost") ? develop(photo) : photo.firstElementChild.src && viewer(photo.firstElementChild);
    if (!serve && !step && !hit(".again")) return;
    feelPress();
    if (serve) serves = (serves || base()) + +serve.dataset.serve;
    else if (step) { const n = +step.dataset.step; done = done.includes(n) ? done.filter((one) => one !== n) : [...done, n]; }
    else done = [];
    note();
    redraw();
  });
  return ({ data }) => fill(data);
}

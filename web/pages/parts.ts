// @ts-nocheck
import "./parts.css";
import { CARET, CHECK, assetText } from "./asset-view";
import { open, rich, sandbox } from "./chat-screen";
import { dayText } from "./goal-figures";
import { seoulToday } from "./home-view";
import { mapView } from "./map";
import { weekday } from "../shared/format";
import { descend } from "../shared/route";
import { feelPress } from "../shared/telegram";
// 문서의 부품. 목표의 문서(`doc-view.ts`)와 대화의 화면이 함께 쓴다. 부품의 칸은 claude-svr의 home-agent(`pages.py` `PARTS`)가 정하고 검사한다.
// 장소(`spots`)와 고를 자리(`slots`)는 번호로 가리킨다. 자리에서 다른 장소를 고르면 그 자리를 쓰는 부품이 모두 바뀐다. 예약한 수와 합계처럼 셀 수 있는 값은 이 파일이 센다.
// 보라색은 고른 것과 끝낸 것에만, 주황색은 사용자가 할 일이 남은 것에만 쓴다.
const svg = (d) => `<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;
const PLANE = svg("M21 4 3 11.5l6 2.5m12-10-5 16-7-6m12-10L9 14v5l3-2.7"), NOTE = svg("M12 4 3 19.5h18L12 4ZM12 10v4.5M12 17v.2");
const text = (value) => assetText(value ?? "").replaceAll('"', "&quot;"), join = (...words) => words.filter(Boolean).join(" · ");
const SIGN = { USD: "$", EUR: "€", GBP: "£", JPY: "¥" };
// 금액. 원은 만 원 단위로 쓰고, 다른 단위는 기호나 단위 이름을 붙인다.
export const won = (v) => (Math.abs(v) < 1e4 ? `${Math.round(v).toLocaleString("ko-KR")}원` : `${(Math.round(v / 1e3) / 10).toLocaleString("ko-KR")}만 원`);
const money = (v, unit = "원") => (unit === "원" ? won(v) : SIGN[unit] ? `${SIGN[unit]}${Math.round(v).toLocaleString("en-US")}` : `${Math.round(v).toLocaleString("en-US")} ${unit}`);
const dated = (day) => `${+day.slice(8)}일 ${weekday(day)}`;

// 번호로 고른 장소. 자리이면 지금 고른 장소다.
const chosen = ({ spots, slots }, one) => { const id = one.spot ?? slots[one.slot]?.pick; return id == null ? {} : { id, ...spots[id] }; };
// 일정 문서에 잡힌 장소마다의 날짜와 시각. 일정 문서가 없으면 undefined다.
export const planOf = ({ pages, spots, slots }) => {
  const days = pages.flatMap(({ parts }) => parts).filter(({ kind }) => kind === "days").flatMap((part) => part.days), plan = {};
  days.forEach(({ date, stops }) => stops.forEach((stop) => { const { id } = chosen({ spots, slots }, stop); if (id != null) (plan[id] ||= []).push(`${+date.slice(8)}일 (${weekday(date)}) ${stop.time}`); }));
  return days.length ? plan : undefined;
};
// 장소 카드의 이름 위에 쓰는 구분. 고른 곳에는 일정에 잡힌 때를, 바꿔 갈 수 있는 곳에는 대안이라고 쓴다.
const standing = ({ plan }, { id }, other) => `<span class="stand">${other ? "대안" : !plan ? "고른 곳" : plan[id] ? `일정 · ${text(plan[id].join(", "))}` : "고른 곳 · 일정에 없어요"}</span>`;
// 비용 줄의 금액. 직접 적은 값이 없으면 장소의 비용이다.
const costOf = (given, row) => row.cost ?? chosen(given, row).cost ?? 0;
// 비용 부품의 합계와 한도까지 남은 돈. 단위는 원이다.
export const budgetSum = (part, given) => {
  const sum = part.days.reduce((total, day) => total + day.rows.reduce((some, row) => some + costOf(given, row), 0), 0) * (part.rate ?? 1);
  return { sum, rest: part.limit - sum };
};
// 장소 부품에서 지금 고른 곳 가운데 예약하는 할 일이 남은 장소.
export const unbooked = (part, given) => {
  const tasks = part.groups.flatMap(({ items }) => items.map((item) => chosen(given, item).task)).filter((id) => id != null);
  return [...new Set(tasks)].map((id) => given.tasks?.find((task) => task.id === id)).filter((task) => task && task.state !== "done");
};
// 예약하는 할 일의 상태. 할 일을 체크하면 예약한 것으로 쓴다.
const booked = (given, { task: id }) => {
  const task = id != null && given.tasks?.find((one) => one.id === id);
  return !task ? "" : task.state === "done" ? '<span class="mark ok">예약함</span>' : `<span class="mark todo">${join("예약 전", task.date && `${dayText(task.date)}까지`)}</span>`;
};
const links = (one) => [one.at && ["길찾기", `https://www.google.com/maps/dir/?api=1&destination=${one.at}`], ...(one.links || []).map(({ label, url }) => [label, url])].filter(Boolean).map(([label, url]) => `<a href="${text(url)}">${text(label)}</a>`).join("");
// 구글 지도의 핀 아이콘. 장소의 이름 오른쪽에 두고, 누르면 구글 지도에서 그곳을 연다.
const GMAP = '<svg viewBox="0 0 92.4 132.4" aria-hidden="true"><path fill="#1a73e8" d="M60.2 2.2C55.8.8 51 0 46.1 0 32 0 19.3 6.4 10.8 16.5l21.8 18.3L60.2 2.2z"/><path fill="#ea4335" d="M10.8 16.5C4.1 24.5 0 34.9 0 46.1c0 8.7 1.7 15.7 4.6 22l28-33.3-21.8-18.3z"/><path fill="#4285f4" d="M46.2 28.5c9.8 0 17.7 7.9 17.7 17.7 0 4.3-1.6 8.3-4.2 11.4 0 0 13.9-16.6 27.5-32.7-5.6-10.8-15.3-19-27-22.7L32.6 34.8c3.3-3.8 8.1-6.3 13.6-6.3"/><path fill="#fbbc04" d="M46.2 63.8c-9.8 0-17.7-7.9-17.7-17.7 0-4.3 1.5-8.3 4.1-11.3l-28 33.3c4.8 10.6 12.8 19.2 21 29.9l34.1-40.5c-3.3 3.9-8.1 6.3-13.5 6.3"/><path fill="#34a853" d="M59.1 109.2c15.4-24.1 33.3-35 33.3-63 0-7.7-1.9-14.9-5.2-21.3L25.6 98c2.6 3.4 5.3 7.3 7.9 11.3 9.4 14.5 6.8 23.1 12.8 23.1s3.4-8.7 12.8-23.2"/></svg>';
const gmap = (one) => (one.map ? `<a class="gmap" href="${text(one.map)}" aria-label="구글 지도에서 ${text(one.name)} 열기">${GMAP}</a>` : "");
// 장소 카드의 이름. 지도의 핀과 같은 번호(`no`)를 주면 번호와 이름이 지도에서 그곳을 보이는 단추다.
const named = (one, no) => `<div class="name">${no && one.at ? `<button type="button" class="face" aria-label="지도에서 ${text(one.name)} 보기"><i>${no}</i><strong>${text(one.name)}</strong></button>` : `<strong>${text(one.name)}</strong>`}${gmap(one)}</div>`;
// 자리의 후보를 그 자리에서 펼쳐 견준다. 값은 지금 고른 곳과의 차이로 쓴다.
const options = (given, slot) => {
  const { pick, spots } = given.slots[slot], now = given.spots[pick];
  return `<div class="options">${spots.map((id) => {
    const one = given.spots[id], gap = one.cost == null || now.cost == null ? null : one.cost - now.cost;
    return `<button type="button" class="option${id === pick ? " on" : ""}" data-pick="${slot}:${id}" aria-pressed="${id === pick}"><strong>${text(one.name)}</strong><span${gap < 0 ? ' class="less"' : ""}>${gap == null ? "" : id === pick ? money(one.cost, one.unit) : gap ? `${gap < 0 ? "−" : "+"}${money(Math.abs(gap), one.unit)}` : "같은 값"}</span>${one.why || one.order ? `<small>${text(one.why || one.order)}</small>` : ""}</button>`;
  }).join("")}</div>`;
};
const swapper = (given, slot, view, acts) => (slot == null || !acts.pick ? "" : `<button type="button" class="mark swap" data-slot="${slot}" aria-expanded="${view.slot === slot}">${view.slot === slot ? "접기" : "다른 곳으로 바꾸기"}</button>`);
const titled = ({ title }) => (title ? `<h2>${text(title)}</h2>` : "");
// 부품 맨 위의 결론과 그 아래의 흐린 글.
const lead = (words, given) => `<p class="lead">${text(words)}</p>${given.meta ? `<p class="meta">${text(given.meta)}</p>` : ""}`;

// 부품마다의 글. `view`는 펼치거나 고른 상태다.
const stopsOf = (day, given) => day.stops.map((stop) => { const one = chosen(given, stop); return { ...one, slot: stop.slot, time: stop.time, go: stop.go, from: stop.from, name: stop.name ?? one.name, order: stop.order ?? one.order }; });
const placesOf = (part, given) => part.items.map((item) => ({ ...chosen(given, item), slot: item.slot, go: item.note }));
// 장소 카드의 묶음마다 [묶음의 이름, 카드]. 자리의 카드는 고른 곳 뒤에 대안(`other`)을 잇는다. `only`는 카드를 거르는 탭이고, 걸러서 빈 묶음은 뺀다.
const PASS = { all: () => true, on: (one) => !one.other, book: (one, given) => !one.other && booked(given, one), other: (one) => one.other };
const groupsOf = (part, given, only = "all") => part.groups.map(({ name, items }) => [name, items.flatMap((item) => {
  const now = chosen(given, item);
  return [{ ...now, slot: item.slot }, ...(item.slot == null ? [] : given.slots[item.slot].spots.filter((id) => id !== now.id).map((id) => ({ id, ...given.spots[id], slot: item.slot, other: true })))];
}).filter((one) => PASS[only](one, given))]).filter(([, list]) => list.length);
// 번호가 지도의 핀과 같은 줄. 누르면 그 줄에 까닭과 비용, 링크를 펼친다. `before`는 고칠 곳의 이름 앞에 붙인다.
const stopRows = (stops, before, given, view, acts) => `<div class="stops">${stops.map((one, n) => {
  const on = n === view.at, marks = `${booked(given, one)}${one.ask ? `<span class="mark todo">${text(one.ask)}</span>` : ""}${swapper(given, one.slot, view, acts)}`;
  return `<div class="stop${on ? " on" : ""}" data-stop="${n}" data-block="${text(`${before}${one.name}`)}"><i>${n + 1}</i><div><div class="head"><button type="button" class="face" aria-expanded="${on}"><small>${text(join(one.time, one.go))}</small><strong>${text(one.name)}</strong>${one.order ? `<span>${text(one.order)}</span>` : ""}</button>${gmap(one)}</div>${marks ? `<div class="marks">${marks}</div>` : ""}${one.slot != null && view.slot === one.slot ? options(given, one.slot) : ""}`
    + `${on ? `<div class="inner">${[one.why, one.book, one.cost != null && `예상 비용은 ${money(one.cost, one.unit)}이에요`].filter(Boolean).map((line) => `<p>${text(line)}</p>`).join("")}<div class="links">${links(one)}</div></div>` : ""}</div></div>`;
}).join("")}</div>`;
const DRAW = {
  days: (part, given, view, acts) => {
    const day = part.days[view.day];
    return `${part.days.length > 1 ? `<div class="days-line" role="tablist">${part.days.map(({ date }, n) => `<button type="button" role="tab" data-day="${n}" aria-selected="${n === view.day}"${n === view.day ? ' class="on"' : ""}>${weekday(date)}<b>${+date.slice(8)}</b></button>`).join("")}</div>` : ""}${lead(day.title, given)}${stopRows(stopsOf(day, given), `${dated(day.date)} `, given, view, acts)}`;
  },
  map: (part, given, view, acts) => `${titled(part)}${stopRows(placesOf(part, given), "", given, view, acts)}`,
  spots: (part, given, view, acts) => {
    const flat = groupsOf(part, given).flatMap(([, list]) => list), left = unbooked(part, given), some = flat.some((one) => !one.other && booked(given, one));
    const tabs = [["all", "전체"], flat.some((one) => one.other) && ["on", "고른 곳"], some && ["book", "예약할 곳"], flat.some((one) => one.other) && ["other", "대안"]].filter(Boolean);
    let n = 0;
    const card = (one) => `<div class="place ${one.other ? "other" : "on"}${n === view.at ? " seen" : ""}" data-stop="${n}" data-spot="${one.id}" data-block="${text(one.name)}">${standing(given, one, one.other)}<div class="top">${named(one, ++n)}${one.cost == null ? "" : `<b>${money(one.cost, one.unit)}</b>`}</div>${[join(one.kind, one.order), one.why, !one.other && one.book].filter(Boolean).map((line) => `<p>${text(line)}</p>`).join("")}`
      + `${one.other ? "" : booked(given, one) + (one.ask ? `<span class="mark todo">${text(one.ask)}</span>` : "")}<div class="links">${links(one)}${one.other && acts.pick ? `<button type="button" data-pick="${one.slot}:${one.id}">이곳으로 바꾸기</button>` : ""}</div></div>`;
    return `${some ? lead(left.length ? `예약할 곳이 ${left.length}곳 남았어요` : "예약을 모두 마쳤어요", given) : given.meta ? `<p class="meta">${text(given.meta)}</p>` : ""}${tabs.length > 1 ? `<div class="tabs">${tabs.map(([id, name]) => `<button type="button" data-only="${id}"${view.only === id ? ' class="on"' : ""} aria-pressed="${view.only === id}">${name}</button>`).join("")}</div>` : ""}`
      + groupsOf(part, given, view.only).map(([name, list]) => `<h3 class="group">${text(name)}</h3><div class="sheet-box">${list.map(card).join("")}</div>`).join("");
  },
  trips: (part) => titled(part) + part.trips.map((one) => `<div class="trip" data-block="${text(one.no)}"><div class="side"><span>${join(dayText(one.date), text(one.no))}</span>${one.state ? `<span class="mark ok">${text(one.state)}</span>` : ""}</div><div class="leg"><div><b>${one.leave}</b><span>${text(one.from)}</span></div>${PLANE}<div><b>${one.arrive}</b><span>${text(one.to)}</span></div></div>${[one.note, one.seat].filter(Boolean).map((line) => `<p>${text(line)}</p>`).join("")}</div>`).join(""),
  notes: (part) => titled(part) + part.items.map(({ name, text: words }) => `<div class="care" data-block="${text(name)}">${NOTE}<div><b>${text(name)}</b><p>${text(words)}</p></div></div>`).join(""),
  rows: (part) => `${titled(part)}<div class="sheet-box" data-block="${text(part.title || "목록")}">${part.items.map(({ name, text: words, value, url, file }) => file ? `<button type="button" class="row" data-file="${text(file)}"><div><strong>${text(name)}</strong>${words ? `<small>${text(words)}</small>` : ""}</div><span>${text(value)}${CARET}</span></button>` : `<div class="row"><div><strong>${url ? `<a href="${text(url)}">${text(name)}</a>` : text(name)}</strong>${words ? `<small>${text(words)}</small>` : ""}</div><span>${text(value)}</span></div>`).join("")}</div>${part.foot ? `<p class="meta foot">${text(part.foot)}</p>` : ""}`,
  budget: (part, given, view, acts) => {
    const { sum, rest } = budgetSum(part, given), rate = part.rate ?? 1, total = (day) => day.rows.reduce((some, row) => some + costOf(given, row), 0);
    return `${lead(rest >= 0 ? `한도까지 ${won(rest)} 남아요` : `한도를 ${won(-rest)} 넘어요`, given)}<div data-block="합계"><p class="total"><b>${won(sum)}</b> <small>/ ${won(part.limit)}</small></p><div class="share">${part.days.map((day) => `<i style="width: ${total(day) * rate / Math.max(part.limit, sum) * 100}%"></i>`).join("")}</div></div>`
      + part.days.map((day) => `<h3 class="group"><span>${dated(day.date)}</span><span>${money(total(day), part.unit)}</span></h3><div class="sheet-box" data-block="${dated(day.date)} 비용">${day.rows.map((row) => {
        const can = row.slot != null && acts.pick, tag = can ? "button" : "div";
        return `<${tag}${can ? ` type="button" data-slot="${row.slot}" aria-expanded="${view.slot === row.slot}"` : ""} class="cost"><small>${text(row.when)}</small><span>${text(row.name ?? chosen(given, row).name)}${can ? `<em>${view.slot === row.slot ? "접기" : "바꾸기"}</em>` : ""}</span><b>${money(costOf(given, row), part.unit)}</b></${tag}>${can && view.slot === row.slot ? options(given, row.slot) : ""}`;
      }).join("")}</div>`).join("");
  },
  choice: (part, given, view, acts) => {
    const { pick, spots, name } = given.slots[part.slot];
    return `<h2>${text(part.title || name)}</h2><div class="sheet-box" data-block="${text(part.title || name)}">${spots.map((id) => {
      const one = { id, ...given.spots[id] }, on = id === pick;
      return `<div class="place ${on ? "on" : "other"}" data-spot="${id}">${standing(given, one, !on)}<div class="top">${named(one)}${one.cost == null ? "" : `<b>${money(one.cost, one.unit)}</b>`}</div>${[one.why, one.order, on && one.book].filter(Boolean).map((line) => `<p>${text(line)}</p>`).join("")}${on ? booked(given, one) : ""}<div class="links">${links(one)}${!on && acts.pick ? `<button type="button" data-pick="${part.slot}:${id}">이것으로 바꾸기</button>` : ""}</div></div>`;
    }).join("")}</div>`;
  },
  checks: (part, given, view, acts) => `${titled(part)}<div class="sheet-box" data-block="${text(part.title || "준비물")}">${part.items.map(({ name, done }, n) => { const tag = acts.tick ? "button" : "div"; return `<${tag}${acts.tick ? ` type="button" role="checkbox" aria-checked="${!!done}" data-check="${n}"` : ""} class="check-row${done ? " on" : ""}"><strong>${text(name)}</strong>${CHECK}</${tag}>`; }).join("")}</div>`,
  text: (part) => `${titled(part)}<div class="words" data-block="${text(part.title || "설명")}"></div>`,
  sheet: (part) => `${titled(part)}<div class="frame" data-block="${text(part.title || part.description)}"></div>`,
};

// 부품 하나(`part`)를 상자(`box`)의 맨 뒤에 그린다. `given`은 `{ spots, slots, tasks, ways, meta }`이고, `spots`와 `slots`는 번호마다의 칸, `tasks`는 목표의 할 일, `ways`는 `앞-뒤` 장소 번호마다의 [경도, 위도] 목록, `meta`는 결론 아래에 쓸 글, `plan`은 `planOf`의 값이다. 뒤의 넷은 없어도 된다.
// `acts`의 `pick(slot, spot)`은 자리에서 장소를 고르고 `tick(item, name, done)`은 준비물을 체크한다. `keep(설명, 값)`은 컴포넌트에서 고른 값을 적고 `say(글)`은 컴포넌트가 건넨 말을 대화로 가져간다. 주지 않은 동작의 단추는 그리지 않는다. 두 함수가 약속(Promise)을 돌려주면 끝날 때까지 단추를 막는다.
// 돌려주는 `fill(part, given)`은 펼친 상태를 지키며 값을 바꿔 그리고, `focus(spot)`은 그 장소를 펼쳐 그 줄을 돌려주며, `stop()`은 부품을 걷는다.
export function partView(box, part, given, acts = {}) {
  const node = Object.assign(document.createElement("section"), { className: `part ${part.kind}-part` }), body = document.createElement("div"), kind = part.kind;
  const today = seoulToday(), view = { day: Math.max(0, part.days ? part.days.findIndex(({ date }) => date === today) : 0), at: -1, slot: null, only: "all" };
  let held = part, known = given, map = null, last = "";
  node.append(body);
  box.append(node);
  const mapping = ["days", "map", "spots"].includes(kind);
  // 지도의 핀과 번호가 같은 줄이나 카드. 장소 카드는 지금 고른 탭(`view.only`)에 보이는 것만이고, 크게 본 지도에는 시각 대신 묶음의 이름을 쓴다.
  const stops = (day = held.days?.[view.day]) => (kind === "map" ? placesOf(held, known) : kind === "spots" ? groupsOf(held, known, view.only).flatMap(([name, list]) => list.map((one) => ({ ...one, time: join(name, one.other && "대안") }))) : stopsOf(day, known));
  const located = () => stops().map((one, n) => ({ ...one, n })).filter((one) => one.at);
  const mapped = () => {
    const shown = located(), all = stops(), spot = (id) => known.spots[id];
    const lines = kind !== "days" ? [] : shown.flatMap((one, i) => {
      const from = one.from ?? shown[i - 1]?.id;
      if (from == null || from === one.id || !spot(from)?.at) return [];
      return [{ line: known.ways?.[`${from}-${one.id}`] ?? [spot(from).at, one.at].map(([lat, lon]) => [lon, lat]) }];
    });
    return { pins: shown.map((one) => ({ name: one.name, at: one.at, no: one.n + 1, note: all[one.n].time })), lines };
  };
  // 지도는 한 번만 만들고 값만 바꾼다. 좌표가 있는 장소가 하나도 없는 날이 이어지면 지도를 두지 않는다.
  const chart = () => {
    if (!mapping) return;
    if (!(held.days ?? [null]).some((day) => stops(day).some((one) => one.at))) { map?.stop(); map = null; return node.querySelector(".map-frame")?.remove(); }
    const now = mapped();
    if (map) return map.fill(now);
    const frame = Object.assign(document.createElement("div"), { className: "map-frame" });
    body.before(frame);
    map = mapView(frame, now, { pick: (n) => { view.at = located()[n].n; draw(); row()?.scrollIntoView({ block: "nearest", behavior: "smooth" }); } });
  };
  const row = () => body.querySelector(`[data-stop="${view.at}"]`);
  const draw = () => {
    // 글과 그림 부품은 본문을 따로 넣으므로 부품의 값까지 견준다. 사용자가 고른 값(`kept`)은 컴포넌트가 이미 그리고 있어 견주지 않는다.
    const html = DRAW[kind](held, known, view, acts), now = kind === "text" || kind === "sheet" ? html + JSON.stringify({ ...held, kept: 0 }) : html;
    if (now === last) return;
    last = now;
    body.innerHTML = html;
    if (kind === "text") body.querySelector(".words").append(...rich(held.text));
    if (kind === "sheet") body.querySelector(".frame").append(sandbox(held, { keep: acts.keep && ((value) => acts.keep(held.description, value)), say: acts.say }));
  };
  const point = () => map?.focus(located().findIndex((one) => one.n === view.at));
  const wait = (done) => { node.inert = true; return Promise.resolve(done).finally(() => { node.inert = false; }); };
  node.addEventListener("click", (event) => {
    const hit = (name) => event.target.closest(name), link = hit("a"), day = hit("[data-day]"), face = hit(".face, .place[data-stop]:has(.face)"), slot = hit("[data-slot]"), pick = hit("[data-pick]"), only = hit("[data-only]"), check = hit("[data-check]"), file = hit("[data-file]");
    if (hit(".map")) return;
    if (link) { event.preventDefault(); return open(link.href); }
    if (!(day || face || slot || pick || only || check || file)) return;
    feelPress();
    if (file) return descend({ file: file.dataset.file });
    if (check) { const n = +check.dataset.check, { name, done } = held.items[n]; return wait(acts.tick(n, name, !done)); }
    if (pick) {
      const [at, spot] = pick.dataset.pick.split(":").map(Number), same = known.slots[at].pick === spot;
      view.slot = null;
      draw();
      return same ? undefined : wait(acts.pick(at, spot));
    }
    if (day) { Object.assign(view, { day: +day.dataset.day, at: -1, slot: null }); draw(); return chart(); }
    if (slot) { const at = +slot.dataset.slot; view.slot = view.slot === at ? null : at; return draw(); }
    if (only) { Object.assign(view, { only: only.dataset.only, at: -1 }); draw(); return chart(); }
    const n = +face.closest("[data-stop]").dataset.stop;
    view.at = view.at === n ? -1 : n;
    draw();
    point();
  });
  draw();
  chart();
  return {
    node,
    fill: (next, more) => {
      const order = () => kind === "spots" && stops().map(({ id }) => id).join(), was = order();
      held = next;
      known = more;
      // 자리에서 다른 장소를 고르면 카드의 순서가 바뀌므로 누른 카드를 푼다.
      if (order() !== was) view.at = -1;
      if (kind === "days" && !held.days[view.day]) Object.assign(view, { day: 0, at: -1 });
      if (!known.slots[view.slot]) view.slot = null;
      draw();
      chart();
    },
    focus: (spot) => {
      if (!mapping) return body.querySelector(`[data-spot="${spot}"]`);
      const day = held.days ? held.days.findIndex((one) => stopsOf(one, known).some(({ id }) => id === spot)) : 0, at = day < 0 ? -1 : stops(held.days?.[day]).findIndex(({ id }) => id === spot);
      if (at < 0) return null;
      Object.assign(view, { day, at });
      draw();
      chart();
      point();
      return row();
    },
    stop: () => { map?.stop(); node.remove(); },
  };
}

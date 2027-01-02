// @ts-nocheck
import "./goals-view.css";
import { CARET, CHECK, assetRow, assetText } from "./asset-view";
import { askSheet } from "./ask-sheet";
import { GOAL } from "../shared/account";
import { briefText, briefs } from "./brief";
import { amount, bar, cells, dayText, dday, isTime, lineChart, pace, planned, shortDay } from "./goal-figures";
import { STEP, confirming, more, rows, sender, seoulToday } from "./home-view";
import { budgetSum, unbooked, won } from "./parts";
import { MANY, newShelf, putIn, shelfPage, shelfRow, shelfRows, thumbs } from "./shelf-view";
import { slider, toast } from "../shared/motion";
import { descend, life, stand } from "../shared/route";
import { scroller } from "../shared/scroller";
import { feelPress } from "../shared/telegram";
// 목표 조각. 목표 페이지의 글씨와 그림은 모두 이 파일과 홈의 목표 절이 함께 쓰는 그림(`goal-figures.ts`)에 있고, 공개 화면(`goals.ts`)은 Worker가 홈 값을 건넨 뒤에만 이 파일을 `import()`로 불러온다.
// 목표와 지표의 값, 할 일의 상태는 claude-svr의 home-agent가 정하고, 이 파일은 받은 값을 그리고 체크와 적은 값, 마침과 그만둠, 지우기를 보낸다. 목표와 문서는 대화에서 만든다. 모음의 줄과 쪽은 `shelf-view.ts`가 그린다.
// 요약 카드 아래의 이름 탭으로 쪽을 넘긴다. 첫 쪽(`전체`)은 모든 목표에서 이번 주에 할 일과 목표마다의 한 줄을, 다음 쪽부터는 목표 하나의 지표, 할 일, 문서를, 그 뒤의 쪽은 모음 하나의 항목을 보인다. 더 볼 것은 그 자리에서 펼친다.
const DOC = {
  map: "M9 4 3.5 6.5v13L9 17l6 2.5 5.5-2.5V4L15 6.5 9 4ZM9 4v13M15 6.5v13", food: "M7 3v7a2.5 2.5 0 0 0 5 0V3M9.5 3v18M17 3c-2 1.5-2.5 4-2.5 7H17m0-7v18", plane: "M21 4 3 11.5l6 2.5m12-10-5 16-7-6m12-10L9 14v5l3-2.7",
  coin: "M12 20a8 8 0 1 0 0-16 8 8 0 0 0 0 16ZM8 9.5l1.7 5 2.3-5 2.3 5 1.7-5M7.5 12h9", swap: "M4 8h14l-3.5-3.5M20 16H6l3.5 3.5", list: "M9 6h11M9 12h11M9 18h11M4.5 6h.1M4.5 12h.1M4.5 18h.1", book: "M5 4.5h11a3 3 0 0 1 3 3v12H8a3 3 0 0 1-3-3v-12ZM5 16.5a3 3 0 0 1 3-3h11",
  run: "M14.5 5.5h.1M8 10l4-2 3 3 3 .5M12 8l-2 5 4 2.5-1 5M10 13l-2 3.5-4 .5", bag: "M5 8h14l-1 12H6L5 8ZM9 8V6.5a3 3 0 0 1 6 0V8", home: "M4 11.5 12 4.5l8 7M6.5 10v9.5h11V10", star: "M12 4l2.4 5 5.6.7-4.1 3.8 1.1 5.5-5-2.8-5 2.8 1.1-5.5L4 9.7 9.6 9 12 4Z", info: "M12 20a8 8 0 1 0 0-16 8 8 0 0 0 0 16ZM12 11v5M12 8v.1", plus: "M12 5v14M5 12h14",
};
const docIcon = (name) => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${DOC[name] || DOC.list}"/></svg>`;
const KIND = { steady: "꾸준히", finish: "끝내기", record: "기록", pile: "쌓기" }, CLOSED = { done: "마침", quit: "그만둠" };
const PLUS = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 3v10M3 8h10"/></svg>';
const TRASH = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2.8 4.4h10.4M6.2 4.4V3a.8.8 0 0 1 .8-.8h2a.8.8 0 0 1 .8.8v1.4M4.2 4.4l.5 8.2a1.1 1.1 0 0 0 1.1 1h4.4a1.1 1.1 0 0 0 1.1-1l.5-8.2M6.7 7v4M9.3 7v4"/></svg>';
const DOTS = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h.01M8 8h.01M13 8h.01"/></svg>';
const CROSS = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="m4 4 8 8m0-8-8 8"/></svg>';
const later = (day, n) => new Date(Date.parse(day) + n * 864e5).toISOString().slice(0, 10);
const named = ({ label, kind }) => assetText(label || KIND[kind]);
const isOpen = ({ state }) => state === "open", writes = ({ kind }) => kind === "record" || kind === "pile";

// 날짜 블록. 한 주가 세로 한 줄이고 월요일이 맨 위다. 한 날은 칠하고, 시작일 앞과 오지 않은 날은 테두리만 둔다. 주가 `WEEKS`보다 적으면 남은 자리를 오지 않은 날로 채운다.
const WEEKS = 20;
const blocks = ({ weeks, days }, { first, closed }, today) => {
  const until = closed || today, done = new Set(days);
  return `<div class="goal-days" role="img" aria-label="${weeks.length}주 동안 ${days.length}일">${Array.from({ length: Math.max(WEEKS, weeks.length) * 7 }, (_, i) => {
    const day = later(weeks[0].date, i);
    return `<i class="${[done.has(day) ? "on" : day < first || day > until ? "off" : "", day === today && !closed && "today"].filter(Boolean).join(" ")}"></i>`;
  }).join("")}</div>`;
};
// 할 일의 칸이 `MOST`개보다 많으면 막대로 그린다.
const MOST = 30;
const FIGURE = {
  steady: blocks,
  finish: ({ total, done }) => (total ? cells(total, done, MOST) : ""),
  record: (one) => (one.values.length > (one.target == null) ? lineChart(one) : ""),
  pile: ({ total, target, plan }) => bar(total / target, plan == null ? null : plan / target),
};
const change = ({ change: gap, unit }) => (gap == null ? "" : gap ? `처음보다 ${amount(Math.abs(gap), unit)} ${gap > 0 ? "늘어남" : isTime(unit) ? "단축" : "줄어듦"}` : "처음과 같음");
// 이름 오른쪽의 글씨. 끝내기는 남은 날, 꾸준히는 지난주, 기록은 처음과의 차이, 쌓기는 계획과의 차이다.
const SIDE = { steady: ({ weeks }) => (weeks.length > 1 ? `지난주 ${weeks.at(-2).count}일` : ""), finish: (_, { left }) => dday(left), record: change, pile: pace };
const none = (text) => `<b class="none">${text}</b>`, over = (value, whole) => `<b>${assetText(value)}</b> <small>/ ${assetText(whole)}</small>`;
const VALUE = {
  steady: ({ weeks, times }, { state }) => over(`${state === "open" ? "이번 주" : "마지막 주"} ${weeks.at(-1).count}`, `${times}일`),
  finish: ({ total, done }) => (total ? over(done, `${total}개`) : none("할 일 없음")),
  record: ({ values, unit }) => (values.length ? `<b>${assetText(amount(values.at(-1).value, unit))}</b>` : none("기록 없음")),
  pile: ({ total, target, unit }) => over(amount(total, isTime(unit) ? unit : ""), amount(target, unit)),
};
const remain = ({ last, left }) => (left == null ? "" : left > 0 ? `${dayText(last)}까지 ${left}일 남았어요` : left ? `기한이 ${-left}일 지났어요` : "오늘까지예요");
const upNext = ({ title, date }) => `다음: ${title}, ${dayText(date)}`;
// 그림 아래의 글씨. 이름 오른쪽에 남은 날을 쓰지 않는 지표에는 남은 날을 함께 쓴다.
const FOOT = {
  steady: (one, goal) => ["채운 칸은 한 날, 빈 칸은 하지 않은 날이에요", remain(goal)],
  finish: ({ next, total }, { tasks, state }) => [next ? upNext(next) : isOpen({ state }) && tasks.some((task) => task.state === "missed") && "기한이 지난 할 일이 남았어요", !total && isOpen({ state }) && "할 일은 대화에서 더할 수 있어요"],
  record: (one, goal) => [remain(goal)],
  pile: ({ plan, unit }, goal) => [plan != null && `흰 선은 ${isOpen(goal) ? "오늘" : "끝낸 날"}까지 계획한 ${amount(planned(plan), unit)}이에요`, remain(goal)],
};
// 그 할 일로 예약하는 장소가 든 문서와 장소의 번호. 장소 카드가 있는 문서, 동선, 대안의 순서로 찾는다.
const linked = ({ pages = [], spots = {}, slots = {} }, id) => {
  const spot = Object.keys(spots).find((key) => spots[key].task === id);
  if (spot === undefined) return null;
  const has = (one) => one.spot === +spot || slots[one.slot]?.spots.includes(+spot);
  const held = { spots: ({ groups }) => groups.some(({ items }) => items.some(has)), days: ({ days }) => days.some(({ stops }) => stops.some(has)), choice: has };
  const doc = Object.keys(held).map((kind) => pages.find(({ parts }) => parts.some((part) => part.kind === kind && held[kind](part)))).find(Boolean);
  return doc ? { id: doc.id, name: doc.name, spot: +spot } : null;
};
// 할 일 한 줄. 이름 아래에 할 날과 시각을, 되풀이하는 일은 규칙과 시각을 쓴다. `from`은 여러 목표의 할 일을 모은 목록에서 날짜 뒤에 쓰는 목표 이름이다. 체크할 수 있는 일은 줄을 눌러 체크한다.
// 할 일로 예약하는 장소가 문서에 있으면 왼쪽 동그라미로 체크하고, 글을 누르면 그 문서를 연다. 끝난 목표의 할 일은 누르지 못한다.
const task = (goal, { id, title, date, time, rule, state }, from = "") => {
  const open = isOpen(goal), can = open && !!state, doc = open && linked(goal, id), on = state === "done" ? " on" : "", when = [rule || (date && dayText(date)), time].filter(Boolean).join(" "), tail = state === "missed" ? (open ? "지남" : "안 함") : "";
  const words = [[assetText(when), tail && `<em>${tail}</em>`].filter(Boolean).join(" "), from && assetText(from)].filter(Boolean).join(" · "), text = `<span class="words"><strong>${assetText(title)}</strong><small>${words}</small></span>`, check = `data-task="${id}" role="checkbox" aria-checked="${!!on}"`;
  const label = assetText(title).replaceAll('"', "&quot;");
  if (!doc) return `<div class="goal-task${on}${can ? "" : " still"}" data-goal="${goal.id}"${can ? ` ${check} tabindex="0"` : ""}><span class="tick">${can || on ? CHECK : ""}</span>${text}</div>`;
  return `<div class="goal-task${on}${can ? "" : " still"}" data-goal="${goal.id}">${can ? `<button type="button" class="tick" ${check} aria-label="${label}">${CHECK}</button>` : `<span class="tick">${on && CHECK}</span>`}<button type="button" class="go" data-doc="${doc.id}" data-spot="${doc.spot}">${text}<span class="pill">${assetText(doc.name)}</span></button></div>`;
};
// 지난 기록의 줄. 기록과 쌓기는 날짜마다의 값을 늦은 것부터 쓰고, 진행 중인 목표에서는 누르면 고친다. 꾸준히는 지난주부터 주마다 한 날수를 쓴다.
const history = (one, open) => (writes(one)
  ? one.values.map(({ date, value }) => { const row = assetRow(dayText(date), "", assetText(amount(value, one.unit))); return open ? row.replace('"asset-item"', `"asset-item" role="button" tabindex="0" data-day="${date}"`) : row; }).reverse()
  : one.kind === "steady" ? one.weeks.slice(0, -1).map(({ date, count }) => assetRow(`${shortDay(date)} ~ ${shortDay(later(date, 6))}`, "", `${count}일`)).reverse() : []);

// 값을 적는 상자. 하루에 값 하나이고, 이미 적은 날짜(`day`)를 고르면 그 값을 고친다. 적은 값의 날짜를 바꾸면 새 날짜에 적은 뒤 앞 날짜의 값을 지운다. 단위가 초인 값은 시간, 분, 초로 나눠 적는다.
const CLOCK = [["시간", 3600], ["분", 60], ["초", 1]], TOP = 1e9;
const valueSheet = (one, day, act) => {
  const sheet = Object.assign(document.createElement("div"), { className: "help-card home home-note goal-sheet" }), { signal } = life, today = seoulToday(), units = isTime(one.unit) ? CLOCK : [[one.unit, 1]];
  sheet.innerHTML = `<div class="card"><h3>${day ? "기록 고치기" : "기록 적기"}<button type="button" class="close" aria-label="닫기">✕</button></h3><fieldset><div class="line"><label class="chip"><b></b><input type="date" max="${today}" aria-label="날짜"></label></div>`
    + `<div class="line">${units.map(([unit]) => `<label><input inputmode="decimal" autocomplete="off" enterkeyhint="done" maxlength="14" aria-label="${assetText(unit || "값").replaceAll('"', "&quot;")}"><span>${assetText(unit)}</span></label>`).join("")}</div>`
    + `${one.kind === "pile" ? "<p>그날 한 양을 모두 더해서 적어요.</p>" : ""}<p role="status" hidden></p><div class="act${day ? "" : " one"}">${day ? '<button type="button" class="remove">지우기</button>' : ""}<button type="button" class="send">저장</button></div></fieldset></div>`;
  const at = (name) => sheet.querySelector(name), date = at("[type=date]"), boxes = [...sheet.querySelectorAll("[inputmode]")], held = () => one.values.find((item) => item.date === date.value);
  let quit = () => {}, picked = day || today, base = "";
  const tell = (text) => { at("[role=status]").textContent = text; at("[role=status]").hidden = !text; };
  // 적은 값. 비었거나 수가 아니면 `null`이다.
  const read = () => {
    const texts = boxes.map((box) => box.value.replaceAll(",", "").trim());
    if (!texts.some(Boolean) || texts.some((text) => !/^(\d+(\.\d+)?)?$/.test(text))) return null;
    const value = texts.reduce((total, text, i) => total + text * units[i][1], 0);
    return value <= TOP ? value : null;
  };
  const wrote = () => JSON.stringify([date.value, boxes.map((box) => box.value)]);
  const paint = () => { date.previousSibling.textContent = dayText(date.value); at(".send").disabled = read() == null; };
  const put = (value) => { let left = value; boxes.forEach((box, i) => { const part = units.length === 1 ? left : i < 2 ? Math.floor(left / units[i][1]) : left; box.value = value == null || units.length > 1 && !part ? "" : `${part}`; left -= part * units[i][1]; }); };
  const room = () => Object.assign(sheet.style, { top: `${visualViewport.offsetTop}px`, height: `${visualViewport.height}px` });
  const shut = () => {
    quit();
    sheet.remove();
    signal.removeEventListener("abort", shut);
    visualViewport.onresize = visualViewport.onscroll = null;
  };
  const leave = () => {
    if (at("fieldset").disabled || wrote() === base) return shut();
    quit = confirming("저장하지 않고 닫을까요?", "", shut);
  };
  // 요청을 차례로 보낸다. 기다리는 동안에는 닫기 단추만 누를 수 있다. 상자를 이미 닫았으면 적지 못한 이유를 화면 아래에 띄운다.
  const send = async (list, failed) => {
    at("fieldset").disabled = true;
    for (const body of list) {
      const heard = await act({ action: "goal", measure: one.id, ...body });
      if (heard === true) continue;
      const why = heard === "404" ? "그사이 지운 기록이에요." : failed;
      at("fieldset").disabled = false;
      if (sheet.isConnected && heard !== "404") return tell(why);
      toast(why);
      return shut();
    }
    shut();
  };
  date.value = picked;
  put(held()?.value);
  paint();
  base = wrote();
  sheet.addEventListener("input", ({ target }) => {
    // 날짜는 비울 수 없으므로, 지우면 고르기 전 날짜로 되돌린다. 새로 적을 때 이미 적은 날짜를 고르면 그 값을 보인다.
    if (target === date) {
      picked = date.value ||= picked;
      if (!day && held()) put(held().value);
    }
    paint();
  });
  sheet.addEventListener("keydown", ({ key, target }) => { if (key === "Enter" && target.matches("[inputmode]")) target.blur(); });
  sheet.addEventListener("click", (event) => {
    const hit = (selector) => event.target.closest(selector);
    if (event.target === sheet || hit(".close")) return leave();
    // 컴퓨터의 브라우저는 날짜 칸의 글씨를 눌러도 고르는 판을 띄우지 않는다.
    if (event.target === date) return date.showPicker?.();
    if (!hit("button")) return;
    feelPress();
    if (hit(".send")) {
      if (day && wrote() === base) return shut();
      tell("저장하고 있어요.");
      return send([{ do: "value", date: date.value, value: read() }, ...(day && day !== date.value ? [{ do: "value-remove", date: day }] : [])], "저장하지 못했어요. 다시 눌러 주세요.");
    }
    quit = confirming("이 기록을 지울까요?", "", () => { tell("지우고 있어요."); send([{ do: "value-remove", date: day }], "지우지 못했어요. 다시 눌러 주세요."); });
  });
  signal.addEventListener("abort", shut);
  visualViewport.onresize = visualViewport.onscroll = room;
  document.body.append(sheet);
  room();
};

// 지표가 목표에 얼마나 왔는지의 비율. 견줄 목표값이 없으면 `null`이다.
const SHARE = {
  steady: ({ weeks, times }) => weeks.at(-1).count / times,
  finish: ({ total, done }) => (total ? done / total : null),
  record: ({ values, target }) => { const [first, last] = [values[0]?.value, values.at(-1)?.value]; return target == null || first == null ? null : first === target ? 1 : Math.max(0, (last - first) / (target - first)); },
  pile: ({ total, target }) => total / target,
};
// 문서 칸의 아래 글. 정하지 않은 것(`ask`)이 먼저이고, 없으면 적어 둔 상태나 맨 앞 부품에서 센 값을 쓴다. 사용자가 할 일이 남은 글은 주황으로 쓴다.
const COUNT = {
  days: ({ days }) => { const [from, to] = [days[0].date, days.at(-1).date]; return from === to ? shortDay(from) : `${shortDay(from)}~${from.slice(0, 7) === to.slice(0, 7) ? +to.slice(8) : shortDay(to)}`; },
  spots: (part, goal) => { const left = unbooked(part, goal).length; return left ? `<b>예약 ${left}곳 남음</b>` : `${part.groups.reduce((n, { items }) => n + items.length, 0)}곳`; },
  budget: (part, goal) => won(budgetSum(part, goal).sum),
  checks: ({ items }) => `${items.filter(({ done }) => done).length}/${items.length}`,
};
const told = ({ ask, state, parts, checked }, goal) => (ask ? `<b>${assetText(ask)}</b>` : state ? assetText(state) : parts[0] && COUNT[parts[0].kind]?.(parts[0], goal) || (checked ? `${shortDay(checked)} 확인` : ""));
const tiles = (goal) => `<div class="goal-docs">${(goal.pages || []).map((doc) => `<button type="button" data-doc="${doc.id}">${docIcon(doc.icon)}<strong>${assetText(doc.name)}</strong><small>${told(doc, goal)}</small></button>`).join("")}${isOpen(goal) ? `<button type="button" class="new">${docIcon("plus")}<strong>더하기</strong></button>` : ""}</div>`;

// 보던 쪽의 이름. 문서나 항목을 보고 돌아오면 그 쪽을 다시 연다. 처음에는 `null`이고, 빈 글자는 `전체` 쪽이다. 모음에서 고른 꼬리표와 찾는 말(`picked`)도 함께 지킨다.
let seen = null;
const picked = {};
// 목표 페이지(`page`)를 그리는 함수(`fill`)와 목표 하나의 쪽을 여는 함수(`pick`)를 돌려준다. `goals.ts`가 홈 값(`data`)으로 `fill`을 부른다. `feed.act(body)`는 요청을 서버에 보낸다.
export function goalPage(page, feed) {
  // 목록은 `FEW`개까지 보이고, 숨길 것이 `SPARE`개보다 적으면 모두 보인다. 고른 지표(`measure`)와 펼친 자리(`open`), 지난 기록의 줄 수(`count`), 펼친 끝난 목표(`past`), 마침과 지우기 단추를 꺼낸 목표(`ends`)는 기기에 남기지 않는다.
  const FEW = 5, SPARE = 3, send = sender(feed.act), view = { measure: {}, open: {}, count: {}, past: 0, ends: 0 };
  let last = null, box = null, order = "", at = 0;
  page.innerHTML = '<div class="goal-brief"></div><div class="name-tabs" role="tablist"></div><div class="goal-none"></div>';
  const [top, tabs, none] = page.children;
  const goalOf = (id) => last.data.goals.find((goal) => goal.id === id), opened = () => last.data.goals.filter(isOpen), shelfOf = (id) => last.data.shelves.find((shelf) => shelf.id === id);
  // 이름 탭의 차례대로 쓴 쪽. `전체`, 진행 중인 목표, 모음이다.
  const sidesOf = () => [{ key: "", name: "전체" }, ...opened().map((goal) => ({ key: `goal${goal.id}`, name: goal.name, goal })), ...last.data.shelves.map((shelf) => ({ key: `shelf${shelf.id}`, name: shelf.name, shelf }))], sideAt = (key) => Math.max(0, sidesOf().findIndex((side) => side.key === key));
  const add = Object.assign(document.createElement("button"), { type: "button", className: "shelf-add", hidden: true, innerHTML: `${PLUS}넣기` });
  page.append(add);
  const shownOf = (goal) => goal.measures.find((one) => one.id === view.measure[goal.id]) || goal.measures[0];
  const sub = (text, tail = "") => `<div class="goal-sub"><span>${text}</span>${tail}</div>`;
  const fold = (key, text, tail = "") => `<div class="goal-sub"><button type="button" class="fold" data-open="${key}" aria-expanded="${!!view.open[key]}">${text}${CARET}</button>${tail}</div>`;
  const box5 = (key, list, empty) => {
    const hidden = list.length - FEW, some = hidden >= SPARE && !view.open[key] ? list.slice(0, FEW) : list;
    return `<div class="goal-box">${some.join("") || `<p class="none">${empty}</p>`}${hidden >= SPARE ? `<button type="button" class="unfold" data-open="${key}" aria-expanded="${!!view.open[key]}">${view.open[key] ? "접기" : `${hidden}개 더 보기`}${CARET}</button>` : ""}</div>`;
  };
  // 목표의 지표. 지표가 여럿이면 탭으로 고른다.
  const face = (goal, one, today) => {
    const open = isOpen(goal), many = goal.measures.length > 1;
    return `<div class="goal-face">${many ? "" : `<p class="goal-kind">${named(one)}</p>`}<div class="goal-name"><strong>${assetText(goal.name)}</strong><span>${assetText(open ? SIDE[one.kind](one, goal) : `${dayText(goal.closed)} ${CLOSED[goal.state]}`)}</span></div>`
      + (many ? `<div class="tabs kinds">${goal.measures.map((item) => `<button type="button" data-measure="${item.id}"${item === one ? ' class="on"' : ""} aria-pressed="${item === one}">${named(item)}</button>`).join("")}</div>` : "")
      + `<p class="goal-value">${VALUE[one.kind](one, goal)}</p>${FIGURE[one.kind](one, goal, today)}${FOOT[one.kind](one, goal).filter(Boolean).map((text) => `<p class="goal-foot">${assetText(text)}</p>`).join("")}</div>`;
  };
  // 목표 하나의 쪽. 지난 기록은 접어 두고, 할 일이 없는 목표에서는 펼쳐 둔다. 기록과 쌓기는 지난 기록의 오른쪽 더하기 단추로 값을 적는다.
  const single = (goal, today) => {
    const open = isOpen(goal), one = shownOf(goal), past = history(one, open), log = `log${goal.id}`, left = goal.tasks.filter(({ state }) => state !== "done"), done = goal.tasks.filter(({ state }) => state === "done"), count = view.count[goal.id] ?? FEW;
    view.open[log] ??= !goal.tasks.length && writes(one);
    return face(goal, one, today)
      + (past.length || open && writes(one) ? fold(log, `지난 기록${past.length ? ` ${past.length}` : ""}`, open && writes(one) ? `<button type="button" class="write" aria-label="기록 적기">${PLUS}</button>` : "") + (view.open[log] ? `<div class="goal-log">${past.length ? rows(past.slice(0, count)) + more(past, "count", count) : '<div class="empty">아직 기록이 없어요</div>'}</div>` : "") : "")
      + (goal.tasks.length ? sub("할 일") + box5(`left${goal.id}`, left.map((item) => task(goal, item)), "할 일을 모두 마쳤어요") : "")
      + (done.length ? fold(`done${goal.id}`, `끝낸 일 ${done.length}`) + (view.open[`done${goal.id}`] ? `<div class="goal-box">${done.map((item) => task(goal, item)).join("")}</div>` : "") : "")
      + (goal.pages && (open || goal.pages.length) ? sub("문서") + tiles(goal) : "")
      + ends(goal, open, one);
  };
  // 마침, 그만둠, 지우기는 잘못 누르지 않도록 점 단추를 눌러야 나온다. 나온 줄의 같은 자리에 줄을 접는 단추가 있다.
  const ends = (goal, open, one) => {
    const shown = view.ends === goal.id, turn = `<button type="button" class="turn" data-ends aria-expanded="${shown}" aria-label="${open ? "마침, 그만둠, 지우기" : "다시 하기, 지우기"}">${shown ? CROSS : DOTS}</button>`;
    return `<div class="ends">${!shown ? "" : `${open ? `<button type="button" data-state="quit">${CLOSED.quit}</button><button type="button" data-state="done"${one.reached && one.kind !== "steady" ? ' class="on"' : ""}>${CLOSED.done}</button>` : '<button type="button" data-state="open">다시 하기</button>'}<button type="button" class="remove" aria-label="목표 지우기">${TRASH}</button>`}${turn}</div>`;
  };
  // 목표 한 줄. 이름과 값, 다음 할 일, 얇은 막대를 쓴다.
  const row = (goal) => {
    const [one] = goal.measures, share = SHARE[one.kind](one), next = goal.tasks.find(({ state }) => state !== "done" && state !== "missed");
    return `<button type="button" class="goal-row" data-turn="${goal.id}"><strong>${assetText(goal.name)}</strong><span class="value">${VALUE[one.kind](one, goal)}</span><small>${assetText(next ? upNext(next) : goal.tasks.length ? "할 일을 모두 마쳤어요" : SIDE[one.kind](one, goal) || named(one))}</small>${share == null ? "" : bar(share)}</button>`;
  };
  const board = (open, past, today) => {
    const until = later(today, (7 - new Date(today).getUTCDay()) % 7), soon = open.flatMap((goal) => goal.tasks.filter(({ state, date }) => state !== "done" && date && date <= until).map((item) => [goal, item])).sort(([, a], [, b]) => (a.date + (a.time || "99")).localeCompare(b.date + (b.time || "99")));
    return (open.length ? sub("이번 주에 할 일") + box5("soon", soon.map(([goal, item]) => task(goal, item, goal.name)), "이번 주에 할 일이 없어요") + sub("진행 중인 목표") + `<div class="goal-box">${open.map(row).join("")}</div>` : `<div class="empty">${past.length ? "" : "아직 목표가 없어요<br>"}이루고 싶은 일을 대화에서 말하면 여기에 만들어요</div>`)
      + sub("모음") + (last.data.shelves.length ? `<div class="goal-box">${last.data.shelves.map(shelfRow).join("")}</div>` : "") + '<button type="button" class="shelf-new">새 모음 만들기</button>'
      + (past.length ? fold("past", `끝난 목표 ${past.length}`) + (view.open.past ? `<div class="goal-box">${past.map((goal) => `<button type="button" class="goal-closed" data-past="${goal.id}" aria-expanded="${view.past === goal.id}"><strong>${assetText(goal.name)}</strong><span>${dayText(goal.closed)} ${CLOSED[goal.state]}</span>${CARET}</button>${view.past === goal.id ? `<section class="goal past" data-goal="${goal.id}">${single(goal, today)}</section>` : ""}`).join("")}</div>` : "") : "");
  };
  // 보고 있는 쪽의 사진을 채운다. 목표 탭을 보고 있지 않으면 받지 않는다.
  const look = () => {
    const side = box?.querySelectorAll(".slide > section")[at];
    if (side && !page.classList.contains("off")) thumbs(side);
  };
  const mark = (i) => {
    const left = box && i !== at && view.ends;
    at = i;
    const { key, name, goal, shelf } = sidesOf()[i];
    add.hidden = !shelf;
    stand(goal ? { key: `goal:${goal.id}`, label: name } : shelf ? { key: `shelf:${shelf.id}`, label: name } : null);
    if (!tabs.children[i]) return;
    seen = key;
    [...tabs.children].forEach((tab, n) => { tab.classList.toggle("on", n === i); tab.setAttribute("aria-selected", n === i); });
    [...box?.querySelectorAll(".slide") ?? []].forEach((slide, n) => { slide.inert = n !== i; });
    const on = tabs.children[i];
    tabs.scrollTo({ left: on.offsetLeft - (tabs.clientWidth - on.offsetWidth) / 2, behavior: "smooth" });
    look();
    if (left) { view.ends = 0; draw(); }
  };
  const brief = briefs(page, GOAL, () => draw());
  const put = (node, html) => { if (node.held !== html) { node.held = html; node.innerHTML = html; } };
  // 쪽의 묶음은 진행 중인 목표가 바뀔 때만 새로 만들고, 나머지는 쪽 안의 글만 바꿔 보던 쪽과 펼친 자리를 지킨다.
  const draw = () => {
    const { data } = last, today = seoulToday(), y = scroller.scrollTop, open = opened(), past = data.goals.filter((goal) => !isOpen(goal)), digest = data.digests?.goals, list = sidesOf(), now = JSON.stringify(list.map(({ key, name }) => [key, name]));
    const card = brief(digest && { name: "goals", title: "목표 요약", at: digest.at, lead: digest.lead, more: briefText(digest.text) });
    if (!!card !== !!top.firstChild || top.held !== card) { top.held = card; top.innerHTML = card; }
    if (now !== order || !box) {
      order = now;
      view.ends = 0;
      // 진행 중인 목표가 하나이고 모음이 없으면 그 목표의 쪽부터 연다.
      const start = seen == null ? +(open.length === 1 && list.length === 2) : sideAt(seen);
      box?.remove();
      box = null;
      tabs.hidden = list.length === 1;
      tabs.innerHTML = tabs.hidden ? "" : list.map(({ name, shelf }, n) => `<button type="button" role="tab"${shelf && !list[n - 1].shelf ? ' class="apart"' : ""}>${assetText(name)}</button>`).join("");
      const sides = list.map(({ goal, shelf }) => {
        const side = Object.assign(document.createElement("section"), { className: goal ? "goal" : shelf ? "shelf" : "goal-board" });
        if (goal) side.dataset.goal = goal.id;
        if (shelf) side.dataset.shelf = shelf.id;
        return side;
      });
      fillIn(sides, list, past, today);
      box = slider(sides.map((side) => [side]), none, { fit: true, start, change: mark, feel: true, name: "goal-pages" });
      mark(start);
    } else {
      const sides = [...box.querySelectorAll(".slide > section")];
      fillIn(sides, list, past, today);
      look();
    }
    if (!page.classList.contains("off") && scroller.scrollTop !== y) scroller.scrollTo(0, y);
  };
  const fillIn = (sides, list, past, today) => sides.forEach((side, n) => { const { goal, shelf } = list[n]; put(side, goal ? single(goal, today) : shelf ? shelfPage(shelf, picked[shelf.id] ??= {}) : board(opened(), past, today)); });
  // 찾는 말을 적는 동안에는 목록만 바꿔 자판이 내려가지 않게 한다.
  page.addEventListener("input", ({ target }) => {
    if (!target.matches(".shelf-find")) return;
    const side = target.closest("section"), shelf = shelfOf(+side.dataset.shelf), now = (picked[shelf.id] = { ...picked[shelf.id], find: target.value, count: MANY });
    side.querySelector(".shelf-list").innerHTML = shelfRows(shelf, now);
    side.held = shelfPage(shelf, now);
    thumbs(side);
  });
  const go = (i, still) => { mark(i); box.go(i, still); };
  // 요청을 보내는 동안 그 목표의 단추를 막고, 답을 받으면 서버에 적힌 값으로 다시 그린다. 처리했으면 `true`를 돌려준다.
  const ask = (id, request) => {
    const buttons = [...page.querySelectorAll(`.goal[data-goal="${id}"] .ends button`)];
    buttons.forEach((button) => (button.disabled = true));
    return send({ action: "goal", id, ...request }).then((heard) => { buttons.forEach((button) => (button.disabled = false)); draw(); return heard === true; });
  };
  // 마치거나 그만둔 목표는 `전체` 쪽의 끝난 목표를 펼쳐 보이고, 되돌린 목표는 그 목표의 쪽을 연다.
  const close = (id, state) => ask(id, { do: "edit", state }).then((done) => {
    if (!done) return;
    view.past = state === "open" ? 0 : id;
    view.open.past ||= state !== "open";
    draw();
    go(state === "open" ? opened().findIndex((goal) => goal.id === id) + 1 : 0, true);
    if (state === "open") scroller.scrollTo(0, 0);
    else page.querySelector(`[data-past="${id}"]`)?.scrollIntoView({ block: "center" });
  });
  page.addEventListener("click", (event) => {
    const hit = (selector) => event.target.closest(selector), goal = last && goalOf(+hit("[data-goal]")?.dataset.goal), tab = hit(".name-tabs button"), key = hit("[data-open]"), turned = hit("[data-turn]"), past = hit("[data-past]"), measure = hit("[data-measure]"), state = hit("[data-state]"), ticked = hit("[data-task]"), day = hit("[data-day]"), doc = hit("[data-doc]"), turnedShelf = hit("[data-shelf-turn]"), item = hit("[data-item]"), tag = hit("[data-tag]"), shelf = last && shelfOf(+hit("[data-shelf]")?.dataset.shelf);
    if (tab) {
      const i = [...tabs.children].indexOf(tab);
      if (i === at) return;
      feelPress();
      return go(i);
    }
    if (hit(".shelf-add")) { feelPress(); return putIn(sidesOf()[at].shelf); }
    if (hit(".shelf-new")) { feelPress(); return newShelf(); }
    if (item) { feelPress(); return descend({ item: item.dataset.item }); }
    if (shelf && (tag || hit("[data-more]"))) {
      feelPress();
      const now = picked[shelf.id], line = tag?.parentNode.scrollLeft;
      picked[shelf.id] = tag ? { ...now, tag: tag.dataset.tag, count: MANY } : { ...now, count: (now.count ?? MANY) + MANY };
      draw();
      if (tag) page.querySelector(`section[data-shelf="${shelf.id}"] .shelf-tags`).scrollLeft = line;
      return;
    }
    if (turned || turnedShelf) {
      feelPress();
      go(sideAt(turned ? `goal${turned.dataset.turn}` : `shelf${turnedShelf.dataset.shelfTurn}`));
      return tabs.getBoundingClientRect().top < 0 ? tabs.scrollIntoView({ block: "center" }) : undefined;
    }
    if (key) {
      feelPress();
      view.open[key.dataset.open] = !view.open[key.dataset.open];
      return draw();
    }
    if (past) {
      feelPress();
      view.past = view.past === +past.dataset.past ? 0 : +past.dataset.past;
      view.ends = 0;
      return draw();
    }
    if (!goal) return;
    if (doc) {
      feelPress();
      return descend({ doc: doc.dataset.doc }, { spot: doc.dataset.spot ? +doc.dataset.spot : null });
    }
    if (measure) {
      if (measure.classList.contains("on")) return;
      feelPress();
      view.measure[goal.id] = +measure.dataset.measure;
      view.count[goal.id] = FEW;
      return draw();
    }
    if (hit("[data-more]")) {
      feelPress();
      view.count[goal.id] = (view.count[goal.id] ?? FEW) + STEP;
      return draw();
    }
    if (ticked) {
      const line = ticked.closest(".goal-task"), id = ticked.dataset.task, side = ticked.closest("section");
      if (line.classList.contains("busy")) return;
      feelPress();
      const done = !line.classList.contains("on");
      line.classList.add("busy");
      line.classList.toggle("on", done);
      // 처리하지 못했으면 값이 그대로이므로, 누른 자리를 서버에 적힌 상태로 다시 그린다.
      return send({ action: "schedule", do: "check", id: +id, done }).then(() => { if (!line.isConnected) return; side.held = null; side.closest(".slide > section").held = null; draw(); });
    }
    if (day || hit(".write")) {
      feelPress();
      return valueSheet(shownOf(goal), day?.dataset.day, feed.act);
    }
    if (hit(".new")) {
      feelPress();
      return askSheet({ title: "어떤 문서를 만들까요?", placeholder: "예: 짐 싸기 목록을 만들어 줘", hints: goal.pages.length ? ["준비물 목록", "비용 정리", "참고할 자료 모음"] : ["일정 정리", "준비물 목록", "비용 정리"], told: (text) => `${goal.name} 목표에 문서를 만들어 줘: ${text}` });
    }
    if (hit("[data-ends]")) {
      feelPress();
      view.ends = view.ends === goal.id ? 0 : goal.id;
      return draw();
    }
    if (state) {
      feelPress();
      return close(goal.id, state.dataset.state);
    }
    if (!hit(".remove")) return;
    feelPress();
    confirming("이 목표를 지울까요?", `<p>적은 기록과 할 일, 문서도 함께 지우고 되돌릴 수 없어요.${isOpen(goal) ? " 기록을 남기려면 그만둠을 골라 주세요." : ""}</p>`, () => ask(goal.id, { do: "remove" }));
  });
  // 다른 화면으로 옮기거나 앱을 내려 두면 꺼낸 단추를 접는다.
  const shut = () => { if (view.ends && (page.classList.contains("off") || document.hidden)) { view.ends = 0; draw(); } };
  const watch = new MutationObserver(() => { shut(); look(); });
  watch.observe(page, { attributes: true, attributeFilter: ["class"] });
  document.addEventListener("visibilitychange", shut, { signal: life.signal });
  life.signal.addEventListener("abort", () => watch.disconnect(), { once: true });
  return {
    fill: (given) => { last = given; draw(); },
    // 목표나 모음(`kind`) 하나의 쪽을 열고, 요약 카드가 위에 있으면 화면을 옮길 자리인 이름 탭을 돌려준다.
    pick: (id, kind = "goal") => {
      const i = sideAt(`${kind}${id}`);
      go(i, true);
      return i && top.firstChild ? tabs : null;
    },
  };
}

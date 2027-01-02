// @ts-nocheck
import "./month-view.css";
import { CHEVRON, assetText } from "./asset-view";
import { PLUS, apart, dayOf, knownDays, labeled, later, longDay, rows, scheduleSheet, sender, seoulToday, soon, tasks, tick, weekOf, weeksOf } from "./home-view";
import { life, returned, reveal } from "../shared/route";
import { scroller } from "../shared/scroller";
import { feelPress, feelSlide } from "../shared/telegram";
// 월 달력 조각. 공개 화면(`month.ts`)은 Worker가 홈 값을 건넨 뒤에만 이 파일을 불러온다.
// 달마다 한 묶음(`.month`)이고, 달 이름과 요일을 쓴 머리는 그 달을 보는 동안 제목 띠 아래에 붙는다. 일정은 지수색 띠, 거래 예정은 회색 띠로 그린다. 매일 하는 일은 그리지 않는다.
// 처음 본 날이 있는 달부터 여섯 달 뒤까지, 그보다 늦은 일정이 있으면 그 달까지 둔다. 되풀이하는 일정과 공휴일은 서버가 여섯 달 뒤까지 보낸다.
const AHEAD = 6;
// 한 주에 그리는 띠의 줄 수. 일정이 더 많은 날은 마지막 줄에 나머지의 수를 쓴다.
const LANES = 4;
const nextMonth = (month, n = 1) => new Date(Date.UTC(+month.slice(0, 4), +month.slice(5) - 1 + n, 1)).toISOString().slice(0, 7);
const monthsOf = (data, today) => {
  const known = knownDays(data, today), last = [known.at(-1).slice(0, 7), nextMonth(today.slice(0, 7), AHEAD)].sort()[1], list = [known[0].slice(0, 7)];
  while (list.at(-1) < last) list.push(nextMonth(list.at(-1)));
  return list;
};
// 띠에 쓰는 이름. 칸이 좁으므로 목표의 이름을 뺀다. 마감은 남긴다.
const short = (title) => { const { name, due } = labeled(title); return due ? `마감 ${name}` : name; };
// 달력에 그릴 띠. 여러 날에 걸친 일정 하나(`schedules`의 번호가 같고 되풀이하지 않는 일정)는 이어진 날짜를 한 띠로 묶는다.
const barsOf = ({ events, upcoming, schedules = [] }) => {
  const long = new Set(schedules.filter((one) => !one.cycle).map((one) => one.id)), open = new Map(), bars = [];
  [...events].sort((a, b) => `${a.date} ${a.time || "99"}`.localeCompare(`${b.date} ${b.time || "99"}`)).forEach((e) => {
    const held = long.has(e.id) && open.get(e.id);
    if (held && later(held.to, 1) === e.date) return void (held.to = e.date);
    const bar = { from: e.date, to: e.date, name: short(e.title), kind: e.state === "done" || e.state === "missed" ? "plan past" : "plan" };
    bars.push(bar);
    if (long.has(e.id)) open.set(e.id, bar);
  });
  return [...bars, ...upcoming.map((u) => ({ from: u.date, to: u.date, name: u.name, kind: "due" }))];
};
// 한 주(`from`~`to`)의 띠에 줄을 매긴다. 이어지는 띠를 위에 두고, 나머지는 받은 순서대로 빈 줄에 넣는다. 줄을 넘긴 띠는 그리지 않고 날짜마다 센다(`rest`).
const laned = (bars, from, to) => {
  const own = bars.filter((bar) => bar.from <= to && bar.to >= from).map((bar) => ({ ...bar, a: Math.max(0, apart(from, bar.from)), b: Math.min(apart(from, to), apart(from, bar.to)), cut: [bar.from < from, bar.to > to] }));
  const taken = [], rest = {};
  own.sort((x, y) => (y.to > y.from) - (x.to > x.from)).forEach((bar) => {
    bar.lane = 0;
    while (taken[bar.lane]?.some(([a, b]) => a <= bar.b && b >= bar.a)) bar.lane++;
    (taken[bar.lane] ||= []).push([bar.a, bar.b]);
  });
  const over = own.filter((bar) => bar.lane >= LANES), hidden = own.filter((bar) => bar.lane >= LANES || bar.lane === LANES - 1 && over.some((one) => one.a <= bar.b && one.b >= bar.a));
  hidden.forEach((bar) => { for (let i = bar.a; i <= bar.b; i++) rest[i] = (rest[i] || 0) + 1; });
  return { shown: own.filter((bar) => !hidden.includes(bar)), rest };
};
const monthBox = (month, data, bars, today) => {
  const first = `${month}-01`, last = later(`${nextMonth(month)}-01`, -1), weeks = [];
  for (let from = first; from <= last; from = later(weekOf(from), 7)) {
    const to = [later(weekOf(from), 6), last].sort()[0], lead = dayOf(from), { shown, rest } = laned(bars, from, to);
    const cells = Array.from({ length: apart(from, to) + 1 }, (_, i) => {
      const day = later(from, i), plans = data.events.filter((e) => e.date === day).length, dues = data.upcoming.filter((u) => u.date === day).length, off = data.holidays.includes(day);
      const names = [day === today && "today", (!dayOf(day) || off) && "rest"].filter(Boolean).join(" ");
      const label = [longDay(day), off && "공휴일", plans && `일정 ${plans}건`, dues && `거래 예정 ${dues}건`].filter(Boolean).join(", ");
      return `<button type="button" data-day="${day}" class="${names}" style="grid-column: ${lead + i + 1}" aria-label="${label}"><b>${+day.slice(8)}</b></button>`;
    });
    const lines = shown.map((bar) => `<span class="bar ${bar.kind}${bar.cut[0] ? " from" : ""}${bar.cut[1] ? " on" : ""}" style="grid-area: ${bar.lane + 2} / ${lead + bar.a + 1} / auto / ${lead + bar.b + 2}">${assetText(bar.name)}</span>`);
    weeks.push(`<div class="row">${cells.join("")}${lines.join("")}${Object.entries(rest).map(([i, n]) => `<span class="bar rest" style="grid-area: ${LANES + 1} / ${lead + +i + 1}">+${n}</span>`).join("")}</div>`);
  }
  const back = month === today.slice(0, 7) ? "" : '<button type="button" class="today">오늘 보기</button>';
  return `<section class="month" data-month="${month}"><header><h3>${+month.slice(0, 4)}년 ${+month.slice(5)}월${back}</h3><div class="week">${[..."일월화수목금토"].map((d) => `<i>${d}</i>`).join("")}</div></header>${weeks.join("")}</section>`;
};
// 날짜 상자. 그날의 일정과 거래 예정을 홈과 같은 줄로 쓴다. 일정을 더하고 고치고 체크할 수 있고, 맨 아래 단추는 홈을 그 날짜로 연다. 새 홈 값을 받으면 다시 그리는 함수를 돌려준다.
const daySheet = (day, held, act) => {
  const sheet = Object.assign(document.createElement("div"), { className: "help-card home day-sheet" }), { signal } = life, send = sender(act);
  const shut = () => { sheet.remove(); signal.removeEventListener("abort", shut); };
  const draw = () => {
    const data = held(), plans = data.events.filter((e) => e.date === day).sort((a, b) => (a.time || "99").localeCompare(b.time || "99")), dues = data.upcoming.filter((u) => u.date === day);
    const add = data.schedules ? `<button type="button" class="write" data-add aria-label="일정 더하기">${PLUS}</button>` : "";
    sheet.innerHTML = `<div class="card"><h3>${longDay(day)}<button type="button" class="close" aria-label="닫기">✕</button></h3><div class="head"><mark>일정</mark>${add}</div>`
      + (plans.length ? tasks(data, "events", plans) : '<div class="empty">일정이 없어요</div>') + (dues.length ? `<mark>거래 예정</mark>${rows(dues.map((u) => soon(data, u)))}` : "")
      + `${weeksOf(data, seoulToday()).includes(weekOf(day)) ? `<button type="button" class="asset-trades">홈에서 이날 보기${CHEVRON}</button>` : ""}</div>`;
  };
  sheet.addEventListener("click", (event) => {
    const hit = (selector) => event.target.closest(selector), edit = hit("[data-edit]"), ticked = hit("[data-check]");
    if (event.target === sheet || hit(".close")) return shut();
    if (ticked) return tick(ticked, held(), send, draw);
    if (!edit && !hit("[data-add], .asset-trades")) return;
    feelPress();
    if (hit(".asset-trades")) return reveal({ day });
    scheduleSheet(day, edit && held().schedules.find((one) => one.id === +edit.dataset.edit), act);
  });
  signal.addEventListener("abort", shut);
  draw();
  document.body.append(sheet);
  return { draw: () => sheet.isConnected && draw() };
};
// 월 달력 화면의 본문(`page`)을 그리는 함수를 돌려준다. 처음에는 `month`를 맨 위에 둔다. 뒤로 가기로 돌아왔으면 떠나기 전 위치를 `route.ts`가 되돌린다.
export function monthPage(page, feed, month) {
  let last = null, now = "", sheet = null;
  const bar = document.getElementById("issue-bar"), box = (name) => page.querySelector(`[data-month="${name}"]`);
  // 그 달의 머리가 제목 띠 바로 아래에 붙는 화면 위치.
  const place = (node) => scroller.scrollTop + node.getBoundingClientRect().top - bar.offsetHeight;
  page.addEventListener("click", ({ target }) => {
    const day = target.closest("[data-day]");
    if (day) {
      feelSlide();
      sheet = daySheet(day.dataset.day, () => last, feed.act);
    } else if (target.closest(".today")) {
      feelPress();
      scroller.scrollTo({ top: place(box(seoulToday().slice(0, 7))), behavior: "smooth" });
    }
  });
  return ({ data }) => {
    const first = !last, today = seoulToday(), bars = barsOf(data), html = monthsOf(data, today).map((name) => monthBox(name, data, bars, today)).join("");
    last = data;
    sheet?.draw();
    if (html === now) return;
    now = html;
    // 새 값을 받아 위쪽 달의 높이가 바뀌어도 보던 달을 제자리에 둔다.
    const seen = first ? null : [...page.children].find((node) => node.getBoundingClientRect().bottom > bar.offsetHeight), at = seen?.getBoundingClientRect().top;
    page.innerHTML = html;
    if (seen) return scroller.scrollBy(0, (box(seen.dataset.month)?.getBoundingClientRect().top ?? at) - at);
    if (!returned || !history.state?.y) scroller.scrollTo(0, place(box(month) || box(today.slice(0, 7))));
  };
}

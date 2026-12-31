// @ts-nocheck
import "./life-view.css";
import { assetRow, assetText } from "./asset-view";
import { STEP, WAITING, card, hours, lost, more, moved, rows, seoulToday, slashDay } from "./home-view";
import { MEAL_HEAD, mealPart } from "./meal-view";
import { PEOPLE_HEAD, peoplePart } from "./people-view";
import { DIMS, shape } from "../shared/svg";
import { feelPress } from "../shared/telegram";
// 라이프 조각. 라이프 페이지의 글씨와 그림은 모두 이 파일과 식사와 술 절(`meal-view.ts`), 사람 절(`people-view.ts`)에 있고, 공개 화면(`life.ts`)은 Worker가 홈 값을 건넨 뒤에만 이 파일을 `import()`로 불러온다.
// 몸 상태, 수면, 운동의 값과 평균, 판정은 claude-svr의 home-agent가 정하고, 이 파일은 받은 값을 그린다. 기록이 없는 날의 값은 `null`이다.
const NONE = '<div class="empty">아직 기록이 없어요</div>';
// 그림은 폭 `W`에 그린다. 수면과 운동의 그림은 왼쪽에 세로축 글씨를 쓰고, `L`부터 오른쪽 끝까지 선을 긋는다. 2주 그림의 `i`번째 날은 가로 자리 `X(i)`에 둔다.
const W = 350, L = 30, X = (i) => 42 + i * 22.5;
const canvas = (height) => shape("svg", { viewBox: `0 0 ${W} ${height}` });
const word = (svg, x, y, text, attrs = {}) => svg.append(shape("text", { x, y, "font-size": 11, fill: DIMS, ...attrs }, text));
const level = (svg, y, attrs = {}) => svg.append(shape("line", { x1: L, x2: W, y1: y, y2: y, stroke: "rgba(255, 255, 255, .07)", ...attrs }));

// 잠든 시각부터 깬 시각까지를 밤마다 세로 막대로 긋는다. 오늘 깬 밤은 진하게 칠하고, 기록이 없는 밤은 비운다. 가로축은 깬 날이다.
// 시각은 깬 날 0시부터 센 분이다. 잠든 시각이 깬 시각보다 늦으면 전날 잠든 것이다. 세로축은 모든 막대를 담는 정시 사이이고, 눈금 간격은 그 길이에 맞춘다.
const bedChart = (nights, today) => {
  const minute = (at) => +at.slice(0, 2) * 60 + +at.slice(3), beds = nights.map(({ start, end }) => end && [minute(start) - (start > end ? 1440 : 0), minute(end)]), known = beds.filter(Boolean);
  if (!known.length) return null;
  const from = Math.floor(Math.min(...known.map(([start]) => start)) / 60), to = Math.max(from + 1, Math.ceil(Math.max(...known.map(([, end]) => end)) / 60));
  const T = 8, B = 146, svg = canvas(170), step = [1, 2, 3].find((n) => (to - from) / n <= 4) || 6, Y = (at) => T + (at - from) / (to - from) * (B - T);
  for (let at = Math.ceil(from / step) * step; at <= to; at += step) {
    level(svg, Y(at));
    word(svg, 0, Y(at) + 4, `${(at + 24) % 24}시`);
  }
  beds.forEach((bed, i) => {
    if (bed) svg.append(shape("rect", { x: X(i) - 6, y: Y(bed[0] / 60), width: 12, height: Math.max(2, Y(bed[1] / 60) - Y(bed[0] / 60)), rx: 6, fill: "var(--sleep)", opacity: nights[i].date === today ? 1 : .5 }));
    if ((nights.length - 1 - i) % 3 === 0) word(svg, X(i), 166, slashDay(nights[i].date), { "text-anchor": "middle" });
  });
  return svg;
};
// 운동 종류의 색. 여기에 없는 종류는 회색으로 칠한다.
const KIND_COLOR = { "러닝": "var(--move)", "배드민턴": "#7fd3a8", "근력": "#1c6b47" }, kindColor = (kind) => KIND_COLOR[kind] || "var(--hint)";
// 주마다 종류별 운동 시간을 쌓은 막대와 목표(`goal`, 분) 점선.
const moveChart = ({ kinds, weeks }, goal) => {
  const T = 14, B = 120, svg = canvas(142), high = Math.max(goal, ...weeks.map(moved)), Y = (v) => B - v / high * (B - T);
  level(svg, Y(goal), { stroke: "var(--hint)", "stroke-dasharray": "3 4" });
  word(svg, 0, Y(goal) + 4, goal);
  word(svg, 0, B + 4, 0);
  weeks.forEach((week, i) => {
    const x = 42 + i * 39, back = weeks.length - 1 - i;
    kinds.filter((kind) => week.minutes[kind]).reduce((total, kind) => {
      const next = total + week.minutes[kind], height = Y(total) - Y(next);
      svg.append(shape("rect", { x, y: Y(next), width: 22, height: Math.max(1, height - 2), rx: 3, fill: kindColor(kind) }));
      return next;
    }, 0);
    if (!back || back % 2 === 0) word(svg, x + 11, 138, back ? slashDay(week.date) : "이번 주", { "text-anchor": "middle" });
  });
  return svg;
};
// 운동 기록 한 줄. 이름과 거리 아래에 시작한 날짜와 시각, 평균 심박수를, 운동 시간 아래에 1km를 달린 시간이나 kcal을 쓴다. 모르는 값은 뺀다.
const workout = ({ name, km, date, time, pulse, minutes, pace, kcal }) => assetRow(assetText(name) + (km ? ` ${km}km` : ""), `${slashDay(date)} ${time}${pulse ? ` 평균 심박수 ${pulse}` : ""}`,
  `${minutes}분`, pace ? `1km에 ${Math.floor(pace / 60)}분 ${String(pace % 60).padStart(2, "0")}초` : kcal ? `${kcal.toLocaleString("ko-KR")}kcal` : "");

// 어젯밤 잔 시간과 평소의 차이, 깊은 잠과 렘수면을 쓴 문장. 모르는 값은 뺀다.
const nightWords = ({ minutes, deep, rem }, usual) => {
  const parts = [deep != null && `깊은 잠 ${hours(deep)}`, rem != null && `렘수면 ${hours(rem)}`].filter(Boolean).join(", "), gap = minutes - usual;
  return [usual != null && (gap ? `평소보다 ${hours(Math.abs(gap))} ${gap > 0 ? "더" : "덜"} 잤어요.` : "평소만큼 잤어요."), parts && `${parts}이에요.`].filter(Boolean).join(" ");
};
// 최근 2주에 잠든 시각이 평균에서 벗어난 정도와, 그 앞 4주와의 차이를 쓴 문장.
const steadyWords = ({ steady, before }) => {
  if (steady == null) return "";
  const gap = steady - before;
  return `잠든 시각이 평균 ${hours(steady)}씩 달랐어요.${before == null ? "" : gap ? ` 앞선 4주보다 ${hours(Math.abs(gap))} ${gap > 0 ? "늘었어요." : "줄었어요."}` : " 앞선 4주와 같아요."}`;
};
const note = (text) => (text ? `<p class="life-note">${text}</p>` : "");

// 고른 지표의 28일. 기록이 있는 날에 점을 두고 이어진 날끼리만 선으로 잇는다. 기록이 없는 날은 빈칸이다. 평소 범위(`usual`)는 회색 띠로 칠하고, 가로축에는 아흐레마다 날짜(`dates`)를 쓴다.
// 세로 폭은 평소 범위 폭의 두 배보다 좁히지 않아, 평소와 비슷한 값이 크게 오르내리는 것처럼 보이지 않게 한다.
const metricChart = ({ days, usual }, dates) => {
  const known = days.flatMap((value, i) => (value == null ? [] : [[i, value]])), values = [...known.map(([, value]) => value), ...(usual || [])], low = Math.min(...values), high = Math.max(...values);
  const T = 10, B = 98, end = days.length - 1, svg = canvas(126), at = (i) => 5 + i * (W - 10) / end, span = Math.max(high - low, usual ? 2 * (usual[1] - usual[0]) : 0) || 1, Y = (v) => (T + B) / 2 + ((low + high) / 2 - v) / span * (B - T);
  if (usual) svg.append(shape("rect", { x: 0, y: Y(usual[1]) - 1, width: W, height: Y(usual[0]) - Y(usual[1]) + 2, rx: 3, fill: "rgba(255, 255, 255, .07)" }));
  svg.append(shape("path", { d: known.map(([i, v]) => `${days[i - 1] == null ? "M" : "L"}${at(i)} ${Y(v)}`).join(""), fill: "none", stroke: "currentColor", "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" }));
  known.forEach(([i, v], n) => svg.append(shape("circle", { cx: at(i), cy: Y(v), r: n === known.length - 1 ? 4.5 : 2.5, fill: "currentColor" })));
  dates.forEach((date, i) => { if (i % 9 === 0) word(svg, i && i < end ? at(i) : i ? W : 0, 122, slashDay(date), { "text-anchor": i && i < end ? "middle" : i ? "end" : "start" }); });
  return svg;
};
// 몸 상태의 갈래(`body.parts`)는 탭으로 나누고, 고른 갈래(`part`)의 풀이와 지표 하나의 값과 그림, 지표 목록을 보인다. 목록에서 지표를 누르면 위의 값과 그림이 그 지표로 바뀐다.
// 갈래를 열면 살펴볼 지표, 평소를 벗어난 지표, 4주 전과 달라진 지표, 비슷한 지표의 차례로 앞선 지표 하나를 고른다. 기록이 모자란 지표는 이름만 한 줄로 쓴다.
// 강조색(`care`)은 살펴볼 쪽으로 벗어난 지표의 상태와 그림, 그 지표가 있는 탭의 점에만 쓴다.
// 방향을 쓰는 말은 단위에 맞춘다. 수와 시간, 열량은 많고 적다고, 길이는 길고 짧다고, 나머지는 높고 낮다고 쓴다.
const HIGH = { high: "높음", low: "낮음", up: "높아짐", down: "낮아짐" }, MANY = { high: "많음", low: "적음", up: "늘어남", down: "줄어듦" }, LONG = { ...MANY, high: "김", low: "짧음" };
const WORDS = { "걸음": MANY, "분": MANY, "kcal": MANY, "층": MANY, "회": MANY, "cm": LONG, "m": LONG }, wordOf = ({ unit }, way) => (WORDS[unit] || HIGH)[way];
const isOut = ({ state }) => state === "high" || state === "low", isChanged = ({ change }) => change === "up" || change === "down";
const judged = ({ state, change }) => state !== "few" || change != null, rank = (one) => (one.care ? 0 : isOut(one) ? 1 : isChanged(one) ? 2 : 3);
// 지표의 상태. 평소를 벗어나지 않았으면 4주 전과 달라진 것을 쓴다.
const status = (one) => (isOut(one) ? `평소보다 ${wordOf(one, one.state)}` : isChanged(one) ? `4주 전보다 ${wordOf(one, one.change)}` : "");
// 값과 단위. 한 시간이 넘는 시간은 "6시간 58분"으로 쓴다. 평소 범위의 단위는 뒤에 한 번만 쓴다.
const measured = (value, unit) => (unit === "분" && value >= 60 ? hours(value) : `${value.toLocaleString("ko-KR")}${assetText(unit)}`);
const ranged = ([low, high], unit) => `${low === high ? "" : `${unit === "분" && high >= 60 ? measured(low, unit) : low.toLocaleString("ko-KR")}~`}${measured(high, unit)}`;
const valueOf = ({ value, unit }) => (value == null ? "기록 부족" : measured(value, unit));
const metric = (one, dates) => {
  const { name, unit, usual, state, care } = one;
  return `<div class="metric${care ? " care" : ""}"><mark>${assetText(name)}</mark><div class="life-sum"><b>${valueOf(one)}</b><span>${status(one) || (state === "same" ? "평소와 비슷함" : "")}</span></div>`
    + `${note(usual && `평소 ${ranged(usual, unit)} (회색 띠)`)}<div class="life-figure">${metricChart(one, dates).outerHTML}</div></div>`;
};
const bodyParts = ({ parts, dates }, seen) => {
  const { id, text, items } = parts.find((one) => one.id === seen.part) || parts[0], known = items.filter(judged), few = items.filter((one) => !judged(one));
  const picked = known.find((one) => one.id === seen.metric) || [...known].sort((a, b) => rank(a) - rank(b))[0];
  return `<div class="tabs">${parts.map((one) => `<button type="button" data-part="${one.id}"${one.id === id ? ' class="on"' : ""} aria-pressed="${one.id === id}">${assetText(one.name)}${one.items.some(({ care }) => care) ? "<i></i>" : ""}</button>`).join("")}</div>`
    + `${text ? `<p class="life-text">${assetText(text)}</p>` : ""}${picked ? metric(picked, dates) : ""}`
    + `${known.length > 1 ? `<div class="measures">${known.map((one) => `<button type="button" data-metric="${one.id}"${one === picked ? ' class="on"' : ""} aria-pressed="${one === picked}"><span>${assetText(one.name)}</span><small${one.care ? ' class="care"' : ""}>${status(one)}</small><b>${valueOf(one)}</b></button>`).join("")}</div>` : ""}`
    + `${few.length ? note(`기록이 모자란 지표: ${few.map((one) => assetText(one.name)).join(", ")}`) : ""}`;
};

// 라이프 페이지(`page`)를 그리는 함수를 돌려준다. `life.ts`가 홈 값(`data`)과 홈 값을 받지 못한 이유(`failed`)로 이 함수를 부른다. `feed.act(body)`는 식사와 사람의 기록, 물음의 답을 서버에 보낸다. 홈 값에 `life.people`이 없으면 사람 절을 두지 않는다.
export function lifePage(page, feed) {
  // 보이는 운동 기록 수(`count`)는 기기에 남기지 않는다.
  const FEW = 5;
  // 몸 상태에서 고른 갈래와 지표(`seen`)도 기기에 남기지 않아 화면을 열 때마다 첫 갈래를 보인다.
  let list = [], count = FEW, body = null, seen = {};
  const meals = mealPart(page, feed.act), people = peoplePart(page, feed.act);
  const parted = () => { page.querySelector(".life-parts").innerHTML = bodyParts(body, seen); };
  const records = () => { page.querySelector(".records").innerHTML = rows(list.slice(0, count).map(workout)) + more(list, "records", count); };
  page.addEventListener("click", (event) => {
    const pressed = event.target.closest(".life-parts button");
    if (pressed) {
      if (pressed.classList.contains("on")) return;
      feelPress();
      seen = pressed.dataset.part ? { part: pressed.dataset.part } : { ...seen, metric: pressed.dataset.metric };
      return parted();
    }
    if (!event.target.closest(".records [data-more]")) return;
    feelPress();
    count += STEP;
    records();
  });
  return ({ data, failed }) => {
    const { heard, goal, sleep, move } = data.life, tail = `${MEAL_HEAD}<div class="meals"></div>${data.life.people ? `${PEOPLE_HEAD}<div class="people"></div>` : ""}`, today = seoulToday(), y = scrollY;
    const notices = failed ? `<div class="notices">${lost(failed, data.time)}</div>` : "";
    list = move.list;
    body = data.life.body;
    if (!heard) page.innerHTML = `${notices}<p class="status">${WAITING}</p>${tail}`;
    else {
      const night = sleep.nights.find((n) => n.date === today && n.minutes != null), week = move.weeks.at(-1), kinds = move.kinds.filter((kind) => move.weeks.some((one) => one.minutes[kind]));
      page.innerHTML = `${notices}<h2>몸 상태</h2>${body.at ? `<p class="life-text">${assetText(body.text)}</p>${note(`${slashDay(body.at.slice(0, 10))}에 쓴 글이에요.`)}` : ""}${body.doctor ? card("red", "병원에 가 보세요", "", body.doctor) : ""}`
        + `<div class="life-parts"></div>${body.todo.length ? `<mark>해볼 일</mark><ul>${body.todo.map((todo) => `<li>${assetText(todo)}</li>`).join("")}</ul>` : ""}`
        + `<h2>수면</h2><div class="life-sum">${night ? `<b>${hours(night.minutes)}</b><span>${night.start} ~ ${night.end}</span>` : '<b class="none">기록 없음</b>'}</div>${night ? note(nightWords(night, sleep.usual)) : ""}`
        + `<mark>2주 동안 잠든 시각과 깬 시각</mark><div class="life-figure beds"></div>${note(steadyWords(sleep))}`
        + `<h2>운동</h2><div class="life-sum"><b>${moved(week)}분</b><span>이번 주 목표 ${goal.move}분</span></div>${note(`근력 운동은 ${week.strength}번 했어요. 목표는 ${goal.strength}번이에요.`)}`
        + `<mark>주마다 한 운동</mark><div class="life-figure moves"></div>`
        + (list.length ? `<p class="life-legend">${kinds.map((kind) => `<span><i style="background: ${kindColor(kind)}"></i>${assetText(kind)}</span>`).join("")}</p><mark>기록</mark><div class="records"></div>` : "") + tail;
      Object.entries({ beds: bedChart(sleep.nights, today), moves: list.length ? moveChart(move, goal.move) : null }).forEach(([name, svg]) => {
        const node = page.querySelector(`.${name}`);
        if (svg) node.append(svg); else node.innerHTML = NONE;
      });
      parted();
      if (list.length) records();
    }
    meals(data.life.meals);
    if (data.life.people) people(data.life.people);
    if (!page.classList.contains("off") && scrollY !== y) scrollTo(0, y);
  };
}

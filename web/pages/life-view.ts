// @ts-nocheck
import "./life-view.css";
import { assetRow, assetText } from "./asset-view";
import { STEP, WAITING, card, hours, more, moved, rows, slashDay } from "./home-view";
import { MEAL_HEAD, mealPart } from "./meal-view";
import { PEOPLE_HEAD, peoplePart } from "./people-view";
import { buttonSlider } from "../shared/motion";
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

// 잠의 단계. 얕은 쪽부터 깊은 쪽까지의 차례이고, `short`는 단계 그림의 왼쪽에 쓴다. 색(`--awake` 등)은 깊을수록 어둡다.
const STAGES = [{ id: "awake", name: "자다 깬 시간", short: "각성" }, { id: "rem", name: "렘수면", short: "렘" }, { id: "core", name: "코어 수면", short: "코어" }, { id: "deep", name: "깊은 잠", short: "깊은" }];
const clock = (at) => +at.slice(0, 2) * 60 + +at.slice(3);
// 2주 그림은 밤마다 한 칸이고, 가로축은 깬 날이다. 고른 밤(`pick`)은 진하게 칠한다.
const nightAxis = (svg, nights) => nights.forEach(({ date }, i) => { if ((nights.length - 1 - i) % 3 === 0) word(svg, X(i), 166, slashDay(date), { "text-anchor": "middle" }); });
const shade = ({ date }, pick) => (date === pick ? 1 : .5);
// 잠든 시각부터 깬 시각까지를 밤마다 세로 막대로 긋는다. 기록이 없는 밤은 비운다.
// 시각은 깬 날 0시부터 센 분이다. 잠든 시각이 깬 시각보다 늦으면 전날 잠든 것이다. 세로축은 모든 막대를 담는 정시 사이이고, 눈금 간격은 그 길이에 맞춘다.
const bedChart = (nights, pick) => {
  const beds = nights.map(({ start, end }) => end && [clock(start) - (start > end ? 1440 : 0), clock(end)]), known = beds.filter(Boolean);
  const from = Math.floor(Math.min(...known.map(([start]) => start)) / 60), to = Math.max(from + 1, Math.ceil(Math.max(...known.map(([, end]) => end)) / 60));
  const T = 8, B = 146, svg = canvas(170), step = [1, 2, 3].find((n) => (to - from) / n <= 4) || 6, Y = (at) => T + (at - from) / (to - from) * (B - T);
  for (let at = Math.ceil(from / step) * step; at <= to; at += step) {
    level(svg, Y(at));
    word(svg, 0, Y(at) + 4, `${(at + 24) % 24}시`);
  }
  beds.forEach((bed, i) => bed && svg.append(shape("rect", { x: X(i) - 6, y: Y(bed[0] / 60), width: 12, height: Math.max(2, Y(bed[1] / 60) - Y(bed[0] / 60)), rx: 6, fill: "var(--sleep)", opacity: shade(nights[i], pick) })));
  nightAxis(svg, nights);
  return svg;
};
// 밤마다 깊은 잠, 코어 수면, 렘수면을 아래부터 쌓은 막대와 목표(`goal`, 분) 점선. 단계를 모르는 밤은 잔 시간을 한 색으로 칠한다.
const sleepChart = (nights, pick, goal) => {
  const T = 12, B = 146, svg = canvas(170), high = Math.max(goal, ...nights.map(({ minutes }) => minutes)), Y = (v) => B - v / high * (B - T);
  level(svg, Y(goal), { x1: L + 4, stroke: "var(--hint)", "stroke-dasharray": "3 4" });
  word(svg, 0, Y(goal) + 4, `${goal / 60}시간`);
  word(svg, 0, B + 4, 0);
  nights.forEach((night, i) => {
    const parts = [...STAGES].reverse().filter(({ id }) => id !== "awake" && night[id]).map(({ id }) => [night[id], `var(--${id})`]);
    (parts.length ? parts : night.minutes ? [[night.minutes, "var(--sleep)"]] : []).reduce((total, [value, fill]) => {
      svg.append(shape("rect", { x: X(i) - 6, y: Y(total + value), width: 12, height: Math.max(1, Y(total) - Y(total + value) - 2), rx: 2, fill, opacity: shade(night, pick) }));
      return total + value;
    }, 0);
  });
  nightAxis(svg, nights);
  return svg;
};
// 하룻밤에 단계가 바뀐 그림. 단계마다 한 줄을 쓰고, 이어진 구간은 가는 세로선으로 잇는다. 가로축에는 정시를 쓴다.
const stageChart = ({ start, end, stages }) => {
  const from = clock(start) - (start > end ? 1440 : 0), span = clock(end) - from, svg = canvas(150), at = (minute) => L + 8 + minute / span * (W - L - 8), row = (id) => 2 + STAGES.findIndex((one) => one.id === id) * 32;
  STAGES.forEach(({ id, short }) => {
    level(svg, row(id) + 26);
    word(svg, 0, row(id) + 15, short);
  });
  stages.forEach(([first, , id], i) => {
    const before = stages[i - 1], [high, low] = before ? [row(before[2]), row(id)].sort((a, b) => a - b) : [];
    if (before && first - before[1] < 1 && high !== low) svg.append(shape("line", { x1: at(first), x2: at(first), y1: high + 20, y2: low + 2, stroke: "var(--hint)", opacity: .45 }));
  });
  stages.forEach(([first, last, id]) => svg.append(shape("rect", { x: at(first), y: row(id) + 2, width: Math.max(1.5, at(last) - at(first)), height: 18, rx: 2.5, fill: `var(--${id})` })));
  const step = [1, 2, 3].find((n) => span / 60 / n <= 5) || 6;
  for (let hour = Math.ceil(from / 60 / step) * step; hour * 60 <= from + span; hour += step) word(svg, Math.min(W - 12, Math.max(L + 18, at(hour * 60 - from))), 147, `${(hour + 24) % 24}시`, { "text-anchor": "middle" });
  return svg;
};
// 하룻밤의 단계마다 시간과 비율, 평소 시간의 범위(`usual`). 단계가 바뀐 구간(`stages`)을 받은 밤은 그 그림을, 받지 못한 밤은 비율 막대를 위에 둔다.
const stagePart = (night, usual) => {
  const known = STAGES.filter(({ id }) => night[id] != null), total = known.reduce((sum, { id }) => sum + night[id], 0);
  if (!total) return "";
  return `<div class="life-figure stage">${night.stages.length ? stageChart(night).outerHTML : `<div class="stage-bar">${known.map(({ id }) => `<i style="flex-grow: ${night[id]}; background: var(--${id})"></i>`).join("")}</div>`}</div><div class="stages">`
    + known.map(({ id, name }) => `<div><i style="background: var(--${id})"></i><span>${name}${usual[id] ? `<small>평소 ${ranged(usual[id], "분")}</small>` : ""}</span><em>${Math.round(night[id] / total * 100)}%</em><b>${hours(night[id])}</b></div>`).join("") + "</div>";
};
// 수면 절. 단추 줄 아래에 하룻밤의 단계, 2주 동안 잔 시간, 2주 동안 잠든 시각과 깬 시각을 한 장씩 둔다. 2주 그림에서 누른 밤(`picks.night`)을 세 장이 함께 보인다.
// 누른 밤이 없으면 기록이 있는 마지막 밤을 보인다. 어젯밤의 기록이 없을 수 있으므로 날짜를 늘 함께 쓴다.
const sleepParts = (seat, { nights, parts }, goal, start, picks) => {
  const known = nights.filter(({ minutes }) => minutes), top = seat.appendChild(document.createElement("i"));
  if (!known.length) return void (seat.innerHTML = NONE);
  const mean = Math.round(known.reduce((sum, { minutes }) => sum + minutes, 0) / known.length), cards = [0, 1, 2].map(() => Object.assign(document.createElement("div"), { className: "life-part" }));
  const sum = (value, ...notes) => `<div class="life-sum"><b>${value}</b>${notes.map((note) => `<span>${note}</span>`).join("")}</div>`;
  const paint = () => {
    const night = known.find(({ date }) => date === picks.night) || known.at(-1), day = slashDay(night.date), figure = (name, svg) => `<div class="life-figure ${name}">${svg.outerHTML}</div>`;
    cards[0].innerHTML = sum(hours(night.minutes), `${day} ${night.start} ~ ${night.end}`) + stagePart(night, parts);
    cards[1].innerHTML = sum(hours(night.minutes), day, `2주 평균 ${hours(mean)}`) + figure("asleep", sleepChart(nights, night.date, goal)) + `<p class="life-legend">${STAGES.slice(1).map(({ id, name }) => `<span><i style="background: var(--${id})"></i>${name}</span>`).join("")}</p>`;
    cards[2].innerHTML = sum(`${night.start} ~ ${night.end}`, day) + figure("beds", bedChart(nights, night.date));
  };
  seat.addEventListener("click", ({ target, clientX }) => {
    const svg = target.closest(".asleep svg, .beds svg");
    if (!svg) return;
    const { left, width } = svg.getBoundingClientRect(), night = nights[Math.round(((clientX - left) / width * W - X(0)) / (X(1) - X(0)))];
    if (!night?.minutes) return;
    feelPress();
    picks.night = night.date;
    paint();
  });
  paint();
  buttonSlider(cards.map((card) => [card]), ["수면 단계", "잔 시간", "잠든 시각"], top, { name: "life-sleep", start });
  top.remove();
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
// 몸 상태의 갈래(`body.parts`)마다 한 장이고, 장에는 지표 하나의 값과 그림, 지표 목록을 둔다. 목록에서 지표를 누르면 위의 값과 그림이 그 지표로 바뀐다.
// 처음에는 살펴볼 지표, 평소를 벗어난 지표, 4주 전과 달라진 지표, 비슷한 지표의 차례로 앞선 지표 하나를 고른다. 기록이 모자란 지표와, 판정한 지표가 없는 갈래는 두지 않는다.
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
// 큰 값 옆의 글. 평소 범위와, 그 범위를 벗어난 방향이나 4주 전과 달라진 방향을 쓴다.
const beside = (one) => {
  const usual = one.usual && `평소 ${ranged(one.usual, one.unit)}`;
  return isOut(one) ? `${usual}보다 ${wordOf(one, one.state)}` : [usual, status(one)].filter(Boolean).join(", ");
};
const partCard = (known, dates, metric) => {
  const picked = known.find((one) => one.id === metric) || [...known].sort((a, b) => rank(a) - rank(b))[0];
  return `<div class="metric${picked.care ? " care" : ""}"><mark>${assetText(picked.name)}</mark><div class="life-sum"><b>${valueOf(picked)}</b><span>${beside(picked)}</span></div><div class="life-figure">${metricChart(picked, dates).outerHTML}</div></div>`
    + (known.length > 1 ? `<div class="measures">${known.map((one) => `<button type="button" data-metric="${one.id}"${one === picked ? ' class="on"' : ""} aria-pressed="${one === picked}"><span>${assetText(one.name)}</span><small${one.care ? ' class="care"' : ""}>${status(one)}</small><b>${valueOf(one)}</b></button>`).join("")}</div>` : "");
};
// 갈래 단추 줄과 갈래마다의 장을 `seat` 안에 둔다(`motion.ts` `buttonSlider`). `start` 갈래부터 보이고, `picks`에 갈래마다 고른 지표를 적는다.
const bodyParts = (seat, { parts, dates }, start, picks) => {
  const shown = parts.map((part) => ({ ...part, known: part.items.filter(judged) })).filter(({ known }) => known.length), top = seat.appendChild(document.createElement("i"));
  if (!shown.length) return void (seat.innerHTML = NONE);
  const cards = shown.map(({ id, known }) => {
    const box = Object.assign(document.createElement("div"), { className: "life-part" }), paint = () => { box.innerHTML = partCard(known, dates, picks[id]); };
    box.addEventListener("click", ({ target }) => {
      const pressed = target.closest("[data-metric]:not(.on)");
      if (!pressed) return;
      feelPress();
      picks[id] = pressed.dataset.metric;
      paint();
    });
    paint();
    return [box];
  });
  const box = buttonSlider(cards, shown.map(({ name }) => name), top, { name: "life-body", start: Math.max(0, shown.findIndex(({ id }) => id === start)) });
  top.remove();
  box.querySelectorAll(".tabs button").forEach((button, i) => {
    button.dataset.part = shown[i].id;
    if (shown[i].known.some(({ care }) => care)) button.append(document.createElement("i"));
  });
};

// 라이프 페이지(`page`)를 그리는 함수를 돌려준다. `life.ts`가 홈 값(`data`)으로 이 함수를 부른다. `feed.act(body)`는 식사와 사람의 기록, 물음의 답을 서버에 보낸다. 홈 값에 `life.people`이 없으면 사람 절을 두지 않는다.
export function lifePage(page, feed) {
  // 보이는 운동 기록 수(`count`)는 기기에 남기지 않는다.
  const FEW = 5;
  // 몸 상태의 갈래마다 고른 지표와 수면 절에서 고른 밤(`picks`)도 기기에 남기지 않는다.
  const picks = {};
  let list = [], count = FEW;
  const meals = mealPart(page, feed.act), people = peoplePart(page, feed.act);
  const records = () => { page.querySelector(".records").innerHTML = rows(list.slice(0, count).map(workout)) + more(list, "records", count); };
  page.addEventListener("click", (event) => {
    if (!event.target.closest(".records [data-more]")) return;
    feelPress();
    count += STEP;
    records();
  });
  return ({ data }) => {
    const { heard, goal, sleep, move, body } = data.life, tail = `${MEAL_HEAD}<div class="meals"></div>${data.life.people ? `${PEOPLE_HEAD}<div class="people"></div>` : ""}`, y = scrollY, part = page.querySelector(".life-body > .tabs .on")?.dataset.part, face = Math.max(0, [...page.querySelectorAll(".life-sleep > .tabs button")].findIndex((button) => button.classList.contains("on")));
    list = move.list;
    if (!heard) page.innerHTML = `<p class="status">${WAITING}</p>${tail}`;
    else {
      const week = move.weeks.at(-1), kinds = move.kinds.filter((kind) => move.weeks.some((one) => one.minutes[kind]));
      page.innerHTML = (body.lead ? `<div class="brief"><h3>라이프 요약<time>${slashDay(body.at.slice(0, 10))} ${body.at.slice(11, 16)}</time></h3><p>${assetText(body.lead)}</p><p class="more">${assetText(body.text)}</p>`
        + `${body.todo.length ? `<h4>제안</h4><ul>${body.todo.map((todo) => `<li>${assetText(todo)}</li>`).join("")}</ul>` : ""}</div>` : "")
        + `${body.doctor ? card("red", "병원에 가 보세요", "", body.doctor) : ""}<h2>몸 상태</h2><div class="life-parts"></div>`
        + `<h2>수면</h2><div class="life-nights"></div>`
        + `<h2>운동</h2><div class="life-sum"><b>${moved(week)}분</b><span>이번 주 목표 ${goal.move}분</span><span>근력 ${week.strength}번 / ${goal.strength}번</span></div>`
        + `<mark>주마다 한 운동</mark><div class="life-figure moves"></div>`
        + (list.length ? `<p class="life-legend">${kinds.map((kind) => `<span><i style="background: ${kindColor(kind)}"></i>${assetText(kind)}</span>`).join("")}</p><mark>기록</mark><div class="records"></div>` : "") + tail;
      const moves = page.querySelector(".moves");
      if (list.length) moves.append(moveChart(move, goal.move)); else moves.innerHTML = NONE;
      bodyParts(page.querySelector(".life-parts"), body, part, picks);
      sleepParts(page.querySelector(".life-nights"), sleep, goal.sleep, face, picks);
      if (list.length) records();
    }
    meals(data.life.meals);
    if (data.life.people) people(data.life.people);
    if (!page.classList.contains("off") && scrollY !== y) scrollTo(0, y);
  };
}

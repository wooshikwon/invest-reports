// @ts-nocheck
import "./life-view.css";
import { assetRow, assetText } from "./asset-view";
import { STEP, WAITING, hours, lost, more, moved, rows, seoulToday, slashDay } from "./home-view";
import { DIMS, shape } from "../shared/svg";
import { feelPress } from "../shared/telegram";
// 라이프 조각. 라이프 페이지의 글씨와 그림은 모두 이 파일에 있고, 공개 화면(`life.ts`)은 Worker가 홈 값을 건넨 뒤에만 이 파일을 `import()`로 불러온다.
// 수면, 운동, 심박수의 값과 평균은 claude-svr의 home-agent가 정하고, 이 파일은 받은 값을 그린다. 기록이 없는 날의 값은 `null`이다.
const NONE = '<div class="empty">아직 기록이 없어요</div>';
// 그림은 폭 `W`에 그린다. 왼쪽에 세로축 글씨를 쓰고, `L`부터 오른쪽 끝까지 선을 긋는다. 2주 그림의 `i`번째 날은 가로 자리 `X(i)`에 둔다.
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
// 쉴 때 심박수를 기록끼리 선으로 잇고, 기록이 있는 날에만 점을 둔다. 마지막 기록에는 값을 쓴다. 평소 범위(`usual`)는 회색 띠로 칠하고 양 끝 값을 왼쪽에 쓴다.
const pulseChart = ({ days, usual }) => {
  const known = days.flatMap(({ value }, i) => (value == null ? [] : [[X(i), value]]));
  if (!known.length) return null;
  const values = [...known.map(([, value]) => value), ...(usual || [])], low = Math.min(...values), high = Math.max(...values), svg = canvas(86);
  const T = 24, B = 78, Y = (v) => (T + B) / 2 + ((low + high) / 2 - v) * Math.min(6, (B - T) / Math.max(1, high - low));
  if (usual) {
    const [bottom, top] = usual.map(Y), gap = Math.max(0, 13 - (bottom - top)) / 2;
    svg.append(shape("rect", { x: L, y: top - 1, width: W - L, height: bottom - top + 2, fill: "rgba(255, 255, 255, .06)" }));
    word(svg, 0, usual[0] === usual[1] ? top + 4 : top + 4 - gap, usual[1]);
    if (usual[0] !== usual[1]) word(svg, 0, bottom + 4 + gap, usual[0]);
  }
  svg.append(shape("path", { d: known.map(([x, v], i) => `${i ? "L" : "M"}${x} ${Y(v)}`).join(""), fill: "none", stroke: "var(--sleep)", "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" }));
  known.forEach(([x, v], i) => svg.append(shape("circle", { cx: x, cy: Y(v), r: i === known.length - 1 ? 4.5 : 3, fill: "var(--sleep)", stroke: "var(--bg)", "stroke-width": i === known.length - 1 ? 2 : 1 })));
  const [x, last] = known.at(-1);
  word(svg, x, Y(last) - 10, last, { "text-anchor": "middle", "font-weight": 700, style: "fill: var(--text)" });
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
// 평소 범위보다 높은 기록이 `RUN`번 이상 이어지면 그 수를 쓴다.
const RUN = 3;
const pulseWords = ({ usual, high }) => (usual ? `회색 띠는 평소 범위예요.${high >= RUN ? ` ${high}번 이어서 평소보다 높아요.` : ""}` : "");
const note = (text) => (text ? `<p class="life-note">${text}</p>` : "");

// 라이프 페이지(`page`)를 그리는 함수를 돌려준다. `life.ts`가 홈 값(`data`)과 홈 값을 받지 못한 이유(`failed`)로 이 함수를 부른다.
export function lifePage(page) {
  // 보이는 운동 기록 수(`count`)는 기기에 남기지 않는다.
  const FEW = 5;
  let list = [], count = FEW;
  const records = () => { page.querySelector(".records").innerHTML = rows(list.slice(0, count).map(workout)) + more(list, "records", count); };
  page.addEventListener("click", (event) => {
    if (!event.target.closest("[data-more]")) return;
    feelPress();
    count += STEP;
    records();
  });
  return ({ data, failed }) => {
    const { heard, goal, sleep, pulse, move } = data.life, today = seoulToday(), y = scrollY;
    const notices = failed ? `<div class="notices">${lost(failed, data.time)}</div>` : "";
    list = move.list;
    if (!heard) page.innerHTML = `${notices}<p class="status">${WAITING}</p>`;
    else {
      const night = sleep.nights.find((n) => n.date === today && n.minutes != null), week = move.weeks.at(-1), kinds = move.kinds.filter((kind) => move.weeks.some((one) => one.minutes[kind]));
      page.innerHTML = `${notices}<h2>수면</h2><div class="life-sum">${night ? `<b>${hours(night.minutes)}</b><span>${night.start} ~ ${night.end}</span>` : '<b class="none">기록 없음</b>'}</div>${night ? note(nightWords(night, sleep.usual)) : ""}`
        + `<mark>2주 동안 잠든 시각과 깬 시각</mark><div class="life-figure beds"></div>${note(steadyWords(sleep))}`
        + `<mark>쉴 때 심박수</mark><div class="life-figure pulses"></div>${note(pulseWords(pulse))}`
        + `<h2>운동</h2><div class="life-sum"><b>${moved(week)}분</b><span>이번 주 목표 ${goal.move}분</span></div>${note(`근력 운동은 ${week.strength}번 했어요. 목표는 ${goal.strength}번이에요.`)}`
        + `<mark>주마다 한 운동</mark><div class="life-figure moves"></div>`
        + (list.length ? `<p class="life-legend">${kinds.map((kind) => `<span><i style="background: ${kindColor(kind)}"></i>${assetText(kind)}</span>`).join("")}</p><mark>기록</mark><div class="records"></div>` : "");
      Object.entries({ beds: bedChart(sleep.nights, today), pulses: pulseChart(pulse), moves: list.length ? moveChart(move, goal.move) : null }).forEach(([name, svg]) => {
        const node = page.querySelector(`.${name}`);
        if (svg) node.append(svg); else node.innerHTML = NONE;
      });
      if (list.length) records();
    }
    if (!page.classList.contains("off") && scrollY !== y) scrollTo(0, y);
  };
}

// @ts-nocheck
import "./goal-figures.css";
import { assetText } from "./asset-view";
import { weekday } from "../shared/format";
import { DIMS, shape } from "../shared/svg";
// 목표의 값을 쓰는 글씨와 그림. 홈의 목표 절(`home-view.ts`)과 목표 조각(`goals-view.ts`)이 함께 쓴다.
// 지표의 합계와 계획, 처음과의 차이는 claude-svr의 home-agent가 정하고, 이 파일은 받은 값을 그린다. 지표의 `kind`는 꾸준히(`steady`), 끝내기(`finish`), 기록(`record`), 쌓기(`pile`)다.
const HOUR = 3600, SECOND = "초";
const number = (v) => v.toLocaleString("ko-KR", { maximumFractionDigits: 2 });
// 값과 단위. 단위가 초인 값은 "1시간 52분"으로 쓴다.
const clock = (v) => [v >= HOUR && `${Math.floor(v / HOUR)}시간`, v % HOUR >= 60 && `${Math.floor(v % HOUR / 60)}분`, (v % 60 > 0 || !v) && `${number(v % 60)}초`].filter(Boolean).join(" ");
export const isTime = (unit) => unit === SECOND;
export const amount = (v, unit) => (isTime(unit) ? clock(v) : `${number(v)}${unit}`);
export const dayText = (day) => `${+day.slice(5, 7)}/${+day.slice(8)} (${weekday(day)})`;
export const shortDay = (day) => `${+day.slice(5, 7)}/${+day.slice(8)}`;
export const dday = (left) => (left == null ? "" : left ? `D${left > 0 ? "-" : "+"}${Math.abs(left)}` : "D-Day");
// 계획에서 셈한 값. 100부터는 소수를 쓰지 않는다.
export const planned = (v) => (v >= 100 ? Math.round(v) : Math.round(v * 10) / 10);
// 오늘까지의 계획과 견준 말.
export const pace = ({ plan, total, unit }) => {
  const gap = plan == null ? null : Math.sign(total - plan) * planned(Math.abs(total - plan));
  return gap == null ? "" : gap ? `계획보다 ${amount(Math.abs(gap), unit)} ${gap > 0 ? "많음" : "적음"}` : "계획대로";
};

// 합계 막대. 계획한 양(`plan`)의 자리에 흰 선을 긋는다. 두 값은 목표값에 견준 비율이다.
export const bar = (share, plan = null) => `<span class="goal-bar"><i style="width: ${Math.min(1, share) * 100}%"></i>${plan == null ? "" : `<u style="left: ${Math.min(1, plan) * 100}%"></u>`}</span>`;
// 수만큼 나눈 칸. 칸이 `most`보다 많으면 막대로 그린다.
export const cells = (total, done, most) => (total > most ? bar(done / total)
  : `<span class="goal-cells">${Array.from({ length: total }, (_, i) => `<i${i < done ? ' class="on"' : ""}></i>`).join("")}</span>`);
const path = (points, width) => shape("path", { d: points.map(([x, y], i) => `${i ? "L" : "M"}${x} ${y}`).join(""), fill: "none", stroke: "var(--goal)", "stroke-width": width, "stroke-linejoin": "round", "stroke-linecap": "round" });
const aim = (width, y, dash) => shape("line", { x1: 0, x2: width, y1: y, y2: y, stroke: "var(--hint)", "stroke-dasharray": dash });
// 날짜마다의 값을 그림의 자리로 바꾼다. 가로는 첫 값과 마지막 값의 날짜 사이, 세로는 값과 목표값을 모두 담는 범위다.
const spots = ({ values, target }, [left, right], [top, bottom]) => {
  const at = values.map(({ date }) => Date.parse(date)), all = [...values.map(({ value }) => value), ...(target == null ? [] : [target])], low = Math.min(...all), high = Math.max(...all);
  const Y = (v) => (high === low ? (top + bottom) / 2 : bottom - (v - low) / (high - low) * (bottom - top)), wide = at.at(-1) - at[0];
  return { Y, points: values.map(({ value }, i) => [wide ? left + (at[i] - at[0]) / wide * (right - left) : left, Y(value)]) };
};
// 기록의 꺾은선과 목표 점선. 첫 값과 목표값을 글씨로 쓰고, 목표값은 점선에서 값이 없는 쪽에 쓴다.
export const lineChart = (one) => {
  const W = 318, { values, target, unit } = one, svg = shape("svg", { viewBox: `0 0 ${W} 142` }), { Y, points } = spots(one, [5, W - 5], [20, 100]), [start] = points, last = points.at(-1);
  const word = (x, y, text, anchor) => svg.append(shape("text", { x, y, "text-anchor": anchor, "font-size": 11, fill: DIMS }, text));
  const clear = (from, to) => Math.min(...points.filter(([x]) => x >= from && x <= to).map(([, y]) => Math.abs(y - Y(target))));
  if (target != null) {
    const right = clear(W - 110, W) >= clear(0, 110);
    svg.append(aim(W, Y(target), "4 4"));
    word(right ? W : 0, Y(target) + (start[1] < Y(target) ? 16 : -7), `목표 ${amount(target, unit)}`, right ? "end" : "start");
  }
  svg.append(path(points, 2.4));
  points.forEach(([cx, cy], i) => svg.append(shape("circle", { cx, cy, r: i === points.length - 1 ? 4.5 : 3, fill: "var(--goal)" })));
  if (points.length > 1 && (target == null || Math.abs(start[1] - Y(target)) >= 30)) word(0, start[1] + (points[1][1] < start[1] ? 18 : -9), amount(values[0].value, unit), "start");
  word(0, 138, shortDay(values[0].date), "start");
  if (last[0] > start[0]) word(W, 138, shortDay(values.at(-1).date), "end");
  return svg.outerHTML;
};
const lineMini = (one) => {
  const svg = shape("svg", { viewBox: "0 0 100 26" }), { Y, points } = spots(one, [2, 98], [3, 23]);
  if (one.target != null) svg.append(aim(100, Y(one.target), "3 3"));
  svg.append(points.length > 1 ? path(points, 2) : shape("circle", { cx: points[0][0] + 1, cy: points[0][1], r: 3, fill: "var(--goal)" }));
  return svg.outerHTML;
};

// 홈의 목표 한 줄에 쓰는 이름 아래의 글씨, 작은 그림, 숫자. 쌓은 양의 숫자가 길거나 시간이면 비율로 쓴다.
const MINI = 12, LONG = 7;
const SHORT = {
  steady: ({ times, weeks }) => ["이번 주", cells(times, weeks.at(-1).count, MINI), `${weeks.at(-1).count}/${times}`],
  finish: ({ total, done }, { left }) => [dday(left), cells(total, done, MINI), total ? `${done}/${total}` : ""],
  record: (one, { left }) => {
    const { values, target, unit } = one, value = values.at(-1)?.value;
    return [target == null ? dday(left) : `목표 ${amount(target, unit)}`, value == null ? "" : lineMini(one), value == null ? "" : isTime(unit) && value >= HOUR ? `${Math.floor(value / HOUR)}:${`${Math.floor(value % HOUR / 60)}`.padStart(2, "0")}` : amount(value, unit)];
  },
  pile: (one, { left }) => {
    const { total, target, plan, unit } = one, text = `${number(total)}/${number(target)}`;
    return [pace(one) || dday(left), bar(total / target, plan == null ? null : plan / target), isTime(unit) || text.length > LONG ? `${Math.floor(total / target * 100)}%` : text];
  },
};
// 홈의 목표 절. 진행 중인 목표를 앞에서 세 개까지 한 줄씩 쓴다. 진행 중인 목표가 없으면 절을 두지 않는다. 줄을 누르면 목표 페이지에서 그 목표의 쪽을 연다.
const ROWS = 3;
export const goalRows = (goals = []) => {
  const open = goals.filter(({ state }) => state === "open").slice(0, ROWS);
  return open.length ? `<h2>목표</h2><div class="home-goals">${open.map((goal) => {
    const [one] = goal.measures, [sub, figure, value] = SHORT[one.kind](one, goal);
    return `<button type="button" data-goal="${goal.id}"><strong>${assetText(goal.name)}</strong>${sub && `<small>${assetText(sub)}</small>`}<span class="figure">${figure}</span><b>${assetText(value)}</b></button>`;
  }).join("")}</div>` : "";
};

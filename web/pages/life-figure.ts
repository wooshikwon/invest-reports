// @ts-nocheck
import { slashDay } from "./home-view";
import { DIMS, shape } from "../shared/svg";
// 라이프 페이지의 수면 절과 몸 상태 절(`life-view.ts`), 운동 절과 운동 상세 화면(`move-view.ts`)이 함께 쓰는 그림의 바탕과 글씨.
export const NONE = '<div class="empty">아직 기록이 없어요</div>';
// 그림은 폭 `W`에 그린다. 왼쪽에 세로축 글씨를 쓰고, `L`부터 오른쪽 끝까지 선을 긋는다. 2주 그림은 하루가 한 칸이고, `i`번째 날은 가로 자리 `X(i)`에 둔다.
export const W = 350, L = 30, X = (i) => 42 + i * 22.5;
export const canvas = (height) => shape("svg", { viewBox: `0 0 ${W} ${height}` });
export const word = (svg, x, y, text, attrs = {}) => svg.append(shape("text", { x, y, "font-size": 11, fill: DIMS, ...attrs }, text));
export const level = (svg, y, attrs = {}) => svg.append(shape("line", { x1: L, x2: W, y1: y, y2: y, stroke: "rgba(255, 255, 255, .07)", ...attrs }));
// 2주 그림의 가로축 날짜와, 고른 날(`pick`)만 진하게 칠하는 막대의 진하기.
export const dayAxis = (svg, days) => days.forEach(({ date }, i) => { if ((days.length - 1 - i) % 3 === 0) word(svg, X(i), 166, slashDay(date), { "text-anchor": "middle" }); });
export const shade = ({ date }, pick) => (date === pick ? 1 : .5);
// 2주 그림(`svg`)에서 누른 자리의 날 번호.
export const dayAt = (svg, clientX) => {
  const { left, width } = svg.getBoundingClientRect();
  return Math.round(((clientX - left) / width * W - X(0)) / (X(1) - X(0)));
};
// 장의 맨 위에 쓰는 큰 값과 그 옆의 글.
export const headline = (value, ...notes) => `<div class="life-sum"><b>${value}</b>${notes.map((note) => `<span>${note}</span>`).join("")}</div>`;
// 단추 줄에서 밝힌 단추의 차례. 아직 그리지 않았으면 0이다.
export const facing = (page, name) => Math.max(0, [...page.querySelectorAll(`.${name} > .tabs button`)].findIndex((button) => button.classList.contains("on")));

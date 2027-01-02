// @ts-nocheck
import { homeScreen } from "../shared/homefeed";
// 월 달력 화면(`?month={YYYY-MM}`)은 홈의 주간 달력 위 달력 단추가 여는 화면이다. 달마다의 달력을 위아래로 이어 놓고, 날짜 칸에 일정과 거래 예정의 이름을 쓴다.
// 화면을 그리는 글씨와 단추는 달력 조각(`month-view.ts`)에 있다.
export function mount(root, { month, signal }) {
  const title = "달력";
  document.title = title;
  document.getElementById("issue-bar").textContent = title;
  const page = Object.assign(document.createElement("div"), { className: "trades-page home month-page" });
  root.replaceChildren(page);
  homeScreen(page, signal, "", (_, feed) => import("./month-view").then((chunk) => chunk.monthPage(page, feed, month)));
}
export function unmount() {}

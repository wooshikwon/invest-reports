// @ts-nocheck
import { homeScreen } from "../shared/homefeed";
// 운동 상세 화면(`?workout={번호}`)은 라이프 페이지의 운동 기록이 여는 화면이다. 운동 하나의 값과 심박수, 구간, 경로를 보인다.
// 화면을 그리는 글씨와 그림은 운동 조각(`move-view.ts`)에 있다.
export function mount(root, { id, signal }) {
  const title = "운동";
  document.title = title;
  document.getElementById("issue-bar").textContent = title;
  const page = Object.assign(document.createElement("div"), { className: "trades-page life workout" });
  root.replaceChildren(page);
  homeScreen(page, signal, `<h2>${title}</h2>`, () => import("./move-view").then((chunk) => chunk.workoutPage(page, id)));
}
export function unmount() {}

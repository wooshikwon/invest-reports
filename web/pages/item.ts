// @ts-nocheck
import { homeScreen } from "../shared/homefeed";
// 모음에 넣은 항목의 화면(`?item={번호}`)은 목표 페이지의 모음 쪽이 여는 화면이다.
// 화면을 그리는 글씨와 그림은 항목 조각(`item-view.ts`)에 있다.
export function mount(root, { id, signal }) {
  const title = "모음";
  document.title = title;
  document.getElementById("issue-bar").textContent = title;
  const page = Object.assign(document.createElement("div"), { className: "trades-page doc-page item-page" });
  root.replaceChildren(page);
  homeScreen(page, signal, "", (_, feed) => import("./item-view").then((chunk) => chunk.itemPage(page, feed, id, signal)));
}
export function unmount() {}

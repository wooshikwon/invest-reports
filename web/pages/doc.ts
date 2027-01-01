// @ts-nocheck
import { homeScreen } from "../shared/homefeed";
// 목표의 문서 화면(`?doc={번호}`)은 목표 페이지의 문서 칸이 여는 화면이다. 같은 목표의 문서끼리는 이 화면 안에서 옮긴다.
// 화면을 그리는 글씨와 그림은 문서 조각(`doc-view.ts`)에 있다.
export function mount(root, { id, signal }) {
  const title = "문서";
  document.title = title;
  document.getElementById("issue-bar").textContent = title;
  const page = Object.assign(document.createElement("div"), { className: "trades-page doc-page" });
  root.replaceChildren(page);
  homeScreen(page, signal, "", (_, feed) => import("./doc-view").then((chunk) => chunk.docPage(page, feed, id, signal)));
}
export function unmount() {}

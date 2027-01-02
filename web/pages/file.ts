// @ts-nocheck
import { homeScreen } from "../shared/homefeed";
// 문서에 붙인 파일의 화면(`?file={번호}`)은 문서의 목록 줄이 여는 화면이다.
// 화면을 그리는 글씨와 그림은 파일 조각(`file-view.ts`)에 있다.
export function mount(root, { id, signal }) {
  const title = "파일";
  document.title = title;
  document.getElementById("issue-bar").textContent = title;
  const page = Object.assign(document.createElement("div"), { className: "trades-page doc-page file-page" });
  root.replaceChildren(page);
  homeScreen(page, signal, "", (_, feed) => import("./file-view").then((chunk) => chunk.filePage(page, feed, id, signal)));
}
export function unmount() {}

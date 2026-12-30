// @ts-nocheck
import { homeScreen } from "../shared/homefeed";
// 자산 상세 내역 화면(`?ledger={YYYY-MM}`)은 홈의 자산 상세 내역 단추와 알림 화면의 은행·카드 알림이 여는 화면이다. 총자산과 그 항목, 은행·카드 알림, 고른 달의 지출 그림과 거래, 정기 지출 항목을 보이고, 달을 앞뒤로 넘긴다.
// 화면을 그리는 글씨와 단추는 홈 조각(`home-view.ts`)의 `ledgerPage`에 있다.
export function mount(root, { month, signal }) {
  const title = "자산 상세 내역";
  document.title = title;
  document.getElementById("issue-bar").textContent = title;
  const page = Object.assign(document.createElement("div"), { className: "trades-page home ledger" });
  root.replaceChildren(page);
  homeScreen(page, signal, `<h2>${title}</h2>`, (chunk, feed) => chunk.ledgerPage(page, feed, month));
}
export function unmount() {}

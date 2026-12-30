// @ts-nocheck
import { beat } from "../shared/live";
import { homeFeed, homeHeld } from "../shared/homefeed";
import { rolled } from "../shared/roll";
import { feelPress } from "../shared/telegram";
// 월별 내역 화면(`?ledger={YYYY-MM}`)은 홈의 월별 상세 내역 단추와 은행·카드 알림 카드가 여는 화면이다. 고른 달의 알림, 지출 그림, 지출 예정, 사용 내역을 보이고, 달을 앞뒤로 넘긴다.
// 홈에서 열면 받아 둔 홈 값으로 바로 그리고, 화면을 열 때와 미니 앱으로 돌아올 때, 화면이 보이는 동안 1분마다 새로 받는다.
// 화면을 그리는 글씨와 단추는 홈 조각(`home-view.ts`)의 `ledgerPage`에 있고, Worker가 홈 값을 건넨 뒤에야 조각을 불러온다.
export function mount(root, { month, signal }) {
  const title = "월별 내역";
  document.title = title;
  document.getElementById("issue-bar").textContent = title;
  const page = Object.assign(document.createElement("div"), { className: "trades-page home ledger" });
  root.replaceChildren(page);
  let failed = "", seen = null, paint = null;
  const status = (text, more = "") => { page.innerHTML = `<h2>${title}</h2><p class="status">${text}</p>${more}`; };
  const draw = (roll = false) => {
    const data = homeHeld();
    if (!data) return status(failed || "내역을 불러오고 있어요.", failed ? '<div class="news-box"><button type="button" class="more" data-retry>다시 시도</button></div>' : "");
    const now = JSON.stringify([{ ...data, time: failed && data.time }, failed]);
    if (now === seen) return;
    seen = now;
    (paint ||= import("./home-view").then((chunk) => signal.aborted || chunk.ledgerPage(page, feed, month))).then((view) => {
      if (signal.aborted || !homeHeld()) return;
      const fill = () => view({ data: homeHeld(), failed });
      if (roll) rolled(fill); else fill();
    });
  };
  const feed = homeFeed(signal, (data) => {
    failed = "";
    if (data) return draw(true);
    status("본인 계정에서만 볼 수 있어요.");
  }, (why) => { failed = why; draw(); });
  page.addEventListener("click", (event) => {
    const retry = event.target.closest("[data-retry]");
    if (!retry) return;
    feelPress();
    retry.disabled = true;
    feed.load().finally(() => { retry.disabled = false; });
  });
  draw();
  feed.load();
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible") feed.load(); }, { signal });
  beat(1, feed.load, () => true, signal)();
}
export function unmount() {}

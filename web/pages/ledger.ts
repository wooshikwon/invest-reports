// @ts-nocheck
import { account, assetSaved } from "../shared/account";
import { beat } from "../shared/live";
import { homeFeed, homeHeld } from "../shared/homefeed";
import { rolled } from "../shared/roll";
import { feelPress } from "../shared/telegram";
// 자산 상세 내역 화면(`?ledger={YYYY-MM}`)은 홈의 자산 상세 내역 단추와 은행·카드 알림 카드가 여는 화면이다. 총자산과 그 항목, 고른 달의 지출 그림, 알림, 거래, 지출 예정을 보이고, 달을 앞뒤로 넘긴다.
// 홈에서 열면 받아 둔 홈 값으로 바로 그리고, 화면을 열 때와 미니 앱으로 돌아올 때, 화면이 보이는 동안 1분마다 홈 값과 계좌 요약을 새로 받는다.
// 화면을 그리는 글씨와 단추는 홈 조각(`home-view.ts`)의 `ledgerPage`에 있고, Worker가 홈 값을 건넨 뒤에야 조각을 불러온다.
export function mount(root, { month, signal }) {
  const title = "자산 상세 내역";
  document.title = title;
  document.getElementById("issue-bar").textContent = title;
  const page = Object.assign(document.createElement("div"), { className: "trades-page home ledger" });
  root.replaceChildren(page);
  // 계좌 요약(`stock`)은 받기 전이면 `undefined`, 받지 못했으면 `null`이다. 한 번 받은 요약은 받지 못한 회차에도 그대로 둔다.
  let stock = assetSaved() ?? undefined, failed = "", seen = null, paint = null;
  const status = (text, more = "") => { page.innerHTML = `<h2>${title}</h2><p class="status">${text}</p>${more}`; };
  const draw = (roll = false) => {
    const data = homeHeld();
    if (!data) return status(failed || "내역을 불러오고 있어요.", failed ? '<div class="news-box"><button type="button" class="more" data-retry>다시 시도</button></div>' : "");
    const now = JSON.stringify([{ ...data, time: failed && data.time }, stock === undefined ? "" : stock, failed]);
    if (now === seen) return;
    seen = now;
    (paint ||= import("./home-view").then((chunk) => signal.aborted || chunk.ledgerPage(page, feed, month))).then((view) => {
      if (signal.aborted || !homeHeld()) return;
      const fill = () => view({ data: homeHeld(), stock, failed });
      if (roll) rolled(fill); else fill();
    });
  };
  const feed = homeFeed(signal, (data) => {
    failed = "";
    if (data) return draw(true);
    status("본인 계정에서만 볼 수 있어요.");
  }, (why) => { failed = why; draw(); });
  const load = () => {
    account().catch(() => null).then((data) => {
      if (signal.aborted) return;
      stock = data ?? stock ?? null;
      if (homeHeld()) draw(true);
    });
    return feed.load();
  };
  page.addEventListener("click", (event) => {
    const retry = event.target.closest("[data-retry]");
    if (!retry) return;
    feelPress();
    retry.disabled = true;
    load().finally(() => { retry.disabled = false; });
  });
  draw();
  load();
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible") load(); }, { signal });
  beat(1, load, () => true, signal)();
}
export function unmount() {}

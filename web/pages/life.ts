// @ts-nocheck
import { HOME_DENIED, assetFlagged, refused } from "../shared/account";
import { homeFeed, homeHeld } from "../shared/homefeed";
import { beat } from "../shared/live";
import { life } from "../shared/route";
import { feelPress } from "../shared/telegram";
// 라이프 페이지를 만들고 본인 계정이면 `show(page, true)`로 리포트 화면에 넣는다(`report.ts` `owned`).
// 라이프 페이지는 홈 값의 `life`를 그리므로, 홈 페이지(`home.ts`)와 같은 때에 넣고 뺀다. 두 페이지가 함께 홈 값을 부르면 요청은 한 번만 나간다(`homefeed.ts`).
export function lives(show) {
  const { signal } = life;
  const page = Object.assign(document.createElement("div"), { className: "page life" });
  let shown = false, arm = () => {};
  const put = (on) => {
    if (on === shown) return;
    shown = on;
    show(page, on);
    arm();
  };
  // 라이프를 그리는 글씨와 그림은 라이프 조각(`life-view.ts`)에 있고, Worker가 홈 값을 건넨 뒤에야 조각을 불러온다. 홈 값을 받기 전과 한 번도 받지 못했을 때는 안내와 다시 시도 단추만 쓴다.
  let failed = "", seen = null, paint = null;
  const draw = () => {
    const last = homeHeld();
    if (!last) {
      page.innerHTML = `<p class="status">${failed || "기록을 불러오고 있어요."}</p>${failed ? '<div class="news-box"><button type="button" class="more" data-retry>다시 시도</button></div>' : ""}`;
      return;
    }
    const now = JSON.stringify([last.life, failed && last.time, failed]);
    if (now === seen) return;
    seen = now;
    (paint ||= import("./life-view").then((chunk) => signal.aborted || chunk.lifePage(page, feed))).then((view) => {
      if (!signal.aborted && homeHeld()) view({ data: homeHeld(), failed });
    });
  };
  const feed = homeFeed(signal, (data) => {
    if (!data) {
      page.replaceChildren();
      return put(false);
    }
    failed = "";
    put(true);
    draw();
  }, (why, error) => {
    failed = why;
    // Worker는 본인을 확인한 뒤에만 403이 아닌 상태를 답하므로, 상태가 있으면 본인 기기다.
    if (/^\d+$/.test(error.message)) put(true);
    draw();
  });
  page.addEventListener("click", (event) => {
    const retry = event.target.closest("[data-retry]");
    if (!retry) return;
    feelPress();
    retry.disabled = true;
    feed.load().finally(() => { retry.disabled = false; });
  });
  draw();
  if (assetFlagged() && !refused(HOME_DENIED)) put(true);
  feed.load();
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible" && shown) feed.load(); }, { signal });
  arm = beat(1, feed.load, () => shown && page.isConnected && !page.classList.contains("off"), signal);
  const watch = new MutationObserver(arm);
  watch.observe(page, { attributes: true, attributeFilter: ["class"] });
  signal.addEventListener("abort", () => watch.disconnect(), { once: true });
  arm();
}

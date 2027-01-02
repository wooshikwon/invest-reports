// @ts-nocheck
import { HOME_DENIED, account, assetFlagged, assetSaved, refused } from "../shared/account";
import { mark, ownButtons } from "../shared/chrome";
import { unreadDot } from "../shared/dock";
import { homeCut, homeFeed, homeHeld } from "../shared/homefeed";
import { READ } from "../shared/keep";
import { locked } from "../shared/device";
import { beat } from "../shared/live";
import { rolled } from "../shared/roll";
import { life } from "../shared/route";
import { doorway } from "./door";
import { feelPress } from "../shared/telegram";
// 홈 페이지를 만들고 본인 계정이면 `show(page, true)`로 리포트 화면에 넣는다(`report.ts` `owned`). 머리 상자의 연결, 알림, 대화 목록 단추와 화면 아래 대화의 입력 칸도 홈과 함께 달고 뗀다.
// 투자 페이지의 표시(`ASSET_FLAG`)가 있는 기기는 리포트 화면을 열자마자 홈을 넣고, 표시가 없는 기기는 invest-home Worker가 본인으로 확인한 뒤에 넣는다. Worker가 403을 답하면 홈을 빼고 받아 둔 값을 지운다.
// 리포트 화면을 열 때와 미니 앱으로 돌아올 때, 홈이 보이는 동안 1분마다 홈 값과, 내 자산과 알림 단추가 쓰는 계좌 요약을 새로 받는다.
export function homes(show) {
  const { signal } = life;
  const page = Object.assign(document.createElement("div"), { className: "page home" });
  if (locked()) {
    doorway(page, signal);
    return show(page, true);
  }
  let shown = false, arm = () => {};
  const put = (on) => {
    if (on === shown) return;
    shown = on;
    show(page, on);
    ownButtons(on);
    mark("link-button", !!homeCut());
    arm();
  };
  // 홈을 그리는 글씨와 그림은 홈 조각(`home-view.ts`)에 있고, Worker가 홈 값을 건넨 뒤에야 조각을 불러온다. 홈 값을 받기 전과 한 번도 받지 못했을 때는 안내와 다시 시도 단추만 쓴다.
  // 그린 뒤에 받지 못하면 그린 값을 그대로 둔다. 다시 받지 못하고 끊기면 연결 단추에 빨간 점을 달고, 이유는 연결된 서버 화면에 쓴다.
  // 계좌 요약(`stock`)은 받기 전이면 `undefined`, 받지 못했으면 `null`이다. 한 번 받은 요약은 받지 못한 회차에도 그대로 둔다.
  let failed = "", seen = null, paint = null, stock = assetSaved() ?? undefined;
  const draw = (roll = false) => {
    const last = homeHeld();
    if (!last) {
      page.innerHTML = `<p class="status">${failed || "홈을 불러오고 있어요."}</p>${failed ? '<div class="news-box"><button type="button" class="more" data-retry>다시 시도</button></div>' : ""}`;
      return;
    }
    // 홈 값의 `time`은 받을 때마다 바뀌므로, 보이는 값이 같은지 가릴 때는 뺀다.
    const now = JSON.stringify([{ ...last, time: "" }, stock === undefined ? "" : stock]);
    if (now === seen) return;
    seen = now;
    (paint ||= import("./home-view").then((chunk) => signal.aborted || chunk.homePage(page, feed))).then((view) => {
      if (signal.aborted || !homeHeld()) return;
      const fill = () => view({ data: homeHeld(), stock });
      if (roll) rolled(fill); else fill();
    });
  };
  const feed = homeFeed(signal, (data) => {
    if (!data) {
      page.replaceChildren();
      return put(false);
    }
    failed = "";
    put(true);
    mark("link-button", false);
    draw(true);
    ring();
  }, (why, error) => {
    failed = why;
    // Worker는 본인을 확인한 뒤에만 403이 아닌 상태를 답하므로, 상태가 있으면 본인 기기다.
    if (/^\d+$/.test(error.message)) put(true);
    mark("link-button", !!homeCut());
    draw();
  });
  // 입력 칸과 알림 단추, 대화 목록 단추의 점은 홈 값과 계좌 요약을 받을 때마다, 알림을 읽을 때마다 다시 그린다.
  const ring = () => { unreadDot(homeHeld()?.unread); if (homeHeld()) import("./home-view").then((chunk) => signal.aborted || !homeHeld() || chunk.ring(homeHeld(), stock)); };
  document.addEventListener(READ, ring, { signal });
  const load = () => {
    account().catch(() => null).then((data) => {
      if (signal.aborted) return;
      stock = data ?? stock ?? null;
      if (!homeHeld()) return;
      draw(true);
      ring();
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
  if (assetFlagged() && !refused(HOME_DENIED)) put(true);
  load();
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible" && shown) load(); }, { signal });
  arm = beat(1, load, () => shown && page.isConnected && !page.classList.contains("off"), signal);
  const watch = new MutationObserver(arm);
  watch.observe(page, { attributes: true, attributeFilter: ["class"] });
  signal.addEventListener("abort", () => watch.disconnect(), { once: true });
  arm();
}

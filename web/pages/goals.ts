// @ts-nocheck
import { HOME_DENIED, assetFlagged, refused } from "../shared/account";
import { homeFeed, homeHeld } from "../shared/homefeed";
import { keep, kept } from "../shared/keep";
import { beat } from "../shared/live";
import { life, taken } from "../shared/route";
import { feelPress } from "../shared/telegram";
// 목표 페이지를 만들고 본인 계정이면 `show(page, true)`로 리포트 화면에 넣는다(`report.ts` `owned`).
// 목표 페이지는 홈 값의 `goals`와 모음(`shelves`), 목표의 요약(`digests`)을 그린다. `goals`가 없는 홈 값을 받으면 페이지를 넣지 않는다. `goals`가 있었는지는 기기의 `GOALS`에 남겨, 다음에 열 때는 홈 값을 받기 전에 페이지를 넣는다.
const GOALS = "goals";
export function goals(show) {
  const { signal } = life;
  const page = Object.assign(document.createElement("div"), { className: "page goals" });
  let shown = false, arm = () => {};
  const put = (on) => {
    if (on === shown) return;
    shown = on;
    show(page, on);
    arm();
  };
  // 목표를 그리는 글씨와 그림은 목표 조각(`goals-view.ts`)에 있고, Worker가 홈 값을 건넨 뒤에야 조각을 불러온다. 홈 값을 받기 전과 한 번도 받지 못했을 때는 안내와 다시 시도 단추만 쓴다.
  let failed = "", seen = null, paint = null, pick = null, goal = taken("goal"), shelf = taken("shelf"), asked = goal ? [goal] : shelf != null ? [shelf, "shelf"] : null;
  const draw = () => {
    const last = homeHeld();
    if (!last) {
      page.innerHTML = `<p class="status">${failed || "목표를 불러오고 있어요."}</p>${failed ? '<div class="news-box"><button type="button" class="more" data-retry>다시 시도</button></div>' : ""}`;
      return;
    }
    if (!last.goals) return;
    const now = JSON.stringify([last.goals, last.shelves, last.digests?.goals]);
    if (now === seen) return;
    seen = now;
    (paint ||= import("./goals-view").then((chunk) => signal.aborted || chunk.goalPage(page, feed))).then((view) => {
      if (signal.aborted || !homeHeld()?.goals) return;
      view.fill({ data: homeHeld() });
      ({ pick } = view);
      if (asked) pick(...asked);
      asked = null;
    });
  };
  // 홈에서 누른 목표의 쪽을 열고, 화면을 옮길 자리를 돌려준다. 조각을 아직 받지 못했으면 받은 뒤에 연다.
  page.pick = (id) => (pick ? pick(id) : void (asked = [id]));
  const feed = homeFeed(signal, (data) => {
    if (data) keep(GOALS, !!data.goals);
    if (!data?.goals) {
      page.replaceChildren();
      seen = null;
      return put(false);
    }
    failed = "";
    put(true);
    draw();
  }, (why, error) => {
    failed = why;
    // Worker는 본인을 확인한 뒤에만 403이 아닌 상태를 답하므로, 상태가 있으면 본인 기기다.
    if (kept(GOALS) && /^\d+$/.test(error.message)) put(true);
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
  if ((homeHeld() ? homeHeld().goals : kept(GOALS)) && assetFlagged() && !refused(HOME_DENIED)) put(true);
  feed.load();
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible" && shown) feed.load(); }, { signal });
  arm = beat(1, feed.load, () => shown && page.isConnected && !page.classList.contains("off"), signal);
  const watch = new MutationObserver(arm);
  watch.observe(page, { attributes: true, attributeFilter: ["class"] });
  signal.addEventListener("abort", () => watch.disconnect(), { once: true });
  arm();
}

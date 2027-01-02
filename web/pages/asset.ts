// @ts-nocheck
import { ASSET_FLAG, account, assetFlagged, assetSaved } from "../shared/account";
import { homeFeed, homeHeld } from "../shared/homefeed";
import { stale } from "../shared/session";
import { beat } from "../shared/live";
import { rolled } from "../shared/roll";
import { life } from "../shared/route";
// 자산 페이지를 만들고 본인 계정이면 `show(page, true)`로 리포트 화면에 넣는다(`report.ts` `owned`).
// Worker가 계좌 요약을 건네면 기기의 `localStorage`에 표시(`ASSET_FLAG`)를 적는다. 표시가 있는 기기는 리포트 화면을 열자마자 자산 페이지를 넣는다.
// 받은 계좌 요약은 `sessionStorage`에 두어 같은 세션에서 다시 연 리포트 화면은 받은 값부터 그리고,
// 리포트 화면을 열 때와 미니 앱으로 돌아올 때, 자산 페이지가 보이는 동안 1분마다 새로 받는다. 은행과 카드의 값은 홈 값(`homefeed.ts`)에서 읽으므로 홈 값도 함께 받는다.
// 본인 계정이 아니거나 계좌 요약의 Worker가 403을 답하면 표시와 받아 둔 값을 지우고 자산 페이지를 뺀다.
export function assets(show) {
  const store = (area, value) => { try { if (value == null) area.removeItem(ASSET_FLAG); else area.setItem(ASSET_FLAG, value); } catch {} };
  const page = Object.assign(document.createElement("div"), { className: "page asset" });
  let shown = false, arm = () => {};
  const put = (on) => {
    if (on === shown) return;
    shown = on;
    show(page, on);
    arm();
  };
  // 자산을 그리는 글씨와 그림은 자산 조각(`wealth-view.ts`)에 있고, Worker가 계좌 요약이나 홈 값을 건넨 뒤에야 조각을 불러온다. 두 값을 모두 받기 전과 모두 받지 못했을 때는 안내 한 줄만 쓴다.
  // 계좌 요약(`stock`)은 받기 전이면 `undefined`, 받지 못했으면 `null`이다. 한 번 받은 요약은 받지 못한 회차에도 그대로 둔다. `lost`는 홈 값을 한 번도 받지 못했는지다.
  const { signal } = life;
  let stock = assetSaved() ?? undefined, seen = null, paint = null, lost = false;
  // 앞에 그린 값과 같으면 다시 그리지 않고, 다르면 바뀐 큰 글씨 숫자를 굴려 다시 그린다. 값이 같아도 휴장이면 기준 시각의 지금 시각을 바꾸려고 다시 그린다(`again`).
  const draw = (roll = false, again = false) => {
    const data = homeHeld();
    if (!stock && !data) {
      page.innerHTML = `<h2>내 자산</h2><p class="status">${stock === null && lost ? "자산을 불러오지 못했어요. 미니 앱을 다시 열면 새로 받아요." : "자산을 불러오고 있어요."}</p>`;
      return;
    }
    const now = JSON.stringify([stock === undefined ? "" : stock, data && { ...data, time: "" }, lost]);
    if (now === seen && !again) return;
    const same = now === seen;
    seen = now;
    (paint ||= import("./wealth-view").then((chunk) => signal.aborted || chunk.assetPage(page))).then((view) => {
      if (signal.aborted) return;
      const fill = () => view({ data: homeHeld(), stock, lost });
      if (roll && !same) rolled(fill); else fill();
    });
  };
  const home = homeFeed(signal, (data) => {
    lost = !data;
    draw(true);
    if (data) put(true);
  }, () => { lost = !homeHeld(); draw(); });
  draw();
  if (assetFlagged()) put(true);
  const load = () => account().then((data) => {
    if (signal.aborted) return;
    store(localStorage, data && "1");
    store(sessionStorage, data && JSON.stringify(data));
    stock = data;
    draw(true, !!data && stale(data.live?.time || data.time));
    put(!!data);
  }, () => { if (signal.aborted) return; stock ??= null; draw(); });
  const both = () => { home.load(); return load(); };
  both();
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible" && shown) both(); }, { signal });
  // 자산 페이지가 보이는 동안에는 1분마다 정시 3초 뒤에 새로 받는다. 다른 페이지로 넘기거나 화면이 숨으면 멈추고, 다시 보이면 주기로 돌아간다.
  arm = beat(1, both, () => shown && page.isConnected && !page.classList.contains("off"), signal);
  const watch = new MutationObserver(arm);
  watch.observe(page, { attributes: true, attributeFilter: ["class"] });
  signal.addEventListener("abort", () => watch.disconnect(), { once: true });
  arm();
}

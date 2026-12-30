// @ts-nocheck
import { HOME_DENIED, account, assetFlagged, assetSaved, homeAsk, refused } from "../shared/account";
import { beat } from "../shared/live";
import { rolled } from "../shared/roll";
import { life } from "../shared/route";
import { feelPress } from "../shared/telegram";
// 홈 페이지를 만들고 본인 계정이면 `show(page, true)`로 리포트 화면에 넣는다(`report.ts` `owned`).
// 투자 페이지의 표시(`ASSET_FLAG`)가 있는 기기는 리포트 화면을 열자마자 홈을 넣고, 표시가 없는 기기는 invest-home Worker가 본인으로 확인한 뒤에 넣는다. Worker가 403을 답하면 홈을 빼고 받아 둔 값을 지운다.
// 은행·카드 내역과 일정은 기기에 적지 않고, 받은 값(`last`)은 문서가 열려 있는 동안만 기억해 지수 단추로 다시 그린 화면이 쓴다.
// 리포트 화면을 열 때와 미니 앱으로 돌아올 때, 홈이 보이는 동안 1분마다 홈 값과 계좌 요약을 새로 받는다. 총자산의 증권 값은 투자 페이지와 같은 계좌 요약(`account`)에서 읽는다.
let last = null;
// 홈 값을 받지 못한 이유. Worker는 본인을 확인한 뒤에만 403이 아닌 상태를 답하므로, 상태가 있으면 본인 기기다.
const WHY = { 504: "홈 서버의 답이 늦어요.", stale: "미니 앱을 연 지 하루가 지났어요. 미니 앱을 다시 열면 새로 받아요." };
const why = (error) => WHY[error.message] || "홈 서버에 연결하지 못했어요.";
export function homes(show) {
  const { signal } = life;
  const page = Object.assign(document.createElement("div"), { className: "page home" });
  let shown = false, arm = () => {};
  const put = (on) => {
    if (on === shown) return;
    shown = on;
    show(page, on);
    arm();
  };
  // 홈을 그리는 글씨와 그림은 홈 조각(`home-view.ts`)에 있고, Worker가 홈 값을 건넨 뒤에야 조각을 불러온다. 홈 값을 받기 전과 한 번도 받지 못했을 때는 안내와 다시 시도 단추만 쓴다.
  // 그린 뒤에 받지 못하면 그린 값은 두고, 받지 못한 이유(`failed`)와 값의 시각을 홈 맨 위에 쓴다.
  // 계좌 요약(`stock`)은 받기 전이면 `undefined`, 받지 못했으면 `null`이다. 한 번 받은 요약은 받지 못한 회차에도 그대로 둔다.
  let stock = assetSaved() ?? undefined, failed = "", seen = null, paint = null, acts = 0;
  const draw = (roll = false) => {
    if (!last) {
      page.innerHTML = `<h2>총자산</h2><p class="status">${failed || "홈을 불러오고 있어요."}</p>${failed ? '<div class="news-box"><button type="button" class="more" data-retry>다시 시도</button></div>' : ""}`;
      return;
    }
    // 홈 값의 `time`은 받을 때마다 바뀌므로, 보이는 값이 같은지 가릴 때는 뺀다.
    const now = JSON.stringify([{ ...last, time: failed && last.time }, stock === undefined ? "" : stock, failed]);
    if (now === seen) return;
    seen = now;
    (paint ||= import("./home-view").then((chunk) => chunk.homePage(page, act))).then((view) => {
      if (signal.aborted || !last) return;
      const fill = () => view({ data: last, stock, failed });
      if (roll) rolled(fill); else fill();
    });
  };
  const take = (data) => {
    if (!data) {
      last = null;
      page.replaceChildren();
      return put(false);
    }
    last = data;
    failed = "";
    put(true);
    draw(true);
  };
  // 정기 항목 결정이나 분류를 보내고 바뀐 홈 값으로 다시 그린다. 그사이 먼저 떠난 요청이 가져온 옛 값은 버린다(`acts`).
  // 답을 받지 못했어도 서버가 처리했을 수 있으므로 홈 값을 다시 받아 서버에 적힌 상태를 그린다. 서버가 처리했으면 `true`를, 아니면 응답 상태나 오류 문구를 돌려준다.
  const act = (body) => {
    acts += 1;
    return homeAsk("/act", body).then((data) => { acts += 1; if (!signal.aborted) take(data); return true; }, (error) => { acts += 1; return load().then(() => error.message); });
  };
  const load = () => {
    const begun = acts;
    account().catch(() => null).then((data) => {
      if (signal.aborted) return;
      stock = data ?? stock ?? null;
      if (last) draw(true);
    });
    return homeAsk().then((data) => { if (!signal.aborted && begun === acts) take(data); }, (error) => {
      if (signal.aborted || begun !== acts) return;
      failed = why(error);
      if (/^\d+$/.test(error.message)) put(true);
      draw();
    });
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

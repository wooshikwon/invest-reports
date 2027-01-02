// @ts-nocheck
import { account, assetSaved, homeAsk } from "./account";
import { HOME_APP, locked } from "./device";
import { beat } from "./live";
import { rolled } from "./roll";
import { feelPress } from "./telegram";
// 홈 값의 요청과 보관. 홈 페이지(`pages/home.ts`), 목표 페이지(`pages/goals.ts`), 라이프 페이지(`pages/life.ts`), 투자 페이지(`pages/asset.ts`), 자산 상세 내역 화면(`pages/ledger.ts`), 알림 화면(`pages/alerts.ts`)이 함께 쓴다.
// 은행·카드 내역과 일정, 메모, 식사, 사람은 기기에 적지 않고, 받은 값(`held`)은 문서가 열려 있는 동안만 기억해 그 자리에서 다시 그린 화면이 쓴다.
// 서버가 메모를 읽는 동안에는 `WAIT`마다 새로 받아 처리 결과를 보인다.
const WAIT = 3000;
// 값을 받지 못하면 1분마다 받는 회차 사이에도 이 간격(밀리초)으로 다시 받는다. 이어서 이보다 많이 실패해야 끊긴 것으로 본다(`cut`).
const RETRY = [3e3, 7e3, 15e3, 30e3, 60e3];
let held = null, acts = 0, asking = null, waiting = 0, last = Promise.resolve(), again = 0, missed = 0, cut = null;
export const homeHeld = () => held;
// 홈 서버의 값을 받지 못한 이유. 연결된 서버 화면(`pages/links.ts`)도 쓴다.
const WHY = { 504: "홈 서버의 답이 늦어요.", stale: "미니 앱을 연 지 하루가 지났어요. 미니 앱을 다시 열면 새로 받아요." };
export const why = (error) => WHY[error.message] || "홈 서버에 연결하지 못했어요.";
// 홈 서버와 끊긴 상태. 받지 못한 이유(`why`)와 마지막으로 받은 시각(`last`)이고, 끊기지 않았으면 `null`이다. 홈의 연결 단추(`pages/home.ts`)와 연결된 서버 화면이 쓴다.
export const homeCut = () => cut;
// 홈 값을 듣는 화면들. 어느 화면이 부른 요청이든 받은 값은 모두에게 알린다.
const ears = new Set();
// 홈 값을 처음 받아 본인을 확인했거나 본인이 아니라고 답하면 문서에 내는 이벤트의 이름.
export const HELD = "home-held";
// 홈 화면 앱의 아이콘에는 읽지 않은 알림의 수를 뱃지로 붙인다. 아이폰은 알림을 허용한 앱에만 뱃지를 보인다.
const badge = (data) => { if (HOME_APP && data) navigator.setAppBadge?.(data.alarms.filter((one) => !one.read).length).catch(() => {}); };
const take = (data) => {
  const turned = !held !== !data;
  held = data;
  badge(data);
  missed = 0;
  cut = null;
  if (turned) document.dispatchEvent(new Event(HELD));
  ears.forEach((ear) => ear.heard(data));
  clearTimeout(again);
  if (ears.size && data?.memos.some((memo) => memo.state === "reading")) again = setTimeout(load, WAIT);
};
const miss = (error) => {
  missed += 1;
  if (missed > RETRY.length || error.message === "stale") cut = { why: why(error), last: held?.time || "" };
  ears.forEach((ear) => ear.lost(why(error), error));
  clearTimeout(again);
  if (ears.size && !cut) again = setTimeout(() => { if (document.visibilityState === "visible") load(); }, RETRY[missed - 1]);
};
// 여러 화면이 함께 부르면 한 번만 받는다. 먼저 떠난 요청이 결정을 보낸 뒤에 가져온 옛 값과, 답을 기다리는 결정(`waiting`)이 있는 동안 가져온 값은 버린다(`acts`).
const load = () => {
  if (asking) return asking;
  const begun = acts, sent = homeAsk().then((data) => { if (begun === acts && !waiting) take(data); },
    (error) => { if (begun === acts && !waiting) miss(error); }).finally(() => { if (asking === sent) asking = null; });
  return (asking = sent);
};
// 제안의 결정, 분류, 메모, 체크, 일정, 지운 브리핑, 식사, 사람, 물음의 답을 보내고 바뀐 홈 값을 받는다.
// 답을 받지 못했어도 서버가 처리했을 수 있으므로 홈 값을 다시 받아 서버에 적힌 상태를 그린다. 서버가 처리했으면 `true`를, 아니면 응답 상태나 오류 문구를 돌려준다.
// 이어 보낸 결정은 앞 결정의 답을 받은 뒤 차례로 보낸다. 마지막 답에 앞 결정이 모두 있으므로 마지막 답만 그리고, 결과는 그린 뒤에 돌려준다.
const act = (body) => {
  const turn = (step) => { acts += 1; asking = null; waiting += step; };
  turn(1);
  const sent = last.then(() => homeAsk("/act", body));
  last = sent.catch(() => {});
  return sent.then((data) => { turn(-1); return waiting ? last.then(() => true) : (take(data), true); },
    (error) => { turn(-1); return (waiting ? last : load()).then(() => error.message); });
};
// 푸시를 눌러 연 문서는 주소에 그 알림의 번호(`alarm`)가 있다. 번호를 주소에서 빼고 읽은 알림으로 적는다. 로그인 상자가 뜨면 로그인해 다시 연 문서가 적는다.
export function initAlarm() {
  const params = new URLSearchParams(location.search), id = params.get("alarm");
  if (!id || locked()) return;
  params.delete("alarm");
  history.replaceState(history.state, "", `?${params}`);
  act({ action: "alarm", ids: [id] });
}
// 받은 홈 값은 `heard(data)`로, 받지 못한 이유와 오류는 `lost(why, error)`로 넘긴다. 본인이 아니라고 답하면(403) `data`는 `null`이고 받아 둔 값을 지운다.
export function homeFeed(signal, heard, lost) {
  const ear = { heard, lost };
  ears.add(ear);
  signal.addEventListener("abort", () => ears.delete(ear), { once: true });
  return { load, act };
}
// 자산 상세 내역 화면과 알림 화면의 본문(`page`)을 홈 값과 계좌 요약으로 그린다. 받아 둔 홈 값이 있으면 바로 그리고, 화면을 열 때와 미니 앱으로 돌아올 때, 화면이 보이는 동안 1분마다 두 값을 새로 받는다.
// 화면을 그리는 글씨와 단추는 홈 조각(`pages/home-view.ts`)에 있고, Worker가 홈 값을 건넨 뒤에야 조각을 불러온다. `open(chunk, feed)`는 조각에서 본문을 그리는 함수를 만든다. `head`는 값을 받기 전 안내 위에 쓰는 제목이다.
export function homeScreen(page, signal, head, open) {
  // 계좌 요약(`stock`)은 받기 전이면 `undefined`, 받지 못했으면 `null`이다. 한 번 받은 요약은 받지 못한 회차에도 그대로 둔다.
  let stock = assetSaved() ?? undefined, failed = "", seen = null, paint = null;
  const status = (text, more = "") => { page.innerHTML = `${head}<p class="status">${text}</p>${more}`; };
  const draw = (roll = false) => {
    if (!held) return status(failed || "내역을 불러오고 있어요.", failed ? '<div class="news-box"><button type="button" class="more" data-retry>다시 시도</button></div>' : "");
    const now = JSON.stringify([{ ...held, time: "" }, stock === undefined ? "" : stock]);
    if (now === seen) return;
    seen = now;
    (paint ||= import("../pages/home-view").then((chunk) => signal.aborted || open(chunk, feed))).then((view) => {
      if (signal.aborted || !held) return;
      const fill = () => view({ data: held, stock });
      if (roll) rolled(fill); else fill();
    });
  };
  const feed = homeFeed(signal, (data) => {
    failed = "";
    if (data) return draw(true);
    status("본인 계정에서만 볼 수 있어요.");
  }, (why) => { failed = why; draw(); });
  const renew = () => {
    account().catch(() => null).then((data) => {
      if (signal.aborted) return;
      stock = data ?? stock ?? null;
      if (held) draw(true);
    });
    return feed.load();
  };
  page.addEventListener("click", (event) => {
    const retry = event.target.closest("[data-retry]");
    if (!retry) return;
    feelPress();
    retry.disabled = true;
    renew().finally(() => { retry.disabled = false; });
  });
  draw();
  renew();
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible") renew(); }, { signal });
  beat(1, renew, () => true, signal)();
}

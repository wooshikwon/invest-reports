// @ts-nocheck
import { homeAsk } from "../shared/account";
import { homeCut, why } from "../shared/homefeed";
import { beat } from "../shared/live";
import { feelPress } from "../shared/telegram";
// 연결된 서버 화면(`?links=1`)은 머리 상자의 연결 단추가 여는 화면이다. 미니 앱이 값을 받는 앱과 서버마다 연결 상태와 마지막으로 받은 시각을 보인다.
// 연결 상태는 invest-home Worker(`POST /links`)가 본인을 확인한 뒤에만 건네고, 받은 값은 기기에 적지 않는다. 화면을 그리는 글씨는 연결 조각(`links-view.ts`)에 있고, Worker가 값을 건넨 뒤에야 조각을 불러온다.
// 화면을 열 때와 미니 앱으로 돌아올 때, 화면이 보이는 동안 1분마다 새로 받는다. 받지 못하면 `RETRY`마다 다시 받고, 이어서 이보다 많이 실패했거나 홈 값도 끊겼으면 확인할 연결에 홈 서버를 쓴다.
const RETRY = [5e3, 15e3];
export function mount(root, { signal }) {
  const title = "연결된 서버";
  document.title = title;
  document.getElementById("issue-bar").textContent = title;
  const page = Object.assign(document.createElement("div"), { className: "links-page" });
  root.replaceChildren(page);
  let data = null, paint = null, asking = null, missed = 0, again = 0;
  const status = (text, more = "") => { page.innerHTML = `<h2>${title}</h2><p class="status">${text}</p>${more}`; };
  const draw = (failed = "") => {
    if (!data) return status(failed || "연결 상태를 불러오고 있어요.", failed ? '<div class="news-box"><button type="button" class="more" data-retry>다시 시도</button></div>' : "");
    (paint ||= import("./links-view").then((chunk) => signal.aborted || chunk.linksPage(page))).then((view) => { if (!signal.aborted && data) view({ data, failed }); });
  };
  const load = () => (asking ||= homeAsk("/links").then((found) => {
    if (signal.aborted) return;
    data = found;
    missed = 0;
    clearTimeout(again);
    if (data) draw(); else status("본인 계정에서만 볼 수 있어요.");
  }, (error) => {
    if (signal.aborted) return;
    missed += 1;
    clearTimeout(again);
    if (missed <= RETRY.length) again = setTimeout(load, RETRY[missed - 1]);
    if (!data || missed > RETRY.length || homeCut()) draw(why(error));
  }).finally(() => { asking = null; }));
  page.addEventListener("click", (event) => {
    const retry = event.target.closest("[data-retry]");
    if (!retry) return;
    feelPress();
    retry.disabled = true;
    load().finally(() => { retry.disabled = false; });
  });
  signal.addEventListener("abort", () => clearTimeout(again), { once: true });
  draw();
  load();
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible") load(); }, { signal });
  beat(1, load, () => true, signal)();
}
export function unmount() {}

// @ts-nocheck
import { ASSET_URL, HOME_DENIED, assetFlagged, refused } from "../shared/account";
import { homeHeld, homeScreen } from "../shared/homefeed";
import { slider, tabLine } from "../shared/motion";
import { feelPress, tg } from "../shared/telegram";
// 알림 화면(`?alerts=1`)은 리포트 화면 머리 상자의 알림 단추가 여는 화면이다. 본인에게는 "알림"과 "설정" 두 탭을, 다른 사람에게는 알림 설정만 보인다.
// 알림 탭은 은행·카드 알림과 두 지수의 투자 알림을 종목별 뉴스 목록과 같은 모양으로 쓰고, 그 글씨는 홈 조각(`home-view.ts`)의 `alertsPage`에 있다.
// 설정 탭은 미니 앱 봇이 봇 대화창으로 보내는 알림을 종류마다 켜고 끈다.
// 설정은 사람마다 invest-account Worker의 `POST /alerts`에 본인 서명(initData)과 함께 적고, claude-svr의 toss_trader.alerts가 그 설정대로 보낸다. 처음에는 모두 꺼져 있다.
// 거래 30분 전과 거래 집행 완료·실패는 본인(Worker가 `owner`로 답한 사람)에게만 보인다.
// 알림을 켤 때는 봇이 대화창에 메시지를 보내도록 텔레그램의 허락(`requestWriteAccess`)을 먼저 받는다. 허락하지 않으면 켜지 않는다.
const KINDS = [
  ["remind", "거래 30분 전", "집행 시각 30분 전에 그날 주문 요청과 결정 상태를 알려요.", true],
  ["execution", "거래 집행 완료·실패", "집행이 끝나면 체결 내역을, 집행하지 못하면 사유를 알려요.", true],
  ["report", "예측 분석 완료", "나스닥·바이오 판단 리포트가 올라오면 알려요.", false],
  ["news", "종목 뉴스 업데이트", "종목 뉴스가 올라오면 지수마다 기사 제목을 모아 알려요.", false],
  ["move", "나스닥·바이오 3%·5% 등락", "애프터마켓·선물시장·프리마켓·정규장 값이 앞 정규장 종가보다 3%, 5% 넘게 움직이면 알려요. 문턱마다 그 날짜에 한 번만 알려요.", false],
];
const ask = (set = null) => fetch(`${ASSET_URL}/alerts`, { method: "POST", cache: "no-store", body: JSON.stringify({ initData: tg.initData, ...(set ? { set } : {}) }) })
  .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); });
// 텔레그램이 허락 창을 띄울 수 없는 판(6.9 미만)은 허락을 묻지 않는다. 이미 허락한 사람에게는 텔레그램이 창 없이 참을 답한다.
const allowed = () => new Promise((done) => (tg.requestWriteAccess && tg.isVersionAtLeast?.("6.9") ? tg.requestWriteAccess((granted) => done(!!granted)) : done(true)));

// 알림 종류마다 켜고 끄는 단추를 `box`에 쓴다.
const settings = (box, { owner, prefs }, signal) => {
  box.innerHTML = '<p class="lead">켠 알림은 이 봇과의 대화창으로 와요. 처음에는 모두 꺼져 있어요.</p><div class="rows"></div><p class="note"></p>';
  const rows = box.querySelector(".rows"), note = box.querySelector(".note");
  KINDS.filter(([, , , mine]) => owner || !mine).forEach(([kind, name, desc]) => {
    const row = rows.appendChild(Object.assign(document.createElement("div"), { className: "row" }));
    row.innerHTML = `<div><b>${name}</b><span>${desc}</span></div><button type="button" class="switch" role="switch"></button>`;
    const button = row.querySelector("button");
    button.setAttribute("aria-label", name);
    const set = (on) => button.setAttribute("aria-checked", String(on));
    set(!!prefs[kind]);
    button.addEventListener("click", async () => {
      if (button.disabled) return;
      feelPress();
      const on = button.getAttribute("aria-checked") !== "true";
      button.disabled = true;
      note.textContent = "";
      if (on && !(await allowed())) {
        button.disabled = false;
        note.textContent = "봇이 대화창에 메시지를 보내도록 허락해야 알림을 받을 수 있어요.";
        return;
      }
      set(on);
      ask({ [kind]: on }).then((answer) => signal.aborted || set(!!answer.prefs[kind]), () => {
        if (signal.aborted) return;
        set(!on);
        note.textContent = "설정을 저장하지 못했어요. 미니 앱을 다시 열고 눌러 주세요.";
      }).finally(() => { button.disabled = false; });
    });
  });
};

export function mount(root, { signal }) {
  const page = Object.assign(document.createElement("div"), { className: "alerts-page" }), head = document.createElement("h2"), box = document.createElement("div");
  const name = (title) => { document.title = document.getElementById("issue-bar").textContent = title; };
  const status = (text) => { box.innerHTML = `<p class="status">${text}</p>`; };
  name(head.textContent = "알림 설정");
  page.append(head, box);
  root.replaceChildren(page);
  if (!(tg && tg.initData)) return status("텔레그램 앱에서 열어야 알림을 설정할 수 있다.");
  // 홈이 열린 적 있는 기기는 두 탭을 바로 두고, 다른 기기는 Worker가 본인(`owner`)이라고 답한 뒤에 둔다.
  let split = false;
  const tabs = () => {
    if (split) return;
    split = true;
    name("알림");
    const list = Object.assign(document.createElement("div"), { className: "home" });
    const mark = tabLine(head, ["알림", "설정"], (i) => { feelPress(); slides.go(i); });
    let drawn = false;
    const slides = slider([[list], [box]], head, { fit: true, change: (i) => { mark(i, drawn); drawn = true; }, name: "alert-tabs", feel: true });
    homeScreen(list, signal, "", (chunk) => chunk.alertsPage(list));
  };
  status("설정을 불러오는 중이다.");
  if (homeHeld() || (assetFlagged() && !refused(HOME_DENIED))) tabs();
  ask().then((answer) => {
    if (signal.aborted) return;
    if (answer.owner) tabs();
    settings(box, answer, signal);
  }, () => signal.aborted || status("설정을 불러오지 못했다. 미니 앱을 다시 열면 새로 받는다."));
}
export function unmount() {}

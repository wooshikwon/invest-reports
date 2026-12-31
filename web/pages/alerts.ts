// @ts-nocheck
import { ASSET_URL, HOME_DENIED, assetFlagged, homeAsk, refused } from "../shared/account";
import { HOME_APP, decode64, deviceAsk, pass } from "../shared/device";
import { homeHeld, homeScreen } from "../shared/homefeed";
import { slider, tabLine } from "../shared/motion";
import { feelPress, tg } from "../shared/telegram";
// 알림 화면(`?alerts=1`)은 본인 화면 머리 상자의 알림 단추가 여는 화면이다. "알림"과 "설정" 두 탭을 둔다. 본인이 아니면 안내만 쓴다.
// 알림 탭은 은행·카드 알림과 두 지수의 투자 알림을 뉴스 탭의 목록과 같은 모양으로 쓰고, 그 글씨는 홈 조각(`home-view.ts`)의 `alertsPage`에 있다.
// 설정 탭은 미니 앱 봇이 봇 대화창으로 보내는 알림을 종류마다 켜고 끈다. 그 위에는 텔레그램에서 연 화면이면 홈 화면 앱의 등록 코드와 등록한 기기를, 홈 화면 앱이면 푸시 알림을 둔다.
// 설정은 invest-account Worker의 `POST /alerts`에 본인 서명(initData)과 함께 적고, claude-svr의 toss_trader.alerts가 그 설정대로 보낸다. 처음에는 모두 꺼져 있다.
// 알림을 켤 때는 봇이 대화창에 메시지를 보내도록 텔레그램의 허락(`requestWriteAccess`)을 먼저 받는다. 허락하지 않으면 켜지 않는다.
const KINDS = [
  ["remind", "거래 30분 전", "집행 시각 30분 전에 그날 주문 요청과 결정 상태를 알려요."],
  ["execution", "거래 집행 완료·실패", "집행이 끝나면 체결 내역을, 집행하지 못하면 사유를 알려요."],
  ["report", "예측 분석 완료", "나스닥·바이오 판단 리포트가 올라오면 알려요."],
  ["news", "종목 뉴스 업데이트", "종목 뉴스가 올라오면 지수마다 기사 제목을 모아 알려요."],
  ["move", "나스닥·바이오 3%·5% 등락", "애프터마켓·선물시장·프리마켓·정규장 값이 앞 정규장 종가보다 3%, 5% 넘게 움직이면 알려요. 문턱마다 그 날짜에 한 번만 알려요."],
];
const ask = (set = null) => fetch(`${ASSET_URL}/alerts`, { method: "POST", cache: "no-store", body: JSON.stringify({ initData: pass(), ...(set ? { set } : {}) }) })
  .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); });
// 텔레그램이 허락 창을 띄울 수 없는 판(6.9 미만)은 허락을 묻지 않는다. 이미 허락한 사람에게는 텔레그램이 창 없이 참을 답한다.
const allowed = () => new Promise((done) => (tg?.requestWriteAccess && tg.isVersionAtLeast?.("6.9") ? tg.requestWriteAccess((granted) => done(!!granted)) : done(true)));

// 홈 화면 앱을 등록하는 코드를 만들고, 등록한 기기를 등록한 시각으로 보이고 지운다.
const devices = (box, signal) => {
  box.innerHTML = `<h3>홈 화면 앱</h3><div class="row"><div><b>등록 코드</b><span>홈 화면에 추가한 앱을 처음 열 때 적어요.</span></div><button type="button" class="plain" data-code>만들기</button></div>
    <p class="code" hidden></p><div class="joined"></div><p class="note" role="alert"></p>`;
  const code = box.querySelector(".code"), list = box.querySelector(".joined"), note = box.querySelector(".note");
  const send = (body) => {
    note.textContent = "";
    return deviceAsk({ initData: pass(), ...body }).catch(() => { if (!signal.aborted) note.textContent = "서버에 연결하지 못했어요. 잠시 뒤 다시 눌러 주세요."; });
  };
  const draw = (answer) => {
    if (signal.aborted || !answer) return;
    list.innerHTML = answer.devices.map(({ id, at }) => `<div class="row"><div><b>등록한 기기</b><span>${at.slice(5, 16).replace("-", "/").replace("T", " ")}</span></div><button type="button" class="plain" data-drop="${id}">지우기</button></div>`).join("");
  };
  box.addEventListener("click", async (event) => {
    const button = event.target.closest("button:not(:disabled)");
    if (!button) return;
    feelPress();
    button.disabled = true;
    if (button.dataset.drop) return draw(await send({ do: "drop", id: button.dataset.drop })), void (button.disabled = false);
    const made = await send({ do: "code" });
    button.disabled = false;
    if (signal.aborted || !made) return;
    code.hidden = false;
    code.innerHTML = `<b>${made.code.slice(0, 4)} ${made.code.slice(4)}</b><span>${made.minutes}분 안에 한 번만 쓸 수 있어요.</span>`;
  });
  send({ do: "list" }).then(draw);
};
// 이 앱이 푸시를 받을 주소를 만들어 홈 서버에 맡기거나 지우고, 시험 알림을 부탁한다. 아이폰은 단추를 누른 직후에만 알림 허용을 물으므로 서버의 공개 키는 미리 받아 둔다.
const pushes = async (box, signal) => {
  const manager = window.pushManager;
  box.innerHTML = `<h3>휴대폰 알림</h3><div class="row"><div><b>푸시 알림</b><span>앱을 닫아 두어도 알림이 와요.</span></div><button type="button" class="switch" role="switch" aria-label="푸시 알림" aria-checked="false" disabled></button></div>
    <div class="row"><div><b>시험 알림</b><span>누르고 10초 뒤에 와요. 그사이 휴대폰을 잠가 보세요.</span></div><button type="button" class="plain" disabled>보내기</button></div><p class="note" role="alert"></p>`;
  const [flip, trial] = box.querySelectorAll("button"), note = box.querySelector(".note");
  const lost = () => { note.textContent = "홈 서버에 연결하지 못했어요. 잠시 뒤 다시 눌러 주세요."; };
  if (!manager) return void (note.textContent = "이 기기는 푸시 알림을 받을 수 없어요. iOS 18.4부터 받을 수 있어요.");
  const asked = homeAsk("/push", { do: "key" });
  asked.catch(() => {});
  let held = await manager.getSubscription().catch(() => null);
  if (signal.aborted) return;
  const draw = () => {
    flip.setAttribute("aria-checked", String(!!held));
    flip.disabled = false;
    trial.disabled = !held;
  };
  draw();
  flip.addEventListener("click", async () => {
    feelPress();
    flip.disabled = true;
    note.textContent = "";
    try {
      if (held) {
        await homeAsk("/push", { do: "remove", endpoint: held.endpoint });
        await held.unsubscribe();
        held = null;
      } else if ((await Notification.requestPermission()) !== "granted") note.textContent = "아이폰의 설정 → 알림에서 이 앱의 알림을 허용해 주세요.";
      else {
        const made = await manager.subscribe({ userVisibleOnly: true, applicationServerKey: decode64((await asked).key) }), { endpoint, keys } = made.toJSON();
        await homeAsk("/push", { do: "add", endpoint, key: keys.p256dh, auth: keys.auth });
        held = made;
      }
    } catch { lost(); }
    if (!signal.aborted) draw();
  });
  trial.addEventListener("click", async () => {
    feelPress();
    trial.disabled = true;
    note.textContent = "";
    await homeAsk("/push", { do: "trial" }).then(({ after }) => { note.textContent = `${after}초 뒤에 보내요.`; }, lost);
    if (!signal.aborted) draw();
  });
};

// 알림 종류마다 켜고 끄는 단추를 `box`에 쓴다.
const settings = (box, { prefs }, signal) => {
  box.innerHTML = '<p class="lead">켠 알림은 텔레그램 봇과의 대화창으로 와요. 처음에는 모두 꺼져 있어요.</p><div class="rows"></div><p class="note"></p>';
  const rows = box.querySelector(".rows"), note = box.querySelector(".note");
  KINDS.forEach(([kind, name, desc]) => {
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
  name(head.textContent = "알림");
  page.append(head, box);
  root.replaceChildren(page);
  if (!pass()) return status("본인 계정에서만 볼 수 있어요.");
  // 홈이 열린 적 있는 기기는 두 탭을 바로 두고, 다른 기기는 Worker가 설정을 답한 뒤에 둔다.
  let split = false;
  const tabs = () => {
    if (split) return;
    split = true;
    const list = Object.assign(document.createElement("div"), { className: "home" });
    const mark = tabLine(head, ["알림", "설정"], (i) => { feelPress(); slides.go(i); });
    let drawn = false;
    const slides = slider([[list], [box]], head, { fit: true, change: (i) => { mark(i, drawn); drawn = true; }, name: "alert-tabs", feel: true });
    homeScreen(list, signal, "", (chunk) => chunk.alertsPage(list));
  };
  status("설정을 불러오고 있어요.");
  if (homeHeld() || (assetFlagged() && !refused(HOME_DENIED))) tabs();
  ask().then((answer) => {
    if (signal.aborted) return;
    tabs();
    settings(box, answer, signal);
    const own = Object.assign(document.createElement("section"), { className: "device" });
    box.prepend(own);
    (HOME_APP ? pushes : devices)(own, signal);
  }, (error) => signal.aborted || status(error.message === "403" ? "본인 계정에서만 볼 수 있어요." : "설정을 불러오지 못했어요. 미니 앱을 다시 열면 새로 받아요."));
}
export function unmount() {}

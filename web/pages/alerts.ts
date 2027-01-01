// @ts-nocheck
import { HOME_DENIED, assetFlagged, homeAsk, refused } from "../shared/account";
import { HOME_APP, decode64, deviceAsk, pass } from "../shared/device";
import { homeHeld, homeScreen } from "../shared/homefeed";
import { slider, tabLine } from "../shared/motion";
import { feelPress, tg } from "../shared/telegram";
// 알림 화면(`?alerts=1`)은 본인 화면 머리 상자의 알림 단추가 여는 화면이다. "알림"과 "제안", "설정" 세 탭을 두고, 주소의 `alerts`가 `offers`면 제안 탭부터 보인다. 본인이 아니면 안내만 쓴다.
// 알림 탭은 두 지수의 주문 요청과 게이트 상태, 홈 서버의 알림을 최근 것부터 뉴스 탭의 목록과 같은 모양으로 쓰고, 그 글씨는 홈 조각(`home-view.ts`)의 `alertsPage`에 있다.
// 제안 탭은 물음, 일정 제안, 확인할 거래처럼 사용자가 답할 일을 최근 것부터 모은다. 그 글씨는 홈 조각의 `offersPage`에 있고, 탭 이름 옆에 답할 일의 수를 쓴다.
// 설정 탭은 홈 화면 앱이면 푸시 알림을, 텔레그램에서 연 화면이면 홈 화면 앱의 등록 코드와 등록한 기기를 두고, 그 아래에서 푸시로 받을 알림의 종류를 켜고 끈다.
// 종류의 이름과 켠 상태는 홈 서버(`POST /push`)가 갖는다. 끈 종류도 알림 탭에는 쌓인다.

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

// 푸시로 받을 알림의 종류마다 켜고 끄는 단추를 `box`에 쓴다.
const settings = (box, { kinds }, signal) => {
  box.innerHTML = '<h3>푸시로 받을 알림</h3><p class="lead">꺼도 알림 탭에는 남아요.</p><div class="rows"></div><p class="note" role="alert"></p>';
  const rows = box.querySelector(".rows"), note = box.querySelector(".note");
  kinds.forEach(({ kind, title, text, on }) => {
    const row = rows.appendChild(Object.assign(document.createElement("div"), { className: "row" }));
    row.innerHTML = `<div><b>${title}</b><span>${text}</span></div><button type="button" class="switch" role="switch" aria-label="${title}"></button>`;
    const button = row.querySelector("button"), set = (now) => button.setAttribute("aria-checked", String(now));
    set(on);
    button.addEventListener("click", async () => {
      const want = button.getAttribute("aria-checked") !== "true";
      feelPress();
      set(want);
      button.disabled = true;
      note.textContent = "";
      await homeAsk("/push", { do: "kind", kind, on: want }).catch(() => {
        set(!want);
        note.textContent = "홈 서버에 연결하지 못했어요. 잠시 뒤 다시 눌러 주세요.";
      });
      button.disabled = false;
    });
  });
};

export function mount(root, { signal }) {
  const page = Object.assign(document.createElement("div"), { className: "alerts-page" }), head = document.createElement("h2"), box = document.createElement("div");
  const name = (title) => { document.title = document.getElementById("issue-bar").textContent = title; };
  name(head.textContent = "알림");
  page.append(head, box);
  root.replaceChildren(page);
  if (!pass()) return void (box.innerHTML = '<p class="status">본인 계정에서만 볼 수 있어요.</p>');
  // 홈이 열린 적 있는 기기는 세 탭을 바로 두고, 다른 기기는 홈 서버가 본인으로 확인한 뒤에 둔다.
  const own = Object.assign(document.createElement("section"), { className: "device" }), kinds = own.cloneNode();
  let split = false;
  const tabs = () => {
    if (split) return;
    split = true;
    const list = Object.assign(document.createElement("div"), { className: "home" }), offers = Object.assign(document.createElement("div"), { className: "home offers" });
    const mark = tabLine(head, ["알림", "제안", "설정"], (i) => { feelPress(); slides.go(i); }), offer = head.querySelectorAll("button")[1], start = new URLSearchParams(location.search).get("alerts") === "offers" ? 1 : 0;
    let drawn = false, at = start;
    box.replaceChildren(own, kinds);
    const slides = slider([[list], [offers], [box]], head, { fit: true, start, change: (i) => { mark(i, drawn); drawn = true; at = i; }, name: "alert-tabs", feel: true });
    homeScreen(list, signal, "", (chunk, feed) => chunk.alertsPage(list, feed, () => slides.go(1)));
    homeScreen(offers, signal, "", (chunk, feed) => chunk.offersPage(offers, feed, (count) => { offer.innerHTML = `제안${count ? `<small>${count}</small>` : ""}`; mark(at, true); }));
    (HOME_APP ? pushes : devices)(own, signal);
  };
  const status = (text) => { (split ? kinds : box).innerHTML = `<p class="status">${text}</p>`; };
  if (homeHeld() || (assetFlagged() && !refused(HOME_DENIED))) tabs();
  status("설정을 불러오고 있어요.");
  homeAsk("/push", { do: "kinds" }).then((answer) => {
    if (signal.aborted) return;
    if (!answer) return status("본인 계정에서만 볼 수 있어요.");
    tabs();
    settings(kinds, answer, signal);
  }, () => signal.aborted || status("설정을 불러오지 못했어요. 알림 화면을 다시 열면 새로 받아요."));
}
export function unmount() {}

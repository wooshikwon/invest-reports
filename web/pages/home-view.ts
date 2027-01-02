// @ts-nocheck
import "./home-view.css";
import { goalRows } from "./goal-figures";
import { toGoal, toLife } from "./report";
import { ASSET_LOOK, CALENDAR, CARET, CHECK, CHEVRON, askList, assetDay, assetMoney, assetRemember, assetRow, assetSum, assetText, assetUnits, assetView, assetWhole, dateSheet, hush, read, wasRead } from "./asset-view";
import { HOME, homeAsk } from "../shared/account";
import { gaugeCard, indexInk } from "../shared/card";
import { INDEX_NAME, mark } from "../shared/chrome";
import { weekday } from "../shared/format";
import { homeHeld } from "../shared/homefeed";
import { beat } from "../shared/live";
import { slider, tabLine, toast } from "../shared/motion";
import { develop, forget, shrink } from "../shared/photo";
import { PLAIN } from "../shared/plain";
import { roll } from "../shared/roll";
import { descend, follow, key, life, taken, visit } from "../shared/route";
import { scroller } from "../shared/scroller";
import { DIMS, legend, nearest, onTap, shape } from "../shared/svg";
import { feelPress, feelSlide, tg } from "../shared/telegram";
import { viewer } from "../shared/viewer";
import { briefs } from "./brief";
import { WEATHER, weather } from "./weather-view";
import { mealLine, mealSheet } from "./meal-view";
// 홈 조각. 홈의 글씨와 그림은 모두 이 파일과 날씨 블록(`weather-view.ts`)에 있고, 공개 화면(`home.ts`)은 Worker가 홈 값을 건넨 뒤에만 이 파일을 `import()`로 불러온다.
// 빌드는 이 파일과 `home-view.css`를 `assets/home-view-*.js`·`assets/home-view-*.css`로 따로 낸다. 금액·날짜 글씨와 종목 줄은 투자 조각(`asset-view.ts`)의 것을 쓴다.
// 홈 값의 뜻(거래, 분류, 잔고, 카드 미결제액, 거래 예정)은 claude-svr의 home-agent가 정하고, 이 파일은 고른 기간의 합계와 그림에 쓰는 누적 지출, 지금 총자산만 셈한다.
// 홈 페이지(`homePage`)는 오늘 브리핑, 한 주씩 넘기는 달력과 고른 날짜의 날씨와 할 일, 메모, 진행 중인 목표(`goal-figures.ts`), 어젯밤 수면과 이번 주 운동, 이번 주 술, 챙기는 사람의 가장 가까운 생일이나 약속, 고른 날짜의 거래와 거래 예정, 내 자산을 보이고, 고른 달이나 날짜, 기간의 지출 그림과 거래, 정기 지출 항목은 자산 상세 내역 화면(`ledgerPage`)이 보인다.
const won = (v) => `${v < 0 ? "−" : ""}${assetMoney(v, "KRW")}`;
// 막대 위의 짧은 금액. 만 원부터는 만 단위, 억 원부터는 억 단위로 쓰고, 백만 원 미만과 억 단위는 소수 첫째 자리까지 쓰며 그 아래는 버린다.
const short = (v) => v < 1e4 ? v.toLocaleString("ko-KR") : v < 1e6 ? `${Math.floor(v / 1e3) / 10}만` : v < 1e8 ? `${Math.floor(v / 1e4).toLocaleString("ko-KR")}만` : `${Math.floor(v / 1e7) / 10}억`;
// 시각의 서울 날짜와 시각을 "12.30 17:09 기준"으로 쓴다.
const seoul = (time) => new Date(Date.parse(time) + 9 * 36e5).toISOString();
const asOf = (time) => time ? `${assetDay(seoul(time).slice(0, 10))} ${seoul(time).slice(11, 16)} 기준` : "";
export const longDay = (day) => `${+day.slice(5, 7)}월 ${+day.slice(8, 10)}일 (${weekday(day)})`;
const join = (...words) => words.filter(Boolean).join(" · ");
const sum = (list, value) => list.reduce((total, item) => total + value(item), 0);
export const rows = (list) => `<div class="rows">${list.join("")}</div>`;
// 지출·수입 합계에 들어가지 않는 거래의 이름.
const ASIDE = { transfer: "본인 이체", settlement: "카드 대금" };
// 분류하지 못한 지출과 수입의 분류 이름. 이 분류는 거래 이름 옆 배지로 쓴다.
const UNSORTED = "확인 필요";
// 서버가 상대 이름을 읽지 못한 알림의 이름. 금액도 읽지 못했으면 0원이다.
const UNREAD = "읽지 못한 알림";
// 은행·카드 알림의 종류마다 신호등 색과 제목. 홈에서는 거래 내역 화면의 집행 신호등 카드와 같은 모양으로, 알림 화면에서는 투자 알림과 한 목록에 쓴다.
const NOTICE = { unpaid: ["red", "카드 대금 미납"], short: ["red", "잔고 부족"], stale: ["orange", "오래된 값"] };
export const card = (color, name, side, text, more = "") => `<div class="trade gate"><div class="top ask"><span><i class="lamp ${color}"></i><b>${name}</b></span><span class="day">${side}</span></div>`
  + `<p class="why">${assetText(text)}</p>${more}</div>`;
// 일정 제안 카드의 제목 오른쪽 글씨와 본문. 메시지에서 찾은 날짜와 시각, 이름과 장소, 앱을 쓴다.
const planWords = (p) => [join(longDay(p.date), p.time || "시각 미정"), `${join(p.title, p.place)}. ${p.app} 메시지에서 찾은 일정이에요.`];
// 물음 카드의 제목. 서버가 정한 종류(`kind`)마다 다르다.
const ASKED = { stay: "장소 확인", meal: "식사 확인", person: "사람 확인", todo: "할 일 확인", day: "하루 확인", watch: "일정 확인", care: "나에 대해" };
// 자산 상세 내역 화면의 거래와 제안 탭의 확인할 거래는 앞의 `STEP`건, 거래 상자의 거래는 `SOME`건만 보이고, 더 보기를 누를 때마다 `STEP`개씩 더 보인다.
export const STEP = 10;
const SOME = 5;
// 고를 답이 없는 물음에 적는 글자 수.
const ANSWER = 20;
export const more = (list, name, count) => (list.length > count ? `<div class="news-box"><button type="button" class="more" data-more="${name}">${list.length - count}개 더 보기${CARET}</button></div>` : "");

// 거래 줄. 홈의 거래 절과 자산 상세 내역 화면이 함께 쓴다.
const sourceName = ({ accounts, cards }, id) => [...accounts, ...cards].find((source) => source.id === id)?.name || "";
const plus = (v, kind) => (kind === "income" ? `<span class="up">+${won(v)}</span>` : `−${won(v)}`);
// 거래 줄과 알림의 날짜. "MM/DD"로 쓴다. 은행·카드 알림은 처음 나타난 시각(`at`)을 "MM/DD HH:MM"으로 쓴다.
export const slashDay = (day) => day.slice(5).replace("-", "/");
export const since = ({ at }) => `${slashDay(at.slice(0, 10))} ${at.slice(11, 16)}`;
// 거래 한 줄. 이름 아래에 날짜와 시각("MM/DD HH:MM"), 산 물건(`item`)을, 금액 아래에 결제한 계좌나 카드를 쓴다. 분류는 거래 상자에만 쓴다. 지출은 −, 수입은 +를 붙이고, 합계에 들어가지 않는 본인 이체와 카드 대금은 부호 없이 회색으로 쓴다.
// 분류를 바꿀 수 있는 거래(`group`이 있는 거래)와 본인 이체, 카드 대금을 누르면 거래 상자를 연다. 날짜를 따로 쓴 목록에서는 날짜를 뺀다(`dated`).
const entry = (data, e, dated = true) => {
  const aside = ASIDE[e.kind], unsorted = !aside && e.category === UNSORTED, name = assetText(e.name) + (unsorted ? `<span class="badge">${UNSORTED}</span>` : "");
  const sub = join([dated && slashDay(e.date), e.time].filter(Boolean).join(" "), assetText(e.item));
  const row = assetRow(name, sub, aside ? won(e.amount) : e.name === UNREAD && !e.amount ? "금액 모름" : plus(e.amount, e.kind), assetText(sourceName(data, e.source)));
  return row.replace('"asset-item"', `"asset-item${aside ? " aside" : ""}"${e.group || aside ? ` role="button" tabindex="0" data-entry="${data.entries.indexOf(e)}"` : ""}`);
};
// 거래 예정 한 줄. 금액 아래에 돈이 나갈 계좌나 카드를 쓴다.
export const soon = (data, u) => assetRow(assetText(u.name), slashDay(u.date), `−${won(u.amount)}`, assetText(sourceName(data, u.source)));
// 정기 지출 항목. 매월, 매주, 매년(`cycle`)마다 건수와 그 아래에 합계를 쓴 단추를 두고, 누르면 그 아래에 항목을 펼친다(`unfolded`). 항목마다 이름 아래에 결제일과 종료일을, 금액 아래에 결제한 계좌나 카드를 쓴다.
const regulars = (data, unfolded) => [...new Set(data.regulars.map((r) => r.cycle))].map((cycle) => {
  const list = data.regulars.filter((r) => r.cycle === cycle), total = sum(list, (r) => r.amount), on = unfolded.includes(cycle);
  return `<button type="button" class="cycle" data-cycle="${cycle}" aria-expanded="${on}"><span>${cycle} ${list.length}건${total ? `<small>${won(total)}</small>` : ""}</span>${CARET}</button>${!on ? "" : rows(list.map((r) => assetRow(assetText(r.name), join(assetText(r.rule), r.until && `${r.until.slice(0, 4)}.${assetDay(r.until)}까지`), r.amount ? `−${won(r.amount)}` : "금액 모름", assetText(sourceName(data, r.source)))))}`;
}).join("") || '<div class="empty">정기 지출 항목이 없어요</div>';
const late = (a, b) => `${b.date} ${b.time}`.localeCompare(`${a.date} ${a.time}`);
// 결정, 분류, 메모, 체크, 물음의 답을 보내는 함수를 만든다. 서버가 처리하지 못했으면 이유를 알린다.
export const sender = (act) => (body) => act(body).then((heard) => {
  if (heard !== true) toast(/^4/.test(heard) ? "그사이 내용이 바뀌어 처리하지 못했어요" : "답을 받지 못했어요. 바뀌지 않았으면 다시 눌러 주세요");
  return heard;
});
// 확인 모달. 거래 상자 위에 물음(`title`)과 저장할 내용(`body`)을 띄우고, [확인]을 눌러야 `run`을 부른다. [취소]나 모달 바깥을 누르면 아무것도 저장하지 않는다. 닫는 함수를 돌려준다.
export const confirming = (title, body, run) => {
  const ask = Object.assign(document.createElement("div"), { className: "help-card home home-confirm" });
  ask.innerHTML = `<div class="card" role="alertdialog" aria-label="${title}"><h3>${title}</h3><div class="rows">${body}</div><div class="act"><button type="button" class="no">취소</button><button type="button" class="yes">확인</button></div></div>`;
  ask.addEventListener("click", (event) => {
    const yes = event.target.closest(".yes");
    if (!yes && event.target !== ask && !event.target.closest(".no")) return;
    feelPress();
    ask.remove();
    if (yes) run();
  });
  document.body.append(ask);
  return () => ask.remove();
};
// 거래 상자. 거래 줄이나 확인할 거래를 누르면 그 묶음의 거래, 서버가 낸 제안과 이유, 분류 단추, 메모 칸을 띄운다. 분류는 묶음의 거래에 모두 적용된다.
// 분류를 바꿀 수 없는 본인 이체와 카드 대금은 거래와 분류 이름만 보인다.
// 분류와 제안의 답은 확인 모달(`confirming`)에서 [확인]을 눌러야 보낸다.
// 새 홈 값을 받으면 열린 상자(`opened`)도 다시 그리고, 적고 있던 메모는 그대로 둔다.
const MEMO = 300;
let opened = null;
const detail = (given, { id, group, ids }, act) => {
  const sheet = Object.assign(document.createElement("div"), { className: "help-card home home-detail" }), send = sender(act), { signal } = life;
  sheet.innerHTML = '<div class="card"><h3><span></span><button type="button" class="close" aria-label="닫기">✕</button></h3><div class="offer"></div><div class="list"></div><div class="sorts"></div>'
    + `<div${group ? "" : " hidden"}><mark>메모</mark><textarea rows="2" maxlength="${MEMO}" ${PLAIN} placeholder="무슨 돈인지 적어 주면 읽고 반영해요"></textarea><div class="act one"><button type="button" class="send" disabled>메모 보내기</button></div><div class="answer"></div></div></div>`;
  const at = (name) => sheet.querySelector(name), area = at("textarea");
  let data = given, count = SOME, busy = false, quit = () => {};
  const shut = () => {
    quit();
    sheet.remove();
    signal.removeEventListener("abort", shut);
    if (opened === show) opened = null;
  };
  const lock = (on) => { busy = on; sheet.querySelectorAll(".act button, .tabs button").forEach((button) => (button.disabled = on)); at(".send").disabled = on || !area.value.trim(); };
  const row = (name, old, now) => `<div class="asset-item"><strong>${name}</strong><div><strong>${old}${now}</strong></div></div>`;
  const draw = () => {
    const review = data.reviews.find((one) => one.id === id), list = data.entries.filter((e) => ids.includes(e.id)).sort(late), last = list[0];
    if (!last) return shut();
    const memo = data.memos.filter((one) => one.target === id || one.target === group).at(-1), { regular } = review || {};
    at("h3 span").textContent = review?.name || last.name;
    const changed = (key, write) => (regular.before && key in regular.before ? `<s>${regular.before[key] ? write(regular.before[key]) : "없음"}</s> → ` : "");
    const facts = regular ? row(regular.before ? "정기 항목 변경" : "정기 항목으로 적기", changed("rule", assetText), assetText(regular.rule)) + row(review.kind === "income" ? "수입" : "지출", changed("amount", won), won(regular.amount))
      + (regular.before && "method" in regular.before ? row("결제 수단", changed("method", assetText), assetText(regular.method || "모름")) : "") : "";
    const sorted = review?.category ? row("분류", "", assetText(review.category)) : "", approve = '<button type="button" data-decision="approve">제안대로 반영</button>';
    at(".offer").innerHTML = !review ? "" : `<div class="trade">${review.guess ? `<div class="top"><b>${assetText(review.guess)}</b></div>` : ""}<p class="why">${review.ready ? assetText(review.reason) : "어떤 거래인지 살펴보고 있어요."}</p>`
      + (facts || sorted ? `<div class="rows">${facts}${sorted}</div>` : "")
      + (regular ? `<div class="act"><button type="button" data-decision="reject">${regular.before ? "바꾸지 않기" : "정기 아님"}</button>${approve}</div>` : sorted ? `<div class="act one">${approve}</div>` : "") + "</div>";
    at(".list").innerHTML = `<mark>거래 ${list.length}건</mark>` + rows(list.slice(0, count).map((e) => assetRow(`${longDay(e.date)}${e.time && ` ${e.time}`}`, join(list.some((o) => o.name !== last.name) && assetText(e.name), assetText(e.item)), ASIDE[e.kind] ? won(e.amount) : plus(e.amount, e.kind), assetText(sourceName(data, e.source)))))
      + more(list, "list", count);
    const label = ASIDE[last.kind] || last.category, names = data.categories[last.kind] || [...new Set(Object.values(data.categories).flat())];
    at(".sorts").innerHTML = !group ? `<mark>분류</mark><p>${assetText(label)}</p>` : `<mark>분류</mark><div class="tabs">${names.map((name) => `<button type="button"${name === label ? ' class="on"' : ""}>${assetText(name)}</button>`).join("")}</div>`;
    at(".answer").innerHTML = memo ? `<p class="said">${assetText(memo.text)}</p><p>${memo.state === "reading" ? "메모를 읽고 있어요." : assetText(memo.reply)}</p>` : "";
    lock(busy);
  };
  const show = (opened = (fresh) => { data = fresh; draw(); });
  const decide = (body) => { lock(true); return send(body).then((heard) => { lock(false); return heard === true; }); };
  area.addEventListener("input", () => lock(busy));
  sheet.addEventListener("click", (event) => {
    const hit = (selector) => event.target.closest(selector);
    if (event.target === sheet || hit(".close")) return shut();
    const review = data.reviews.find((one) => one.id === id), chosen = hit("[data-decision]"), pick = hit(".tabs button");
    if (hit("[data-more]")) { feelPress(); count += STEP; return draw(); }
    if (chosen) {
      feelPress();
      quit = confirming(chosen.dataset.decision === "approve" ? "제안대로 반영할까요?" : "이 제안을 거절할까요?", at(".offer .rows").innerHTML,
        () => decide({ action: "review", id, decision: chosen.dataset.decision, category: review.category }).then((done) => done && shut()));
      return;
    }
    if (pick) {
      feelPress();
      if (pick.classList.contains("on")) return shut();
      const old = at(".tabs .on")?.textContent, category = pick.textContent;
      quit = confirming("이 분류로 저장할까요?", row(at("h3 span").innerHTML, "", `${data.entries.filter((e) => ids.includes(e.id)).length}건`) + row("분류", old ? `<s>${assetText(old)}</s> → ` : "", assetText(category)),
        () => decide({ action: "category", group, category }).then((done) => done && shut()));
      return;
    }
    if (hit(".send")) {
      feelPress();
      return decide({ action: "memo", target: review ? id : group, text: area.value.trim() }).then((done) => { if (done) { area.value = ""; lock(false); at(".card").scrollTop = at(".card").scrollHeight; } });
    }
  });
  signal.addEventListener("abort", shut);
  document.body.append(sheet);
  draw();
};
const detailOf = (data, e, act) => detail(data, { id: data.reviews.find((one) => one.entries.includes(e.id))?.id, group: e.group, ids: data.entries.filter((o) => (e.group ? o.group === e.group : o === e)).map((o) => o.id) }, act);
// 날짜마다 하나인 메모. 거래에 붙이는 메모(`memos`)와 달리 홈 값의 `notes`에 있고, 사진의 내용은 따로 받는다.
const PENCIL = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M10.6 3.2l2.2 2.2M3 13l.7-2.9 7.4-7.4a1.1 1.1 0 0 1 1.6 0l.6.6a1.1 1.1 0 0 1 0 1.6L5.9 12.3Z"/></svg>';
// 아이폰에서 받은 사진은 아래에 찍은 시각과 장소를 쓴다.
const pictures = (list) => (list.length ? `<div class="photos">${list.map(({ id, time, place }) => `<div><button type="button" class="photo" data-photo="${id}" aria-label="사진 크게 보기"><img alt=""></button>${time ? `<small>${assetText([time, place].filter(Boolean).join(" "))}</small>` : ""}</div>`).join("")}</div>` : "");
// 글과 사진을 적는 상자. 메모 상자(`noteSheet`)와 식사 상자(`meal-view.ts`)가 함께 쓴다. 적어 둔 기록(`record`)을 고치거나, 없으면 새로 적는다. `action`은 요청의 이름, `word`는 물음에 쓰는 기록의 이름이다.
// `body`는 적는 칸이고, `open(sheet, ready)`가 칸을 채운 뒤 칸을 읽는 함수를 돌려준다. `read(kept)`는 서버에 있는 기록이면 고치는 값을, 아니면 더하는 값을 내고, `able(count)`는 사진이 `count`장일 때 저장할 수 있는지를, `flaw()`는 보낼 수 없는 값의 안내를 낸다. 칸이 바뀌면 `ready`를 부른다.
// 저장하면 글, 뺀 사진, 더한 사진의 차례로 보낸다. 바꾸지 않은 글은 보내지 않지만, 확인받지 않은 기록(`settled`가 거짓)은 그대로도 보낸다. 일부만 보냈으면 상자를 열어 두고, 다시 저장하면 남은 것만 보낸다. 저장하지 않은 내용이 있으면 닫기 전에 묻는다.
export const recordSheet = ({ action, name, word, title, body, record, settled = !!record, open }, act) => {
  const sheet = Object.assign(document.createElement("div"), { className: `help-card home ${name}` }), { signal } = life, id = record?.id || crypto.randomUUID();
  sheet.innerHTML = `<div class="card"><h3>${title}<button type="button" class="close" aria-label="닫기">✕</button></h3><fieldset>${body}`
    + `<div class="photos"><label class="add">사진 추가<input type="file" accept="image/*" multiple></label><div class="shots"></div></div><p role="status" hidden></p>`
    + `<div class="act${record ? "" : " one"}">${record ? '<button type="button" class="remove">지우기</button>' : ""}<button type="button" class="send">저장</button></div></fieldset></div>`;
  const at = (name) => sheet.querySelector(name);
  // 사진은 보냈는지(`sent`), 뺐는지(`gone`), 보내지 못했는지(`lost`)를 적는다.
  let shots = (record?.photos || []).map((one) => ({ id: one.id, sent: true })), quit = () => {};
  const shown = () => shots.filter((one) => !one.gone), unsent = () => shots.filter((one) => !one.sent), ready = () => (at(".send").disabled = !form.able(shown().length));
  const form = open(sheet, ready), wrote = () => JSON.stringify(form.read(true));
  // 서버에 기록이 있는지(`kept`)와 마지막으로 적힌 글(`base`), 다시 보내지 않아도 되는 글(`done`).
  let kept = !!record, base = wrote(), done = settled ? base : null;
  const tell = (text) => { at("[role=status]").textContent = text; at("[role=status]").hidden = !text; };
  const draw = () => {
    at(".shots").innerHTML = shown().map((one) => `<span class="photo${one.lost ? " lost" : ""}" ${one.src ? "" : `data-photo="${one.id}"`}><img alt=""${one.src ? ` src="${one.src}"` : ""}><button type="button" class="drop" data-drop="${one.id}" aria-label="사진 빼기">✕</button></span>`).join("");
    sheet.querySelectorAll("[data-photo]").forEach(develop);
    ready();
  };
  // 자판이 올라오면 상자를 남은 화면에 맞춘다.
  const room = () => Object.assign(sheet.style, { top: `${visualViewport.offsetTop}px`, height: `${visualViewport.height}px` });
  const shut = () => {
    quit();
    sheet.remove();
    signal.removeEventListener("abort", shut);
    visualViewport.onresize = visualViewport.onscroll = null;
  };
  const leave = () => {
    if (wrote() === base && !unsent().length && shown().length === shots.length) return shut();
    quit = confirming("저장하지 않고 닫을까요?", "", shut);
  };
  // 보내거나 사진을 줄이는 동안(`work`) 닫기 단추만 누를 수 있다. 그사이 상자를 닫으면 남은 사진은 보내지 않는다.
  const hold = (work) => { at("fieldset").disabled = true; return work().finally(() => { at("fieldset").disabled = false; if (sheet.isConnected) draw(); }); };
  const send = (what, more) => act({ action, do: what, id, ...more }).then((heard) => heard === true);
  const failed = () => tell("저장하지 못했어요. 다시 눌러 주세요.");
  const save = async () => {
    const now = wrote(), flaw = form.flaw?.();
    if (flaw) return tell(flaw);
    tell("저장하고 있어요.");
    if (now !== done) {
      if (!await send(kept ? "edit" : "add", form.read(kept))) return failed();
      kept = true;
      base = done = now;
    }
    for (const one of shots.filter(({ gone }) => gone)) {
      if (!await send("detach", { photo: one.id })) return failed();
      shots = shots.filter((other) => other !== one);
    }
    const left = unsent();
    for (const [i, one] of left.entries()) {
      if (!sheet.isConnected) return;
      tell(`사진을 보내고 있어요. ${i + 1}/${left.length}`);
      one.sent = await send("attach", { photo: one.id, data: one.src.split(",")[1] });
      one.lost = !one.sent;
      draw();
    }
    if (!unsent().length) return shut();
    tell(`사진 ${unsent().length}장을 보내지 못했어요. 저장을 누르면 다시 보내요.`);
  };
  const pick = async (files) => {
    let bad = 0;
    tell("사진을 준비하고 있어요.");
    for (const file of files) await shrink(file).then((src) => shots.push({ id: crypto.randomUUID(), src }), () => (bad += 1));
    tell(bad ? `사진 ${bad}장은 열 수 없는 형식이에요.` : "");
  };
  sheet.addEventListener("change", ({ target }) => { if (target.files?.length) hold(() => pick([...target.files])).then(() => (target.value = "")); });
  sheet.addEventListener("click", (event) => {
    const hit = (selector) => event.target.closest(selector), drop = hit("[data-drop]");
    if (event.target === sheet || hit(".close")) return leave();
    if (!hit("button")) return;
    feelPress();
    if (drop) {
      const one = shots.find((shot) => shot.id === drop.dataset.drop);
      if (one.sent) one.gone = true; else shots = shots.filter((shot) => shot !== one);
      return draw();
    }
    if (hit(".send")) return hold(save);
    if (hit(".remove")) quit = confirming(`이 ${word} 지울까요?`, record.photos.length ? `<p>사진 ${record.photos.length}장도 함께 지워요.</p>` : "", () => hold(() => send("remove").then((done) => (done ? shut() : tell("지우지 못했어요. 다시 눌러 주세요.")))));
  });
  signal.addEventListener("abort", shut);
  visualViewport.onresize = visualViewport.onscroll = room;
  document.body.append(sheet);
  room();
  draw();
};
// 메모 상자. 고른 날짜(`day`)의 메모(`note`)를 고치거나, `note`가 없으면 새로 쓴다. 글과 사진 가운데 하나만 있어도 저장한다.
const NOTE = 5000;
const noteSheet = (day, note, act) => recordSheet({
  action: "note", name: "home-note", word: "메모를", title: `${longDay(day)} 메모`, record: note,
  body: `<textarea maxlength="${NOTE}" ${PLAIN} aria-label="메모" placeholder="글을 쓰거나 사진만 올려도 돼요"></textarea>`,
  open: (sheet, ready) => {
    const area = sheet.querySelector("textarea"), text = () => area.value.trim();
    area.value = note ? note.text.trim() : "";
    area.addEventListener("input", ready);
    return { read: (kept) => (kept ? { text: text() } : { day, text: text() }), able: (count) => !!text() || count > 0 };
  },
}, act);
export const seoulToday = () => seoul(new Date().toISOString()).slice(0, 10);
export const later = (day, n) => new Date(Date.parse(day) + n * 864e5).toISOString().slice(0, 10);
export const apart = (from, to) => (Date.parse(to) - Date.parse(from)) / 864e5;
export const dayOf = (day) => new Date(day).getUTCDay();
export const weekOf = (day) => later(day, -dayOf(day));
const daysIn = (month) => new Date(Date.UTC(+month.slice(0, 4), +month.slice(5), 0)).getUTCDate();
const before = (month) => new Date(Date.UTC(+month.slice(0, 4), +month.slice(5) - 2, 1)).toISOString().slice(0, 7);
// 두 날짜를 "12월 24일 ~ 30일"로 쓴다. 달이 다르면 뒤 날짜에도 달을 쓴다.
const stretch = (from, to) => `${+from.slice(5, 7)}월 ${+from.slice(8)}일 ~ ${from.slice(0, 7) === to.slice(0, 7) ? "" : `${+to.slice(5, 7)}월 `}${+to.slice(8)}일`;
// 일정 상자. 일정(`one`, 홈 값의 `schedules` 항목)을 고치거나, `one`이 없으면 고른 날짜(`day`)의 일정을 새로 적는다. 날짜와 시각, 되풀이하는 날은 글씨 위에 투명하게 겹친 휴대폰의 고르기 칸으로 고른다.
// 한 번 하는 일정과 되풀이하는 일정은 서로 바꾸지 못하므로, 고칠 때는 한 번 하는 일정의 종류만 고른다. 이미 시작한 되풀이 일정은 오늘부터 바뀌므로 시작하는 날을 보이지 않는다.
// 새 일정은 채운 칸만, 고친 일정은 바꾼 칸만 보낸다. 서버가 적지 못하면 상자를 그대로 두고 이유를 쓰고, 그사이 없어진 일정이면 상자를 닫는다.
export const PLUS = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 3v10M3 8h10"/></svg>';
const KINDS = { once: "하루", span: "기간", due: "마감", rule: "되풀이" }, LAST = "마지막 ";
const PACES = ["매일", "매주", "매월", "매월 마지막", "매년"], WEEKDAYS = [..."일월화수목금토"].map((d) => `${d}요일`), MONTHS = Array.from({ length: 12 }, (_, i) => `${i + 1}월`), DATES = Array.from({ length: 31 }, (_, i) => `${i + 1}일`);
export const scheduleSheet = (day, one, act) => {
  const sheet = Object.assign(document.createElement("div"), { className: "help-card home home-note schedule-sheet" }), { signal } = life, today = seoulToday(), begun = !!one?.cycle && one.first < today;
  const chip = (name, label, type) => `<label class="chip"><b></b><input type="${type}" name="${name}" aria-label="${label}"></label>`, wipe = (name, label) => `<button type="button" class="wipe" data-wipe="${name}" aria-label="${label} 지우기">✕</button>`;
  const choose = (name, label, list) => `<label class="chip"><b></b><select name="${name}" aria-label="${label}">${list.map((word) => `<option>${word}</option>`).join("")}</select></label>`;
  sheet.innerHTML = `<div class="card"><h3>${one ? "일정 고치기" : "새 일정"}<button type="button" class="close" aria-label="닫기">✕</button></h3><fieldset><div class="facts"><input name="title" maxlength="200" ${PLAIN} enterkeyhint="done" aria-label="제목" placeholder="제목">`
    + (one?.cycle ? "" : `<div class="tabs">${Object.keys(KINDS).filter((kind) => !one || kind !== "rule").map((kind) => `<button type="button" data-kind="${kind}">${KINDS[kind]}</button>`).join("")}</div>`)
    + `<div class="line" data-line="cycle"><span>되풀이</span>${choose("pace", "주기", PACES)}${choose("weekday", "요일", WEEKDAYS)}${choose("month", "달", MONTHS)}${choose("date", "날", DATES)}</div>`
    + `<div class="line" data-line="first"><span></span>${chip("first", "시작하는 날", "date")}</div><div class="line" data-line="last"><span></span>${chip("last", "끝나는 날", "date")}${wipe("last", "끝나는 날")}</div>`
    + `<div class="line"><span>시각</span>${chip("time", "시각", "time")}${wipe("time", "시각")}</div><label class="line"><span>장소</span><input name="place" maxlength="200" ${PLAIN} enterkeyhint="done"></label>`
    + `<button type="button" class="line task" role="checkbox"><span>할 일</span><small></small>${CHECK}</button></div>${begun ? '<p class="rule">오늘부터 바뀌고 지난날은 그대로예요.</p>' : ""}<p role="status" hidden></p>`
    + `<div class="act${one ? "" : " one"}">${one ? '<button type="button" class="remove">지우기</button>' : ""}<button type="button" class="send">저장</button></div></fieldset></div>`;
  const at = (name) => sheet.querySelector(name), field = (name) => at(`[name="${name}"]`), get = (name) => field(name).value.trim(), line = (name) => at(`[data-line="${name}"]`);
  let kind = one?.cycle ? "rule" : one?.last ? (one.first ? "span" : "due") : "once", todo = !!one?.todo, dates = {}, quit = () => {};
  // 되풀이하는 날의 처음 값은 날짜 하나(`from`)에서 정한다.
  const pace = (from) => { field("weekday").value = WEEKDAYS[dayOf(from)]; field("month").value = `${+from.slice(5, 7)}월`; field("date").value = `${+from.slice(8)}일`; };
  const VALUE = { "매일": () => "", "매주": () => get("weekday"), "매월": () => get("date"), "매월 마지막": () => LAST + get("weekday"), "매년": () => `${`${parseInt(get("month"))}`.padStart(2, "0")}/${`${parseInt(get("date"))}`.padStart(2, "0")}` };
  const read = () => ({ title: get("title"), first: kind === "due" ? "" : begun ? one.first : get("first"), last: kind === "once" ? "" : get("last"), time: get("time"), place: get("place"),
    cycle: kind === "rule" ? get("pace").slice(0, 2) : "", value: kind === "rule" ? VALUE[get("pace")]() : "", todo: kind === "due" || todo });
  const tell = (text) => { at("[role=status]").textContent = text; at("[role=status]").hidden = !text; };
  const dayText = (date) => (date.slice(0, 4) === today.slice(0, 4) ? "" : `${date.slice(0, 4)}년 `) + longDay(date);
  // 보낼 수 없는 값의 안내.
  const flaw = ({ first, last, cycle, value }) => (last && last < (begun ? today : first) ? (begun ? "끝나는 날은 오늘이나 그 뒤여야 해요." : "끝나는 날이 시작하는 날보다 빨라요.")
    : cycle === "매년" && parseInt(get("date")) > daysIn(`2028-${value.slice(0, 2)}`) ? `${get("month")}에는 ${get("date")}이 없어요.` : "");
  const draw = () => {
    const now = read(), bad = flaw(now), rule = kind === "rule", way = get("pace");
    sheet.querySelectorAll("[data-kind]").forEach((button) => { button.classList.toggle("on", button.dataset.kind === kind); button.setAttribute("aria-pressed", button.dataset.kind === kind); });
    line("cycle").hidden = !rule;
    Object.entries({ weekday: ["매주", "매월 마지막"], month: ["매년"], date: ["매월", "매년"] }).forEach(([name, ways]) => (field(name).parentNode.hidden = !ways.includes(way)));
    line("first").hidden = kind === "due" || begun;
    line("last").hidden = kind === "once";
    line("first").firstChild.textContent = kind === "once" ? "날짜" : "시작";
    line("last").firstChild.textContent = kind === "due" ? "마감" : "끝";
    sheet.querySelectorAll(".chip").forEach((box) => {
      const { type, value } = box.lastChild, words = box.firstChild;
      words.textContent = !value ? "없음" : type === "date" ? dayText(value) : value;
      words.classList.toggle("none", !value);
    });
    at('[data-wipe="last"]').hidden = !rule || !get("last");
    at('[data-wipe="time"]').hidden = !get("time");
    at(".task").hidden = kind === "due";
    at(".task").classList.toggle("on", todo);
    at(".task").setAttribute("aria-checked", todo);
    at(".task small").textContent = kind === "once" ? "못 하면 다음 날로 넘어가요" : rule && way === "매일" ? "체크리스트에 보여요" : "";
    at(".send").disabled = !now.title || !!bad;
    tell(bad);
  };
  // 자판이 올라오면 상자를 남은 화면에 맞추고, 적던 칸을 보이는 자리로 옮긴다.
  const room = () => {
    Object.assign(sheet.style, { top: `${visualViewport.offsetTop}px`, height: `${visualViewport.height}px` });
    if (sheet.contains(document.activeElement)) document.activeElement.scrollIntoView({ block: "nearest" });
  };
  const shut = () => {
    quit();
    sheet.remove();
    signal.removeEventListener("abort", shut);
    visualViewport.onresize = visualViewport.onscroll = null;
  };
  const leave = () => {
    if (at("fieldset").disabled || JSON.stringify(read()) === base) return shut();
    quit = confirming("저장하지 않고 닫을까요?", "", shut);
  };
  // 요청 하나를 보낸다. 기다리는 동안에는 닫기 단추만 누를 수 있다. 상자를 이미 닫았으면 적지 못한 이유를 화면 아래에 띄운다.
  const send = (body, failed) => {
    at("fieldset").disabled = true;
    return act({ action: "schedule", ...body, ...(one && { id: one.id }) }).then((heard) => {
      if (heard === true || heard === "404") shut(); else at("fieldset").disabled = false;
      if (heard === true) return true;
      const why = heard === "404" ? "이미 지웠거나 끝난 일정이에요." : heard === "400" ? "이 제목이나 날짜로는 저장할 수 없어요." : failed;
      if (sheet.isConnected) tell(why); else toast(why);
      return false;
    });
  };
  const save = () => {
    const now = read(), body = Object.fromEntries(Object.entries(now).filter(([name, v]) => (one ? v !== one[name] : v)));
    if (!Object.keys(body).length) return shut();
    tell("저장하고 있어요.");
    // 저장한 일정이 보던 날짜에 없으면 화면이 그대로이므로 저장한 사실을 알린다.
    send({ do: one ? "edit" : "add", ...body }, "저장하지 못했어요. 다시 눌러 주세요.")
      .then((done) => done && ![...homeHeld().events, ...homeHeld().checks].some((e) => e.date === day && e.title.endsWith(now.title)) && toast("저장했어요"));
  };
  Object.entries({ title: one?.title, first: one ? one.first : day, last: one?.last, time: one?.time, place: one?.place }).forEach(([name, value]) => (field(name).value = value || ""));
  pace(day);
  field("pace").value = "매주";
  if (one?.cycle) {
    const { cycle, value } = one, ending = value.startsWith(LAST);
    field("pace").value = cycle + (ending ? " 마지막" : "");
    if (value.endsWith("요일")) field("weekday").value = value.replace(LAST, "");
    else if (cycle === "매월") field("date").value = value;
    else if (cycle === "매년") pace(`2028-${value.replace("/", "-")}`);
  }
  dates = { first: get("first"), last: get("last") };
  const base = JSON.stringify(read());
  sheet.addEventListener("input", ({ target }) => {
    // 비울 수 없는 날짜를 지우면 고르기 전 날짜로 되돌린다.
    if (target.type === "date" && !target.value && !(kind === "rule" && target.name === "last")) target.value = dates[target.name];
    if (target.type === "date") dates[target.name] = target.value;
    draw();
  });
  sheet.addEventListener("keydown", ({ key, target }) => { if (key === "Enter" && target.matches("input:not([type])")) target.blur(); });
  sheet.addEventListener("click", (event) => {
    const hit = (selector) => event.target.closest(selector), pick = hit("[data-kind]"), blank = hit("[data-wipe]");
    if (event.target === sheet || hit(".close")) return leave();
    // 컴퓨터의 브라우저는 날짜와 시각 칸의 글씨를 눌러도 고르는 판을 띄우지 않는다.
    if (event.target.matches(".chip input")) return event.target.showPicker?.();
    if (!hit("button")) return;
    feelPress();
    if (pick) {
      const from = kind === "due" ? get("last") : get("first");
      kind = pick.dataset.kind;
      field("first").value = from;
      field("last").value = kind === "span" || kind === "due" ? from : "";
      dates = { first: from, last: get("last") };
      if (kind === "rule") pace(from);
      return draw();
    }
    if (blank) { field(blank.dataset.wipe).value = ""; return draw(); }
    if (hit(".task")) { todo = !todo; return draw(); }
    if (hit(".send")) return save();
    quit = confirming("이 일정을 지울까요?", begun ? "<p>오늘부터 보이지 않고 지난 기록은 남아요.</p>" : "", () => { tell("지우고 있어요."); send({ do: "remove" }, "지우지 못했어요. 다시 눌러 주세요."); });
  });
  signal.addEventListener("abort", shut);
  visualViewport.onresize = visualViewport.onscroll = room;
  document.body.append(sheet);
  room();
  draw();
};
// 값이나 일정, 메모가 있는 날짜와 오늘을 이른 날부터 낸다.
export const knownDays = (data, today) => [today, ...Object.keys(data.days), ...data.events.map((e) => e.date), ...data.notes.map((n) => n.day), ...data.upcoming.map((u) => u.date)].sort();
// 홈의 달력이 넘기는 주. 값이나 일정, 메모가 있는 가장 이른 날부터 가장 늦은 날까지의 주마다 첫날인 일요일을 낸다.
export const weeksOf = (data, today) => {
  const known = knownDays(data, today), first = weekOf(known[0]);
  return Array.from({ length: apart(first, weekOf(known.at(-1))) / 7 + 1 }, (_, i) => later(first, i * 7));
};
// 달력의 날짜 칸. 날짜 아래에 표시를 둔다. 일요일과 공휴일(`holidays`, 대체공휴일 포함)의 날짜는 빨간색이다.
// 표시는 이벤트 캘린더의 별이고, 일정이 있으면 지수색, 거래 예정이 있으면 회색이다.
const dayCell = (day, { events, upcoming, holidays }, today) => {
  const plans = events.filter((e) => e.date === day).length, dues = upcoming.filter((u) => u.date === day).length;
  const names = [day === today && "today", (!dayOf(day) || holidays.includes(day)) && "rest"].filter(Boolean).join(" ");
  const label = [longDay(day), holidays.includes(day) && "공휴일", plans && `일정 ${plans}건`, dues && `거래 예정 ${dues}건`].filter(Boolean).join(", ");
  return `<button type="button" data-day="${day}"${names && ` class="${names}"`} aria-label="${label}"><b>${+day.slice(8)}</b>`
    + `<span class="marks">${plans ? '<i class="plan"></i>' : ""}${dues ? '<i class="due"></i>' : ""}</span></button>`;
};
const cells = (week, data, today) => Array.from({ length: 7 }, (_, i) => dayCell(later(week, i), data, today)).join("");
const totals = (days) => `지출 <b>${won(sum(days, (d) => d.spend))}</b> 수입 <b class="up">${won(sum(days, (d) => d.income))}</b>`;
const daysFrom = ({ days }, from, to) => Object.keys(days).filter((day) => day >= from && day <= to).map((day) => days[day]);
// 건강 기록. 홈의 라이프 절과 라이프 페이지(`life-view.ts`)가 함께 쓴다. 애플워치 기록을 한 번도 받지 않았으면 두 곳 모두 그 자리에 `WAITING`을 쓴다.
export const WAITING = "애플워치 기록을 기다리고 있어요.";
// 분을 "7시간 12분"으로 쓴다.
export const hours = (minutes) => [minutes >= 60 && `${Math.floor(minutes / 60)}시간`, (minutes < 60 || minutes % 60 > 0) && `${minutes % 60}분`].filter(Boolean).join(" ");
// 한 주(`move.weeks`의 항목)의 운동 시간 합계.
export const moved = (week) => sum(Object.values(week.minutes), (v) => v);
// 이번 주 월요일부터 일요일까지 일곱 칸. 술을 마신 날(`days`)은 칠하고, 오늘은 테두리를 두르고, 오지 않은 날은 흐리게 쓴다.
export const drinkWeek = (days, today) => {
  const monday = later(today, -((dayOf(today) + 6) % 7)), names = [..."월화수목금토일"], drunk = names.filter((_, i) => days.includes(later(monday, i)));
  return `<span class="drink-week" role="img" aria-label="${drunk.length ? `술 마신 요일 ${drunk.join(", ")}` : "술 마신 날 없음"}">${names.map((name, i) => {
    const day = later(monday, i);
    return `<i class="${[days.includes(day) && "on", day === today && "today", day > today && "next"].filter(Boolean).join(" ")}">${name}</i>`;
  }).join("")}</span>`;
};
// 오늘부터 `n`일 뒤의 날을 쓴 글.
export const until = (n) => (n > 1 ? `${n}일 뒤` : n === 1 ? "내일" : "오늘");
const CAKE = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 13.5h12M3.3 13.5V9a1.2 1.2 0 0 1 1.2-1.2h7A1.2 1.2 0 0 1 12.7 9v4.5M3.3 10.7c1.6 1.2 3.1 1.2 4.7 0 1.6 1.2 3.1 1.2 4.7 0M8 7.8V5M8 2.4v.8"/></svg>';
// 홈의 라이프 절. 어젯밤 수면과 지난 7일의 막대, 이번 주 운동과 목표까지의 진행 막대, 이번 주 술 마신 날수와 요일, 챙기는 사람의 가장 가까운 생일이나 약속(`people.near`)을 한 칸씩 쓰고, 칸을 누르면 라이프 페이지를 연다. 오늘 깬 밤이나 식사의 기록이 없으면 "기록 없음"으로 쓰고, 기록이 없는 날의 막대 자리는 비운다. 가까운 생일이나 약속이 없으면 그 칸을 두지 않는다.
const living = ({ heard, goal, sleep, move, meals, people }, today) => {
  const none = '<span class="none">기록 없음</span>', tile = (name, value, figure) => `<button type="button" class="tile"><small>${name}</small><strong>${value}</strong>${figure}</button>`;
  const drink = tile("이번 주 술", meals.list.length ? `${meals.drink.count}일` : none, drinkWeek(meals.drink.days, today)), near = people?.near;
  const soonest = near ? tile(near.kind === "birthday" ? "가까운 생일" : "가까운 약속", until(apart(today, near.date)), `<span class="near">${near.kind === "birthday" ? CAKE : CALENDAR}<b>${assetText(near.name)}</b><time>${slashDay(near.date)}${near.time && ` ${near.time}`}</time></span>`) : "";
  if (!heard) return `<div class="empty">${WAITING}</div><div class="tiles">${drink}${soonest}</div>`;
  const nights = sleep.nights.slice(-7), last = nights.find((n) => n.date === today)?.minutes, high = Math.max(1, ...nights.map((n) => n.minutes)), minutes = moved(move.weeks.at(-1));
  return `<div class="tiles">${tile("어젯밤 수면", last == null ? none : hours(last), `<span class="nights">${nights.map((n) => `<i${n.date === today ? ' class="on"' : ""} style="--share: ${n.minutes / high}"></i>`).join("")}</span>`)}`
    + `${tile("이번 주 운동", `${minutes}분 <small>/ ${goal.move}분</small>`, `<span class="reach"><i style="--share: ${Math.min(1, minutes / goal.move)}"></i></span>`)}${drink}${soonest}</div>`;
};
// 서버는 달력의 제목을 `[목표] [마감] 이름`으로 보낸다. 목표(`goal`)와 마감일인지(`due`), 이름(`name`)으로 나눈다.
const LABELS = /^(?:\[(?!마감\])([^\]]+)\] )?(\[마감\] )?/;
export const labeled = (title) => {
  const [front, goal = "", due] = LABELS.exec(title);
  return { goal, due: !!due, name: title.slice(front.length) };
};
// 할 일 한 줄. 마감일의 일은 시각 앞에 마감 스티커를 붙인다. 시각과 장소는 이름 아래에 쓰고 오른쪽에는 체크 표시만 둔다. 누르면 체크를 적거나 지운다. 매일 하는 일의 체크는 그날의 일일 노트에, 일정의 체크는 일정을 적은 문서에 claude-svr이 적는다.
// 고칠 수 있는 일(`schedules`에 있는 일)은 체크 표시를 눌러야 체크하고, 글씨를 누르면 일정 상자를 연다.
// 체크를 적을 수 없는 일정(`state`가 빈 일정)은 체크 표시를 두지 않는다. 하지 않은 일로 적힌 일은 "안 했어요"로 쓴다.
export const task = (data, kind, c) => {
  const { name, due } = labeled(c.title), label = [due && "마감", name].filter(Boolean).join(", ");
  const text = `<strong>${assetText(name)}</strong><small>${due ? '<i class="due">마감</i>' : ""}${join(c.time || "시각 미정", assetText(c.place || ""), c.state === "missed" && "안 했어요")}</small>`, on = c.state === "done" ? " on" : "";
  const tick = `role="checkbox" tabindex="0" aria-checked="${!!on}" data-check="${data[kind].indexOf(c)}" data-kind="${kind}"`;
  if (data.schedules?.some((one) => one.id === c.id)) return `<div class="asset-item task${on}"><button type="button" class="edit" data-edit="${c.id}">${text}</button>${c.state ? `<button type="button" class="tick" ${tick} aria-label="${assetText(label).replace(/"/g, "&quot;")}">${CHECK}</button>` : ""}</div>`;
  return c.state ? `<div class="asset-item task${on}" ${tick}><div>${text}</div>${CHECK}</div>` : `<div class="asset-item task still"><div>${text}</div></div>`;
};
// 하루의 할 일 목록(`list`). 목표가 없는 일을 먼저 쓰고, 목표가 같은 일은 그 아래에 목표 이름의 스티커 하나로 묶는다. 묶음 안의 순서는 받은 그대로다. `tail`은 줄마다 그 아래에 덧붙일 내용이다.
export const tasks = (data, kind, list, tail = () => "") => {
  const groups = new Map([["", []]]);
  list.forEach((c) => { const { goal } = labeled(c.title); groups.set(goal, [...(groups.get(goal) ?? []), c]); });
  return [...groups].filter(([, own]) => own.length).map(([goal, own]) => `${goal && `<p class="goal-tag">${assetText(goal)}</p>`}${rows(own.map((c) => task(data, kind, c) + tail(c)))}`).join("");
};
// 할 일의 체크(`ticked`)를 적거나 지운다. 서버가 처리한 뒤에도 그 줄이 남아 있으면 `redraw`로 다시 그린다.
export const tick = (ticked, data, send, redraw) => {
  if (ticked.classList.contains("busy")) return;
  feelPress();
  const { date, time, title, state } = data[ticked.dataset.kind][+ticked.dataset.check];
  ticked.classList.add("busy");
  ticked.closest(".task").classList.toggle("on", state !== "done");
  // 앞날의 할 일을 끝내면 서버가 오늘 한 일로 옮긴다.
  return send({ action: "check", date, time, title, done: state !== "done" }).then(() => {
    if (ticked.isConnected) redraw();
    if (state !== "done" && date > seoulToday() && !homeHeld().events.some((e) => e.date === date && e.time === time && e.title === title)) toast("오늘 한 일로 옮겼어요");
  });
};
// 홈의 달력에서 고른 날짜. 자산 상세 내역 화면에서 돌아온 홈은 이 날짜로 연다. 문서가 열려 있는 동안만 기억한다.
const seat = { day: "" };

// 홈 페이지(`page`)를 그리는 함수를 돌려준다. `home.ts`가 홈 값(`data`), 계좌 요약(`stock`)으로 이 함수를 부른다.
// `feed.act(body)`는 제안의 결정, 분류, 메모, 체크, 일정을 서버에 보내고, 처리했으면 `true`를, 아니면 이유를 돌려준다. 400번대는 결정할 제안이나 고칠 줄이 그사이 바뀐 경우다.
export function homePage(page, feed) {
  // 고른 상태. 날짜(`day`), 내 자산의 항목을 펼쳤는지(`open`)는 기기에 남기지 않는다. 금액 단위(`unit`)와 카드 사용액 빼기(`minus`)는 기기에 남긴다.
  const { unit, minus } = assetView(), view = { day: taken("day") ?? seat.day, open: false, unit, minus };
  let last = null, today = "", weeks = [], box = null, drawn = "";
  const send = sender(feed.act);
  const brief = briefs(page, HOME, () => briefing());

  // 걸리는 시간을 아는 일정(`leave`)의 나갈 시각과 걸리는 시간. 일정 줄 아래에 쓰고, 누르면 카카오맵의 길을 새 화면으로 연다. 나갈 날이 일정의 전날이면 "전날"을 붙인다.
  const going = ({ date, time, leave }) => (leave ? `<a class="leave" href="${assetText(leave.link).replace(/"/g, "&quot;")}" target="_blank" rel="noreferrer" data-begins="${date} ${time}">${leave.date < date ? "전날 " : ""}${leave.time}에 출발해요 (대중교통 ${hours(leave.minutes)})${CHEVRON}</a>` : "");
  // 일정이 시작하면 나갈 시각을 지운다. 홈을 보는 동안 1분마다 다시 가린다.
  const begun = () => page.querySelectorAll(".leave").forEach((node) => { if (node.dataset.begins <= seoul(new Date().toISOString()).slice(0, 16).replace("T", " ")) node.remove(); });
  beat(1, begun, () => true, life.signal)();
  // 고른 날짜의 날씨. 배경의 시간대가 바뀌도록 홈을 보는 동안 1분마다 다시 쓰고, 미니 앱을 떠나 있는 동안에는 배경의 움직임을 멈춘다.
  const skyView = () => {
    const node = page.querySelector(".home-day .weather");
    if (!node) return;
    weather(node, last.data.weather, view.day, today, seoul(new Date().toISOString()).slice(11, 16));
    node.querySelector(".sky").classList.toggle("still", document.hidden);
  };
  document.addEventListener("visibilitychange", skyView, { signal: life.signal });
  beat(1, skyView, () => true, life.signal)();
  // 사진은 칸이 화면에 보일 때 받는다.
  const watch = new IntersectionObserver((seen) => seen.filter((one) => one.isIntersecting).forEach(({ target }) => { watch.unobserve(target); develop(target); }));
  life.signal.addEventListener("abort", () => { watch.disconnect(); forget(); }, { once: true });
  const shots = (node) => node.querySelectorAll("[data-photo]").forEach((box) => watch.observe(box));
  // 고른 날짜의 메모. 제목 오른쪽의 연필 단추로 쓰고 고친다. 메모가 그대로면 다시 그리지 않아 받은 사진이 깜빡이지 않는다.
  const noteList = () => {
    const node = page.querySelector(".home-notes"), one = last.data.notes.find((note) => note.day === view.day), now = JSON.stringify([view.day, one]);
    if (node.now === now) return;
    node.now = now;
    node.innerHTML = `<div class="head"><mark>메모</mark><button type="button" class="write" aria-label="메모 ${one ? "고치기" : "쓰기"}">${PENCIL}</button></div>` + (one ? `${one.text && `<p>${assetText(one.text)}</p>`}${pictures(one.photos)}` : "");
    shots(node);
  };
  // 고른 날짜의 식사와 술. 라이프 페이지와 같은 줄을 시각 순서로 쓰고 그 아래에 사진을 둔다. 메모에서 가져온 사진은 메모에 보이므로 뺀다. 줄을 누르면 식사 상자를 연다. 기록이 없는 날에는 두지 않는다.
  const mealList = () => {
    const node = page.querySelector(".home-meals"), list = last.data.life.meals.list.filter((meal) => meal.day === view.day).sort((a, b) => (a.time || "99").localeCompare(b.time || "99")), now = JSON.stringify(list);
    if (node.now === now) return;
    node.now = now;
    node.innerHTML = list.length ? `<mark>식사와 술</mark>${rows(list.map((meal) => mealLine(meal) + pictures(meal.photos.filter((one) => !one.lent))))}` : "";
    shots(node);
  };
  // 고른 날짜의 제목, 날씨, 목록, 메모, 식사. 매일 하는 일의 체크리스트와 일정을 시각 순서로 쓴다. 시각을 모르는 일정은 맨 뒤에 둔다. 일정 제목 오른쪽의 더하기 단추로 새 일정을 적는다. 홈 값에 `schedules`가 없으면 더하기 단추를 두지 않는다.
  const dayView = () => {
    const { data } = last, day = view.day, node = page.querySelector(".home-day .list");
    const block = (name, kind, add = "") => {
      const list = data[kind].filter((item) => item.date === day).sort((a, b) => (a.time || "99").localeCompare(b.time || "99")), able = list.filter((c) => c.state);
      const head = `<mark>${join(name, able.length && `${able.filter((c) => c.state === "done").length}/${able.length}`).replace(" · ", " ")}</mark>`;
      return (add ? `<div class="head">${head}${add}</div>` : list.length ? head : "") + tasks(data, kind, list, going);
    };
    page.querySelector(".home-day h3").textContent = longDay(day);
    skyView();
    node.innerHTML = block("체크리스트", "checks") + block("일정", "events", data.schedules && `<button type="button" class="write" data-add aria-label="일정 더하기">${PLUS}</button>`) || '<div class="empty">할 일이 없어요</div>';
    begun();
    noteList();
    mealList();
  };
  // 거래 절. 고른 날짜의 거래와 그날의 거래 예정을 작은 제목으로 나눠 쓴다.
  const tradeList = () => {
    const { data } = last, { day } = view, { spend, income } = data.days[day] || {}, list = data.entries.filter((e) => e.date === day).sort(late), dues = data.upcoming.filter((u) => u.date === day);
    page.querySelector(".home-trades").innerHTML = `<p class="issue-asof">${join(longDay(day), spend && `지출 ${won(spend)}`, income && `수입 ${won(income)}`)}</p>`
      + `<mark>최근 거래</mark>${list.length ? rows(list.map((e) => entry(data, e, false))) : '<div class="empty">거래가 없어요</div>'}`
      + `<mark>거래 예정</mark>${dues.length ? rows(dues.map((u) => soon(data, u))) : '<div class="empty">예정된 거래가 없어요</div>'}`;
  };
  const daily = () => { dayView(); tradeList(); };
  // 오늘 브리핑. 달력 위에 둔다.
  const briefing = () => {
    const node = page.querySelector(".home-brief"), { briefing: one } = last.data;
    if (!node) return;
    node.innerHTML = brief(one && { name: "today", title: "오늘 브리핑", at: one.day, lead: one.lead,
      more: one.parts.length ? `<dl>${one.parts.map(({ name, lines }) => `<div><dt>${assetText(name)}</dt>${lines.map((line) => `<dd>${assetText(line)}</dd>`).join("")}</div>`).join("")}</dl>` : "" });
  };
  // 내 자산(`holding`)과 은행·카드 알림.
  const assets = () => {
    const { data, stock } = last, notices = data.notices.map((n) => card(NOTICE[n.kind]?.[0] || "orange", NOTICE[n.kind]?.[1] || "알림", since(n), n.text));
    page.querySelector(".home-assets").innerHTML = holding(data, stock, view) + (notices.length ? `<div class="notices">${notices.join("")}</div>` : "");
    if (stock) roll(page.querySelector(".asset-sum b:not(.veiled)"), `total-sum-${view.unit}`);
  };
  // 고른 날짜를 달력에 표시한다.
  const mark = () => {
    seat.day = view.day;
    page.querySelectorAll("[data-day]").forEach((cell) => cell.classList.toggle("on", cell.dataset.day === view.day));
    page.querySelector(".home-key .today").hidden = view.day === today;
  };
  // 주를 넘기면 이번 주에서는 오늘을, 다른 주에서는 보던 날짜와 같은 요일을 고른다. 고른 날짜가 이미 그 주에 있으면 그대로 둔다.
  const turn = (i) => {
    if (weekOf(view.day) !== weeks[i]) view.day = weekOf(today) === weeks[i] ? today : later(weeks[i], dayOf(view.day));
    mark();
    daily();
  };

  const fill = (given) => {
    last = given;
    const { data } = given, y = scroller.scrollTop, before = today;
    today = seoulToday();
    weeks = weeksOf(data, today);
    // 열어 둔 동안 날짜가 바뀌면 오늘을 보던 달력을 새 오늘로 옮긴다.
    if (view.day === before || !weeks.includes(weekOf(view.day))) view.day = today;
    const calendar = `<div class="home-brief"></div><div class="home-key"><p class="home-legend"><span><i class="plan"></i>일정</span><span><i class="due"></i>거래 예정</span></p><button type="button" class="today" hidden>오늘 보기</button><button type="button" class="period" aria-label="월 달력 열기">${CALENDAR}</button></div><div class="week">${[..."일월화수목금토"].map((d) => `<i>${d}</i>`).join("")}</div><div class="home-day"><h3></h3>${WEATHER}<div class="list"></div><div class="home-notes"></div><div class="home-meals"></div></div>`;
    const below = `${goalRows(data.goals)}<h2>라이프</h2><div class="home-life">${living(data.life, today)}</div><h2>거래</h2><div class="home-trades"></div><div class="home-assets"></div><button type="button" class="asset-trades">자산 상세 내역${CHEVRON}</button>`;
    // 달력은 주의 범위가 바뀔 때만 새로 만들고, 다시 그릴 때는 칸만 바꾼다. 그래서 1분마다 새 값을 받아도 넘기던 주가 끊기지 않는다.
    const span = `${weeks[0]} ${weeks.at(-1)} ${weekOf(today)}`, same = drawn === span && page.contains(box);
    if (same) {
      const day = page.querySelector(".home-day");
      while (day.nextSibling) day.nextSibling.remove();
      day.insertAdjacentHTML("afterend", below);
      box.querySelectorAll(".grid").forEach((node, i) => (node.innerHTML = cells(weeks[i], data, today)));
      turn(weeks.indexOf(weekOf(view.day)));
    } else page.innerHTML = calendar + below;
    drawn = span;
    briefing();
    assets();
    if (!same) box = slider(weeks.map((week) => [Object.assign(document.createElement("div"), { className: "grid", innerHTML: cells(week, data, today) })]), page.querySelector(".week"),
      { start: weeks.indexOf(weekOf(view.day)), change: turn, name: "home-weeks", feel: true, home: weeks.indexOf(weekOf(today)) });
    opened?.(data);
    if (!page.classList.contains("off") && scroller.scrollTop !== y) scroller.scrollTo(0, y);
  };

  page.addEventListener("click", (event) => {
    const hit = (selector) => event.target.closest(selector);
    if (hit(".asset-trades")) {
      feelPress();
      return descend({ ledger: view.day.slice(0, 7) });
    }
    if (hit(".tile")) {
      feelPress();
      return toLife();
    }
    if (hit(".home-key .period")) {
      feelPress();
      return descend({ month: view.day.slice(0, 7) });
    }
    const goal = hit("[data-goal]");
    if (goal) {
      feelPress();
      return toGoal(+goal.dataset.goal);
    }
    const day = hit("[data-day]");
    if (day) {
      feelSlide();
      view.day = day.dataset.day;
      mark();
      return daily();
    }
    if (hit(".home-key .today")) {
      feelPress();
      if (weekOf(view.day) !== weekOf(today)) return box.go(weeks.indexOf(weekOf(today)));
      view.day = today;
      mark();
      return daily();
    }
    const shot = hit("[data-photo]");
    if (shot) return shot.classList.contains("lost") ? develop(shot) : shot.firstElementChild.src && viewer(shot.firstElementChild);
    const meal = hit("[data-meal]");
    if (meal) {
      feelPress();
      return mealSheet(last.data.life.meals.list.find((one) => one.id === meal.dataset.meal), feed.act);
    }
    const edit = hit("[data-edit]");
    if (edit || hit("[data-add]")) {
      feelPress();
      return scheduleSheet(view.day, edit && last.data.schedules.find((one) => one.id === +edit.dataset.edit), feed.act);
    }
    if (hit(".write")) {
      feelPress();
      return noteSheet(view.day, last.data.notes.find((one) => one.day === view.day), feed.act);
    }
    const route = hit(".leave");
    if (route) {
      feelPress();
      // 텔레그램 안에서는 텔레그램이 기기의 브라우저로 연다. 텔레그램 밖에서는 브라우저가 새 탭으로 연다.
      if (!tg?.initData || !tg.openLink) return;
      event.preventDefault();
      return tg.openLink(route.href);
    }
    const total = hit(".asset-sum"), pick = hit("[data-unit]");
    if (total) return hush(total);
    if (pick || hit(".asset-head .check")) {
      if (pick?.dataset.unit === view.unit) return;
      feelSlide();
      if (pick) view.unit = pick.dataset.unit; else view.minus = !view.minus;
      return assetRemember({ unit: view.unit, minus: view.minus });
    }
    if (hit(".asset-more")) {
      feelPress();
      view.open = !view.open;
      return assets();
    }
    const ticked = hit("[data-check]");
    if (ticked) return tick(ticked, last.data, send, dayView);
    const row = hit("[data-entry]");
    if (row) {
      feelPress();
      return detailOf(last.data, last.data.entries[+row.dataset.entry], feed.act);
    }
  });
  // 금액 단위와 카드 사용액 빼기를 이 페이지나 투자 페이지에서 바꾸면 내 자산을 다시 쓴다.
  document.addEventListener(ASSET_LOOK, () => {
    const { unit, minus } = assetView();
    Object.assign(view, { unit, minus });
    if (last) assets();
  }, { signal: life.signal });
  return fill;
}

// 자산 상세 내역 화면의 그림 카드 세 장. 폭 `W`, 높이 `H`의 그림에서 위 `T`부터 아래 `B`까지, 왼쪽 `L`부터 오른쪽 `R`까지 선을 긋는다. 왼쪽에는 세로축 금액을 쓴다.
const W = 360, H = 200, T = 34, B = 170, L = 44, R = 350, GRAY = "#A7ABB0";
// 세로축. 자료의 범위(`low`~`high`)를 담는 둥근 눈금 셋 안팎을 옅은 선과 짧은 금액으로 쓰고, 값을 세로 자리로 바꾸는 함수를 돌려준다.
const scale = (svg, low, high) => {
  const rough = Math.max(high - low, high * .02, 1) / 3, unit = 10 ** Math.floor(Math.log10(rough)), step = [1, 2, 5, 10].find((n) => n * unit >= rough) * unit;
  const from = Math.floor(low / step) * step, to = Math.max(from + step, Math.ceil(high / step) * step), Y = (v) => B - (v - from) / (to - from) * (B - T);
  for (let v = from; v <= to + step / 2; v += step) {
    svg.append(shape("line", { x1: L, x2: R, y1: Y(v), y2: Y(v), stroke: "rgba(255, 255, 255, .07)" }), shape("text", { x: L - 6, y: Y(v) + 4, "text-anchor": "end", "font-size": 11, fill: DIMS }, v ? short(Math.round(v)) : "0"));
  }
  return Y;
};
const line = (svg, points, color) => svg.append(shape("path", { d: points.map(([x, y], i) => `${i ? "L" : "M"}${x} ${y}`).join(""), fill: "none", stroke: color, "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" }));
const spot = (svg, x, y, color) => svg.append(shape("circle", { cx: x, cy: y, r: 4, fill: color, stroke: "#171719", "stroke-width": 2 }));
const gap_text = (v, more, less) => (v ? `${won(Math.abs(v))} ${v > 0 ? more : less}` : "같음");
// 상태 글씨. 앞 달보다 늘었으면 빨간색, 줄었으면 파란색으로 쓴다.
const tint = (box, v) => ["up", "down"].forEach((name, i) => box.querySelector(".state").classList.toggle(name, i ? v < 0 : v > 0));

// 그림이 다루는 기간(`scope`). `kind`는 달 전체(`month`), 날짜 하나(`day`), 고른 기간(`range`)이고, `from`부터 `to`까지다.
// 가로축의 날짜. 달은 1·10·20·30일을, 고른 기간은 처음과 끝, 그 사이를 셋으로 나눈 날짜를 쓴다. `X(n)`은 첫날에서 `n`일 뒤의 가로 자리다.
const dates = (svg, { kind, from, to }, X) => {
  const far = apart(from, to), ticks = kind === "range" ? [...new Set([0, 1, 2, 3].map((n) => Math.round(far * n / 3)))] : [0, 9, 19, 29];
  ticks.forEach((n) => svg.append(shape("text", { x: X(n), y: H - 8, "text-anchor": "middle", "font-size": 11, fill: DIMS }, kind === "range" ? assetDay(later(from, n)) : `${n + 1}일`)));
};

// 항목별 지출 카드. 기간의 지출(`list`)을 항목마다 더해 세로 막대 하나를 금액이 큰 순서로 왼쪽부터 세우고, 폭을 넘는 항목은 옆으로 밀어 본다. 막대를 누르면 거래를 그 항목으로 거르고, 다시 누르면 거르지 않는다.
const kindCard = (entries, view) => {
  const { box, svg, head } = gaugeCard("", W, H, "ledger-kinds"), spend = sum(entries, (e) => e.amount);
  const list = [...new Set(entries.map((e) => e.category))].map((name) => { const own = entries.filter((e) => e.category === name); return { name, count: own.length, amount: sum(own, (e) => e.amount) }; }).sort((a, b) => b.amount - a.amount);
  const picked = list.find((c) => c.name === view.category), high = Math.max(1, ...list.map((c) => c.amount));
  head(picked ? `${picked.name} ${picked.count}건 · ${(spend > 0 ? Math.max(0, picked.amount) / spend * 100 : 0).toFixed(1)}%` : "", won(picked ? picked.amount : spend), "막대를 누르면 그 항목의 거래만 모아 봐요");
  const bars = Object.assign(document.createElement("div"), { className: `bars${picked ? " picked" : ""}` });
  bars.innerHTML = list.map((c) => `<button type="button" class="${c === picked ? "on" : ""}" data-kind-name="${assetText(c.name).replaceAll('"', "&quot;")}" aria-pressed="${c === picked}" aria-label="${assetText(c.name).replaceAll('"', "&quot;")} ${won(c.amount)}">`
    + `<span class="column"><small>${c.amount < 0 ? "−" : ""}${short(Math.abs(c.amount))}</small><i style="--share: ${Math.max(0, c.amount) / high}"></i></span><span class="label">${assetText(c.name)}</span></button>`).join("") || '<div class="empty">지출이 없어요</div>';
  bars.addEventListener("scroll", () => { view.left = bars.scrollLeft; }, { passive: true });
  svg.replaceWith(bars);
  return box;
};
// 지난달 비교 카드. 1일부터 더해 온 지출을 고른 달은 지수색 선, 앞 달은 회색 선으로 긋고, 이번 달은 오늘까지만 긋는다. 날짜 하나를 고르면 그 달의 선에서 그날까지를 견준다.
// 기간을 고르면 첫날부터 더해 온 지출을 바로 앞의 같은 길이와 견준다. 그림을 누르면 그날까지의 지출을 견준다. 첫 거래가 있는 달보다 앞은 견주지 않는다.
const paceCard = (data, scope, today) => {
  const { box, svg, head } = gaugeCard("", W, H, "ledger-pace"), long = scope.kind === "range", month = scope.from.slice(0, 7), past = before(month);
  const start = long ? scope.from : `${month}-01`, size = long ? apart(start, scope.to) + 1 : month === today.slice(0, 7) ? +today.slice(8) : daysIn(month);
  const prior = long ? later(start, -size) : `${past}-01`, [name, than] = long ? ["고른 기간", `앞 ${size}일`] : [`${+month.slice(5)}월`, `${+past.slice(5)}월`];
  const pile = (from, count) => { let total = 0; return Array.from({ length: count }, (_, i) => (total += data.days[later(from, i)]?.spend || 0)); };
  const now = pile(start, size), old = prior.slice(0, 7) >= Object.keys(data.months).sort()[0] ? pile(prior, long ? size : daysIn(past)) : [];
  const X = (i) => L + 4 + i / (long ? size - 1 : 30) * (R - L - 8), xs = now.map((_, i) => X(i));
  const paint = (at) => {
    svg.replaceChildren();
    const Y = scale(svg, 0, Math.max(...now, ...old, 1)), then = old[Math.min(at, old.length - 1)], ink = indexInk(W);
    dates(svg, scope, X);
    svg.append(shape("line", { x1: X(at), x2: X(at), y1: T, y2: B, stroke: "rgba(255, 255, 255, .22)" }));
    if (old.length) line(svg, old.map((v, i) => [X(i), Y(v)]), GRAY);
    line(svg, now.map((v, i) => [xs[i], Y(v)]), ink);
    if (old.length) spot(svg, X(Math.min(at, old.length - 1)), Y(then), GRAY);
    spot(svg, xs[at], Y(now[at]), "var(--index)");
    legend(svg, [[name, "var(--index)", "box"], ...(old.length ? [[than, GRAY, "box"]] : [])], R);
    head(old.length ? `${than}보다 ${gap_text(now[at] - then, "더 씀", "덜 씀")}` : "", won(now[at]), `${long ? `${assetDay(start)}~${assetDay(later(start, at))}` : `${name} 1일~${at + 1}일`} 지출`);
    tint(box, old.length ? now[at] - then : 0);
  };
  paint(scope.kind === "day" ? apart(start, scope.to) : size - 1);
  onTap(svg, (x) => { feelSlide(); paint(nearest(xs, x)); });
  return box;
};
// 총자산 변화 카드. 총자산(은행 잔고와 증권 총액, 카드 사용액을 빼기 전)을 지수색 선으로, 그 가운데 현금과 대기자금(SGOV)을 뺀 투자자산을 회색 선으로 잇는다. 은행 기록이 없는 때는 투자자산만 그린다.
// 달 전체를 보면 달마다 마지막으로 적은 값을 잇고 앞 달과 견준다. 날짜 하나를 고르면 그 달의 날마다 적은 값을 이어 바로 앞 기록과 견주고, 기간을 고르면 기간의 날마다 적은 값을 이어 기간의 첫 기록과 견준다.
// 이번 달과 오늘은 받아 둔 계좌 요약이 있으면 지금 값으로 바꾼다. 기간의 첫날에 기록이 없으면 `REST`일 안의 앞 기록을 쓴다. 휴장일에는 증권 값이 바뀌지 않기 때문이다.
const REST = 4;
const wealthCard = (data, scope, today, stock) => {
  const { box, svg, head } = gaugeCard("", W, H, "ledger-wealth"), monthly = scope.kind === "month", key = monthly ? "month" : "date", current = monthly ? today.slice(0, 7) : today;
  const list = (monthly ? data.wealth : data.worth).filter((m) => !stock?.items || m[key] !== current).map((m) => ({ at: m[key], whole: m.bank == null ? null : m.invest + m.bank, stocks: m.stocks }));
  if (stock?.items) list.push({ at: current, whole: Math.round(assetWhole(data, stock)), stocks: Math.round(sum(stock.items.filter((it) => it.sector !== "sgov"), (it) => it.value * (it.currency === "USD" ? stock.rate : 1))) });
  let xs, X;
  if (monthly) {
    const gap = Math.min(64, (R - L - 32) / Math.max(1, list.length - 1));
    xs = list.map((_, i) => R - 16 - (list.length - 1 - i) * gap);
  } else {
    const month = scope.from.slice(0, 7), [from, to] = scope.kind === "range" ? [scope.from, scope.to] : [`${month}-01`, `${month}-${daysIn(month)}`];
    const lead = list.findLast((m) => m.at < from), inside = list.filter((m) => m.at >= from && m.at <= to);
    if (lead && inside[0]?.at !== from && apart(lead.at, from) <= REST) inside.unshift({ ...lead, at: from });
    list.splice(0, list.length, ...inside);
    X = (n) => L + 4 + n / (scope.kind === "range" ? apart(from, to) : 30) * (R - L - 8);
    xs = list.map((m) => X(apart(from, m.at)));
  }
  if (!list.length) { head("", "기록 없음", "이 기간에 적은 총자산이 없어요"); return box; }
  const named = (at) => (monthly ? `${+at.slice(5)}월` : assetDay(at));
  const paint = (at) => {
    svg.replaceChildren();
    const amounts = list.flatMap((m) => [m.stocks, m.whole ?? m.stocks]), Y = scale(svg, Math.min(...amounts), Math.max(...amounts)), one = list[at], last = scope.kind === "range" ? at > 0 && list[0] : list[at - 1];
    svg.append(shape("line", { x1: xs[at], x2: xs[at], y1: T, y2: B, stroke: "rgba(255, 255, 255, .22)" }));
    [["stocks", GRAY, GRAY], ["whole", indexInk(W), "var(--index)"]].forEach(([name, ink, color]) => {
      const points = list.flatMap((m, i) => (m[name] == null ? [] : [[xs[i], Y(m[name]), i]]));
      if (points.length > 1) line(svg, points, ink);
      points.forEach(([x, y, i]) => { if (i === at || list.length < 13) spot(svg, x, y, color); });
    });
    const every = Math.ceil(list.length / 8);
    if (monthly) list.forEach((m, i) => { if ((list.length - 1 - i) % every === 0) svg.append(shape("text", { x: xs[i], y: H - 8, "text-anchor": "middle", "font-size": 11, fill: DIMS }, named(m.at))); });
    else dates(svg, scope, X);
    legend(svg, [["총자산", "var(--index)", "dot"], ["투자자산(현금 제외)", GRAY, "dot"]], R);
    const shown = one.whole == null ? "stocks" : "whole", change = !last || last[shown] == null ? 0 : one[shown] - last[shown];
    head(change ? `${named(last.at)}보다 ${gap_text(change, "늘어남", "줄어듦")}` : "", won(one[shown]), join(one.at === current && stock?.items ? "지금" : named(one.at) + (monthly ? " 말" : ""), one.whole == null ? "은행 기록이 없어 투자자산만" : `투자자산 ${won(one.stocks)}`));
    tint(box, change);
  };
  const seen = monthly ? list.findIndex((m) => m.at === scope.from.slice(0, 7)) : list.findLastIndex((m) => m.at <= scope.to);
  paint(seen < 0 ? list.length - 1 : seen);
  onTap(svg, (x) => { feelSlide(); paint(nearest(xs, x)); });
  return box;
};

// 홈의 내 자산 절. 총자산을 큰 값으로 쓰고, 그 아래 자세히 보기 단추를 누르면 총자산을 이루는 항목마다 합계와 세부 이름, 세부 금액을 펼친다. 은행과 카드 값은 홈 값(`data`)에서, 증권 값은 계좌 요약(`stock`)에서 읽는다.
// 총자산은 은행 잔고, 증권 평가액, 증권 현금의 합이다. 카드 사용액은 출금될 때까지 은행 잔고에 남아 있으므로, 카드 사용액 빼기 단추를 켜면(`view.minus`) 총자산에서 뺀다.
// 증권 평가액은 지수마다 나누고, 대기자금(SGOV)은 증권 현금에 넣는다. 금액은 제목 오른쪽 단위 단추로 고른 단위(`view.unit`)로 쓰고, 다른 통화 금액은 요약을 만든 시각의 환율로 바꾼다.
// 계좌 요약이 없으면 합계 자리에 그 사실을 쓰고, 은행과 카드 항목만 원화로 둔다.
const holding = (data, stock, view) => {
  const unit = stock ? view.unit : "KRW", into = (v, currency) => (currency === unit ? v : unit === "KRW" ? v * stock.rate : v / stock.rate);
  const money = (v) => `${v < 0 ? "−" : ""}${assetMoney(v, unit)}`, total = (lines) => sum(lines, ([, v]) => v);
  const part = (name, lines, off) => `<div class="asset-part${off ? " off" : ""}"><strong><span>${name}</span><span>${money(total(lines))}</span></strong>`
    + lines.map(([label, v]) => `<small><span>${assetText(label)}</span><span>${money(v)}</span></small>`).join("") + "</div>";
  const bank = data.accounts.map((a) => [a.name, into(a.balance, "KRW")]), owed = data.cards.filter((c) => c.detail).map((c) => [c.name, into(c.unpaid, "KRW")]);
  let figure = `<b class="none">${stock === null ? "합계 없음" : "합계 계산 중"}</b><span class="share">${stock === null ? "증권 값을 받지 못해 은행 값만 보여요" : "증권 값을 불러오고 있어요"}</span>`, tools = "", held = "";
  if (stock) {
    const worth = (list) => sum(list, (it) => into(it.value, it.currency)), of = (sector) => worth(stock.items.filter((it) => it.sector === sector));
    const shares = Object.entries(INDEX_NAME).map(([sector, name]) => [name, of(sector)]), stray = stock.items.filter((it) => it.sector !== "sgov" && !INDEX_NAME[it.sector]);
    if (stray.length) shares.push([stray.length > 1 ? "그 외" : stray[0].name, worth(stray)]);
    const cash = [["현금", into(stock.accounts.KRW?.cash || 0, "KRW")], ["달러", into(stock.accounts.USD?.cash || 0, "USD")], ["SGOV", of("sgov")]];
    figure = `<b>${money(total(bank) + total(shares) + total(cash) - (view.minus ? total(owed) : 0))}</b>`;
    tools = `<span class="tools"><button type="button" class="check${view.minus ? " on" : ""}" aria-pressed="${view.minus}">${CHECK}<span>카드 사용액 빼기</span></button>${assetUnits(unit)}</span>`;
    held = part("증권 평가액", shares) + part("증권 현금", cash);
  }
  return `<h2 class="asset-head">내 자산${tools}</h2>${assetSum("home", figure)}`
    + `<button type="button" class="asset-more" aria-expanded="${view.open}">${view.open ? "접기" : "자세히 보기"}${CARET}</button><div class="asset-parts"${view.open ? "" : " hidden"}>${part("은행 잔고", bank)}${part("출금 전 카드 사용액", owed, stock && view.minus)}${held}</div>`;
};

// 최근 것부터 놓는다. 시각(`at`)을 모르는 것은 맨 뒤다.
const latest = (list) => list.sort((a, b) => (Date.parse(b.at) || 0) - (Date.parse(a.at) || 0));
// 알림 목록. 두 지수의 주문 요청과 게이트 상태, 서버의 알림을 최근 것부터 함께 놓는다. 급한 정도는 제목 앞 신호등 색으로 쓴다. 답을 기다리는 물음은 주황색이다.
// `view`는 누르면 여는 화면의 주소 값이다. 비어 있으면 홈을 연다.
const alerts = (data, stock) => {
  const asks = Object.keys(INDEX_NAME).flatMap((index) => (stock ? askList(stock, index) : [])).filter((c, i, list) => list.findIndex(({ ask }) => ask === c.ask) === i)
    .map((c) => ({ ...c, id: c.ask, read: wasRead(c.ask), foot: since(c) + (c.both ? Object.keys(INDEX_NAME) : [c.index]).map((index) => `<span class="ticker">${INDEX_NAME[index]}</span>`).join("") }));
  return latest([...asks, ...data.alarms.map((one) => ({ ...one, name: assetText(one.title), color: one.open ? "orange" : one.kind === "money" ? "red" : "", foot: since(one) }))]);
};
// 물음 말고 사용자가 답할 일정 제안과 확인할 거래의 번호. 물음의 알림은 서버가 따로 낸다. 서버가 살펴보는 중인 거래는 뺀다.
const offered = ({ plans, reviews }) => [...plans, ...reviews.filter((one) => one.ready)].map(({ id }) => `offer:${id}`);
// 읽지 않은 알림이나 아직 보지 않은 제안이 있으면 알림 단추에, 읽지 않은 대화의 말이 있으면 대화 목록 단추에 점을 붙인다.
export const ring = (data, stock) => {
  mark("alert-bell", alerts(data, stock).some((one) => !one.read) || offered(data).some((id) => !wasRead(id)));
  mark("chat-menu", data.unread > 0);
};
// 알림 화면의 알림 탭(`page`)을 그리는 함수를 돌려준다. 목록을 보이면 모두 읽은 것으로 적고, 이 화면을 열기 전에 읽은 알림만 흐리게 쓴다(`fresh`).
// 주문 요청과 게이트를 누르면 그 지수의 거래 내역 화면을, 물음의 알림을 누르면 제안 탭(`offers`)을, 다른 알림을 누르면 알림에 적힌 화면을 연다.
export function alertsPage(page, feed, offers) {
  const fresh = new Set();
  page.addEventListener("click", (event) => {
    const one = event.target.closest(".pick");
    if (!one) return;
    feelPress();
    if (one.dataset.index) visit(key, { trades: one.dataset.index }); else if (one.dataset.kind === "ask") offers(); else follow(one.dataset.view);
  });
  return ({ data, stock }) => {
    const list = alerts(data, stock), unread = list.filter((one) => !one.read && !fresh.has(one.id));
    unread.forEach(({ id }) => fresh.add(id));
    const rows = list.map(({ id, index, kind, view, color, name, text, foot }) => `<div class="pick${fresh.has(id) ? "" : " read"}" role="button" tabindex="0" ${index ? `data-index="${index}"` : `data-kind="${kind}" data-view="${view}"`}>`
      + `<div class="text"><h3>${color && `<i class="lamp ${color}"></i>`}${name}</h3><p>${assetText(text)}</p><div class="age">${foot}</div></div></div>`);
    const wait = stock ? "" : `<p class="issue-asof">${stock === null ? "투자 알림을 받지 못했어요" : "투자 알림을 불러오고 있어요"}</p>`;
    page.innerHTML = `${wait}${rows.length ? `<div class="issue-list">${rows.join("")}</div>` : stock ? '<div class="empty">새 알림이 없어요</div>' : ""}`;
    const [asks, told] = [unread.filter((one) => one.ask), unread.filter((one) => !one.ask)];
    read(...asks.map(({ id }) => id));
    if (told.length) feed.act({ action: "alarm", ids: told.map(({ id }) => id) });
  };
}

// 알림 화면의 제안 탭(`page`)을 그리는 함수를 돌려준다. 사용자가 답할 일을 모두 이 탭에 둔다. 답할 일의 수를 `tell(수)`로 알리고, 보인 제안은 기기에 번호만 본 것으로 적는다.
export function offersPage(page, feed, tell) {
  let last = null, drawn = "", count = STEP;
  const send = sender(feed.act);
  const DECIDE = '<div class="act"><button type="button" data-decision="reject">거절</button><button type="button" data-decision="approve">승인</button></div>';
  // 카드는 물음, 메시지에서 찾은 일정 제안, 확인할 거래이고, 만든 시각이 최근인 것부터 놓는다. 확인할 거래의 카드는 가장 최근 거래의 시각을 따른다. 물음은 고를 답을 단추로 두고, 고를 답이 없으면 글을 적는 칸을 둔다.
  // 일정 제안은 승인하면 일정에 적고, 거절하면 다시 묻지 않는다. 확인할 거래는 정기 항목 제안과 분류하지 못한 거래의 묶음마다 한 줄을 두고, 서버가 짐작한 내용을 이름 아래에 쓴다. 누르면 거래 상자를 연다.
  // 카드가 그대로면 다시 그리지 않아 적고 있던 글이 남는다.
  const mine = (id, name) => `"trade gate" data-${name}="${assetText(id)}"`;
  const reviewCard = () => {
    const { data } = last, list = data.reviews;
    return card("orange", "거래 확인", `${list.length}건`, "", rows(list.slice(0, count).map((one, i) => {
      const total = one.regular ? one.regular.amount : sum(data.entries.filter((e) => one.entries.includes(e.id)), (e) => e.amount);
      const badge = one.regular ? `<span class="badge">${one.regular.before ? "정기 변경" : "정기 제안"}</span>` : "", said = data.memos.find((m) => m.target === one.id && m.state === "reading");
      return assetRow(assetText(one.name) + badge, said ? "메모를 읽고 있어요" : one.ready ? assetText(one.guess || "무슨 돈인지 알려 주세요") : "살펴보고 있어요", plus(total, one.kind), one.regular ? assetText(one.regular.rule) : `${one.entries.length}건`)
        .replace('"asset-item"', `"asset-item" role="button" tabindex="0" data-review="${i}"`);
    })) + more(list, "reviews", count)).replace('<p class="why"></p>', "");
  };
  const draw = () => {
    const { questions, plans, reviews } = last.data;
    latest(reviews);
    const list = latest([...questions.map((q) => ({ at: q.at, html: card("orange", ASKED[q.kind], [slashDay(q.date), q.time].filter(Boolean).join(" "), q.text, q.choices.length
      ? `<div class="act picks">${q.choices.map((choice) => `<button type="button" data-choice>${assetText(choice)}</button>`).join("")}</div>`
      : `<form class="act reply"><input maxlength="${ANSWER}" ${PLAIN} enterkeyhint="send" aria-label="${ASKED[q.kind]}" placeholder="${q.kind === "stay" ? "장소 이름" : "답"}"><button>보내기</button></form>`).replace('"trade gate"', mine(q.id, "ask")) })),
    ...plans.map((p) => ({ at: p.at, html: card("orange", "일정 제안", ...planWords(p), DECIDE).replace('"trade gate"', mine(p.id, "plan")) })), ...(reviews.length ? [{ at: reviews[0].at, html: reviewCard() }] : [])]);
    const html = list.map((one) => one.html).join("") || '<div class="empty">답할 제안이 없어요</div>', now = JSON.stringify([html, reviews.map((one) => one.id)]);
    if (drawn === now) return;
    drawn = now;
    page.innerHTML = html;
  };
  // 카드의 답을 보낸다. 답을 받을 때까지 그 카드의 단추를 누를 수 없게 한다.
  const settle = (from, body) => {
    const parts = from.closest(".act").querySelectorAll("button, input");
    parts.forEach((part) => (part.disabled = true));
    send(body).then(() => parts.forEach((part) => (part.disabled = false)));
  };
  page.addEventListener("click", (event) => {
    const hit = (selector) => event.target.closest(selector);
    if (hit("[data-more]")) {
      feelPress();
      count += STEP;
      return draw();
    }
    const review = hit("[data-review]");
    if (review) {
      feelPress();
      const { id, group, entries } = last.data.reviews[+review.dataset.review];
      return detail(last.data, { id, group, ids: entries }, feed.act);
    }
    const decide = hit("[data-decision]");
    if (decide) {
      feelPress();
      return settle(decide, { action: "plan", id: decide.closest("[data-plan]").dataset.plan, decision: decide.dataset.decision });
    }
    const choice = hit("[data-choice]");
    if (choice) {
      feelPress();
      settle(choice, { action: "answer", id: choice.closest("[data-ask]").dataset.ask, choice: choice.textContent });
    }
  });
  page.addEventListener("submit", (event) => {
    event.preventDefault();
    const field = event.target.querySelector("input"), choice = field.value.trim();
    if (!choice) return;
    feelPress();
    field.blur();
    settle(field, { action: "answer", id: field.closest("[data-ask]").dataset.ask, choice });
  });
  return (given) => {
    last = given;
    const { data } = given, { questions, plans, reviews } = data, fresh = offered(data).filter((id) => !wasRead(id));
    draw();
    opened?.(data);
    tell(questions.length + plans.length + reviews.length);
    if (fresh.length) read(...fresh);
  };
}

// 자산 상세 내역 화면(`page`)을 그리는 함수를 돌려준다. `ledger.ts`가 홈 값(`data`), 계좌 요약(`stock`)으로 이 함수를 부른다. `month`는 처음 보일 달이다. `feed`는 `homePage`와 같다.
// 맨 위에 고른 기간의 이름과 달력 단추를 두고, 그 아래에 기간의 합계, 탭으로 넘기는 그림 카드 세 장, 거래를 둔다. 기간은 처음에는 그 달 전체이고, 달력 단추를 누르면 거래 내역 화면과 같은 달력 상자(`dateSheet`)에서
// 하루나 기간, 보고 있는 달 전체를 고른다. 기간과 관계없이 같은 정기 지출 항목 절이 그 뒤를 잇는다.
export function ledgerPage(page, feed, month) {
  // 고른 기간의 첫 날짜(`from`)와 끝 날짜(`to`). 달 전체는 그 달의 1일부터 말일까지다. 거래를 거르는 항목(`category`), 보이는 거래 수(`count`), 막대 그림을 옆으로 민 거리(`left`)는 기간을 바꾸면 처음으로 돌린다.
  // 보고 있는 그림 카드(`card`)와 펼친 정기 지출 항목의 주기(`cycles`)는 그대로 둔다. 모두 기기에 남기지 않아 화면을 열 때마다 처음 상태로 연다.
  const whole = (name) => ({ from: `${name}-01`, to: `${name}-${daysIn(name)}` });
  const FRESH = { category: null, count: STEP, left: 0 }, view = { ...whole(month), card: 0, cycles: [], ...FRESH };
  let last = null, today = "";
  const kindOf = (from, to) => (from === to ? "day" : from.slice(8) === "01" && to === whole(from.slice(0, 7)).to ? "month" : "range");
  // 올해가 아닌 기간에는 해를 함께 쓴다.
  const nameOf = (from, to) => (from.slice(0, 4) === today.slice(0, 4) ? "" : `${from.slice(0, 4)}년 `) + { month: `${+from.slice(5, 7)}월 전체`, day: longDay(from), range: `${stretch(from, to)} · ${apart(from, to) + 1}일` }[kindOf(from, to)];
  // 이번 달 전체는 1일부터 오늘까지로 고른다.
  const upTo = (to) => (to > today ? today : to), full = (from, to) => (from.slice(8) === "01" && to === upTo(whole(from.slice(0, 7)).to) ? whole(from.slice(0, 7)).to : to);
  // 고른 기간의 합계, 그림, 거래.
  const body = () => {
    const { data, stock } = last, y = scroller.scrollTop, { from, to } = view, span = { kind: kindOf(from, to), from, to }, own = data.entries.filter((e) => e.date >= from && e.date <= to), spent = own.filter((e) => e.kind === "spend");
    const list = (view.category ? spent.filter((e) => e.category === view.category) : [...own]).sort(late);
    page.innerHTML = `<h3>${nameOf(from, to)}<button type="button" class="period" aria-label="기간 바꾸기">${CALENDAR}</button></h3><p class="home-total">${totals(daysFrom(data, from, to))}</p>`
      + `<h2 class="asset-tabs"></h2>`
      + `<h2>거래</h2><div class="home-entries">${list.length ? `<p class="issue-asof">${view.category ? `${assetText(view.category)} ${list.length}건만 보여줘요` : "누르면 분류를 바꾸거나 메모를 적어요"}</p>`
        + rows(list.slice(0, view.count).map((e) => entry(data, e))) + more(list, "count", view.count) : '<div class="empty">거래가 없어요</div>'}</div>`
      + `<h2>정기 지출 항목</h2><div class="home-regulars">${regulars(data, view.cycles)}</div>`;
    const cards = [["항목별 지출", kindCard(spent, view)], [span.kind === "range" ? "앞 기간 비교" : "지난달 비교", paceCard(data, span, today)], ["총자산 변화", wealthCard(data, span, today, stock)]];
    const head = page.querySelector("h2.asset-tabs"), tab = tabLine(head, cards.map(([label]) => label), (i) => charts.go(i)), { left } = view;
    let shown = false;
    const charts = slider(cards.map(([, node]) => [node]), head, { start: view.card, change: (i) => { tab(i, shown); shown = true; view.card = i; }, name: "home-charts", feel: true });
    charts.querySelector(".bars").scrollLeft = left;
    if (scroller.scrollTop !== y) scroller.scrollTo(0, y);
  };
  // 달력 상자는 첫 거래가 있는 달부터 이번 달까지를 보인다. 고른 기간이 끝나는 달을 주소에 적어, 새로 고쳐도 그 달을 연다.
  const calendar = () => {
    const first = Object.keys(last.data.months).sort()[0] || today;
    dateSheet({ title: "조회 기간", first, start: view.from, end: upTo(view.to), one: true,
      hint: ({ start, end }) => (end ? nameOf(start, full(start, end)) : `${longDay(start)} · 끝 날짜를 누르면 기간`),
      resets: [["한 달 전체", (name) => ({ start: whole(name).from, end: upTo(whole(name).to) })]],
      done: ({ start, end }) => {
        Object.assign(view, FRESH, { from: start, to: full(start, end) });
        body();
        const params = new URLSearchParams(location.search);
        params.set("ledger", view.to.slice(0, 7));
        history.replaceState(history.state, "", `?${params}`);
      } }, life.signal);
  };
  const fill = (given) => {
    last = given;
    today = seoulToday();
    if (view.from > today || view.to.slice(0, 7) < (Object.keys(given.data.months).sort()[0] || today).slice(0, 7)) Object.assign(view, whole(today.slice(0, 7)));
    body();
    opened?.(given.data);
  };
  page.addEventListener("click", (event) => {
    const hit = (selector) => event.target.closest(selector), kind = hit("[data-kind-name]"), row = hit("[data-entry]");
    const cycle = hit("[data-cycle]")?.dataset.cycle;
    if (cycle) {
      feelPress();
      view.cycles = view.cycles.includes(cycle) ? view.cycles.filter((name) => name !== cycle) : [...view.cycles, cycle];
      return body();
    }
    if (hit(".period")) {
      feelPress();
      return calendar();
    }
    if (kind) {
      feelSlide();
      Object.assign(view, { category: view.category === kind.dataset.kindName ? null : kind.dataset.kindName, count: STEP });
      return body();
    }
    if (hit("[data-more]")) {
      feelPress();
      view.count += STEP;
      return body();
    }
    if (!row) return;
    feelPress();
    detailOf(last.data, last.data.entries[+row.dataset.entry], feed.act);
  });
  return fill;
}

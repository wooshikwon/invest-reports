// @ts-nocheck
import "./home-view.css";
import { CARET, CHEVRON, askCards, askStrip, assetDay, assetMoney, assetRow, assetShares, assetText, hideAsk, onHide } from "./asset-view";
import { INDEX_NAME } from "../shared/chrome";
import { weekday } from "../shared/format";
import { keep, kept } from "../shared/keep";
import { slider, toast } from "../shared/motion";
import { roll } from "../shared/roll";
import { descend, key, life, visit } from "../shared/route";
import { feelPress, feelSlide } from "../shared/telegram";
// 홈 조각. 홈의 글씨와 그림은 모두 이 파일에 있고, 공개 화면(`home.ts`)은 Worker가 홈 값을 건넨 뒤에만 이 파일을 `import()`로 불러온다.
// 빌드는 이 파일과 `home-view.css`를 `assets/home-view-*.js`·`assets/home-view-*.css`로 따로 낸다. 금액·날짜 글씨와 종목 줄은 투자 조각(`asset-view.ts`)의 것을 쓴다.
// 홈 값의 뜻(거래, 분류, 잔고, 카드 미결제액, 지출 예정)은 claude-svr의 home-agent가 정하고, 이 파일은 총자산 합과 카드 사용액 빼기만 계산한다.
// 홈 페이지(`homePage`)는 오늘과 고른 날짜까지만 보이고, 달마다의 지출 예정, 항목별 지출, 사용 내역은 월별 내역 화면(`ledgerPage`)이 보인다.
const won = (v) => `${v < 0 ? "−" : ""}${assetMoney(v, "KRW")}`;
// 날짜 칸의 짧은 금액. 만 원부터는 만 단위, 억 원부터는 억 단위로 쓰고, 백만 원 미만과 억 단위는 소수 첫째 자리까지 쓰며 그 아래는 버린다.
const brief = (v) => v < 1e4 ? v.toLocaleString("ko-KR") : v < 1e6 ? `${Math.floor(v / 1e3) / 10}만` : v < 1e8 ? `${Math.floor(v / 1e4).toLocaleString("ko-KR")}만` : `${Math.floor(v / 1e7) / 10}억`;
// 시각의 서울 날짜와 시각을 "12.30 17:09 기준"으로 쓴다.
const seoul = (time) => new Date(Date.parse(time) + 9 * 36e5).toISOString();
const asOf = (time) => time ? `${assetDay(seoul(time).slice(0, 10))} ${seoul(time).slice(11, 16)} 기준` : "";
const longDay = (day) => `${+day.slice(5, 7)}월 ${+day.slice(8, 10)}일 (${weekday(day)})`;
const monthName = (month) => `${+month.slice(0, 4)}년 ${+month.slice(5)}월`;
const join = (...words) => words.filter(Boolean).join(" · ");
const sum = (list, value) => list.reduce((total, item) => total + value(item), 0);
const rows = (list) => `<div class="rows">${list.join("")}</div>`;
const CHECK = '<svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6.6"/><path d="M5.2 8.2l1.9 1.9 3.7-3.9"/></svg>';
// 카드 사용액 빼기 단추를 켰는지는 기기의 `home-minus`에 남긴다(`keep.ts`). 처음에는 꺼져 있다.
const MINUS = "home-minus";
// 지출·수입 합계에 들어가지 않는 거래의 이름.
const ASIDE = { transfer: "본인 이체", settlement: "카드 대금" };
// 분류하지 못한 지출과 수입의 분류 이름. 이 분류는 이름 옆 배지로 쓴다.
const UNSORTED = "확인 필요";
// 서버가 상대 이름을 읽지 못한 알림의 이름. 이름으로 분류할 수 없어 분류할 거래에서 빼고, 줄을 눌러도 분류를 고르지 않는다. 금액도 읽지 못했으면 0원이다.
const UNREAD = "읽지 못한 알림";
// 은행·카드 알림의 종류마다 신호등 색과 제목. 홈에서는 투자 알림과 한 줄로 넘기는 묶음에 두고, 월별 내역 화면에서는 거래 내역 화면의 집행 신호등 카드와 같은 모양으로 문장을 모두 보인다.
const NOTICE = { unpaid: ["red", "카드 대금 미납"], short: ["red", "잔고 부족"], stale: ["orange", "오래된 값"] };
const card = (color, name, side, text, more = "") => `<div class="trade gate"><div class="top ask"><span><i class="lamp ${color}"></i><b>${name}</b></span><span class="day">${side}</span></div>`
  + `<p class="why">${assetText(text)}</p>${more}</div>`;
// 사용 내역, 제안(일정, 정기 항목), 분류할 거래의 이름은 앞의 `STEP`건, `FEW`건, `SOME`곳만 보이고, 더 보기를 누를 때마다 `STEP`개씩 더 보인다.
const STEP = 10, FEW = 2, SOME = 5;
const more = (list, name, count) => (list.length > count ? `<div class="news-box"><button type="button" class="more" data-more="${name}">${list.length - count}개 더 보기${CARET}</button></div>` : "");

// 증권 값. 계좌 요약(`stock`)의 보유 종목 평가액 합(`value`), 대기자금 종목(SGOV, `waiting`)과 그 평가액(`idle`), 원화·달러 주문 가능 현금의 합(`cash`)을 요약을 만든 시각의 환율로 원 단위 정수로 바꾼다.
// 대기자금은 보유 종목 평가액 합에서 뺀다.
const holdings = (stock) => {
  const krw = (v, currency) => (currency === "USD" ? v * stock.rate : v), worth = (list) => Math.round(sum(list, (item) => krw(item.value, item.currency)));
  const waiting = stock.items.find((item) => item.sector === "sgov");
  return { value: worth(stock.items.filter((item) => item !== waiting)), waiting, idle: waiting ? worth([waiting]) : 0,
           cash: Math.round(sum(Object.entries(stock.accounts), ([currency, held]) => krw(held.cash, currency))), time: stock.live?.time || stock.time };
};

// 거래 줄. 홈의 고른 날짜와 월별 내역 화면이 함께 쓴다.
const sourceName = ({ accounts, cards }, id) => [...accounts, ...cards].find((source) => source.id === id)?.name || "";
// 누르면 `entries[at]`의 이름에 붙일 분류를 고르는 줄.
const pressed = (row, at) => row.replace('"asset-item"', `"asset-item" role="button" tabindex="0" data-entry="${at}"`);
// 거래 한 줄. 산 물건을 알면(`item`) 분류 앞에 쓴다. 지출은 −, 수입은 +를 붙이고, 합계에 들어가지 않는 본인 이체와 카드 대금은 부호 없이 회색으로 쓴다. 지출과 수입 줄을 누르면 그 이름의 분류를 고른다. 읽지 못한 알림은 누를 수 없다.
const entry = (data, e, dated) => {
  const aside = ASIDE[e.kind], unsorted = !aside && e.category === UNSORTED, name = assetText(e.name) + (unsorted ? `<span class="badge">${UNSORTED}</span>` : "");
  const at = join(dated && assetDay(e.date), e.time), sub = join(at, assetText(e.item), aside || (unsorted ? "" : assetText(e.category)), assetText(sourceName(data, e.source)));
  const amount = aside ? won(e.amount) : e.name === UNREAD && !e.amount ? "금액 모름" : e.kind === "income" ? `<span class="up">+${won(e.amount)}</span>` : `−${won(e.amount)}`;
  const row = assetRow(name, sub, amount);
  return aside ? row.replace('"asset-item"', '"asset-item aside"') : e.name === UNREAD ? row : pressed(row, data.entries.indexOf(e));
};
const late = (a, b) => `${b.date} ${b.time}`.localeCompare(`${a.date} ${a.time}`);
// 홈 값을 받지 못했을 때 맨 위에 두는 카드. 받지 못한 이유와 그린 값의 시각을 쓴다.
const lost = (failed, time) => (failed ? card("orange", "연결 끊김", "", `${failed} 아래는 ${asOf(time).replace(" 기준", "")}에 받은 값이에요.`, '<div class="act one"><button type="button" data-retry>다시 시도</button></div>') : "");
// 결정이나 분류를 보내는 함수를 만든다. 서버가 처리하지 못했으면 이유를 알린다.
const sender = (act) => (body) => act(body).then((heard) => heard === true || toast(/^4/.test(heard) ? "그사이 내용이 바뀌어 처리하지 못했어요" : "답을 받지 못했어요. 바뀌지 않았으면 다시 눌러 주세요"));
// 분류 고르기 상자. 고른 분류는 같은 이름의 거래에 모두 적용된다.
const sort = (data, { name, category }, send) => {
  const count = data.entries.filter((e) => !ASIDE[e.kind] && e.name === name).length;
  const sheet = Object.assign(document.createElement("div"), { className: "help-card home-sort" }), shut = () => sheet.remove();
  life.signal.addEventListener("abort", shut, { once: true });
  sheet.innerHTML = `<div class="card"><h3>${assetText(name)}<button type="button" class="close" aria-label="닫기">✕</button></h3><p>고른 분류를 이름이 같은 거래 ${count}건에 모두 적용해요</p><div class="tabs"></div></div>`;
  sheet.querySelector(".tabs").append(...data.categories.map((label) => Object.assign(document.createElement("button"), { type: "button", textContent: label, className: label === category ? "on" : "" })));
  sheet.addEventListener("click", (event) => {
    if (event.target === sheet || event.target.closest(".close")) return shut();
    const pick = event.target.closest(".tabs button");
    if (!pick) return;
    feelPress();
    if (pick.classList.contains("on")) return shut();
    sheet.querySelectorAll(".tabs button").forEach((button) => (button.disabled = true));
    send({ action: "category", name, category: pick.textContent }).then(shut);
  });
  document.body.append(sheet);
};
const seoulToday = () => seoul(new Date().toISOString()).slice(0, 10);
// 값이 있는 가장 이른 달부터 가장 늦은 달까지의 달 이름(YYYY-MM) 목록. 달력과 월별 내역 화면은 이 범위의 달을 한 달씩 넘긴다.
const range = (data, today) => {
  const known = [today, ...Object.keys(data.months), ...Object.keys(data.days), ...data.events.map((e) => e.date), ...data.upcoming.map((u) => u.date)].map((day) => day.slice(0, 7)).sort(), months = [];
  for (let [y, m] = known[0].split("-").map(Number); ; m === 12 ? (y += 1, m = 1) : m += 1) {
    months.push(`${y}-${String(m).padStart(2, "0")}`);
    if (months.at(-1) >= known.at(-1)) return months;
  }
};
// 달력에서 보던 달과 날짜. 월별 내역 화면에서 돌아온 홈은 보던 달과 날짜로 연다. 문서가 열려 있는 동안만 기억한다.
const seat = { month: "", day: null };

// 홈 페이지(`page`)를 그리는 함수를 돌려준다. `home.ts`가 홈 값(`data`), 계좌 요약(`stock`), 홈 값을 받지 못한 이유(`failed`)로 이 함수를 부른다.
// `act(body)`는 제안의 결정이나 분류를 서버에 보내고, 처리했으면 `true`를, 아니면 이유를 돌려준다. 400번대는 결정할 제안이나 고칠 줄이 그사이 바뀐 경우다.
export function homePage(page, act) {
  // 고른 상태. 보고 있는 달(`month`)과 날짜(`day`, 없으면 `null`), 보이는 일정 제안 수(`plans`)와 정기 항목 제안 수(`proposals`), 분류할 이름 수(`unsorted`)는 기기에 남기지 않는다.
  const view = { minus: kept(MINUS) === true, ...seat, plans: FEW, proposals: FEW, unsorted: SOME };
  let last = null, today = "", months = [], box = null, drawn = "";
  const send = sender(act);

  // 알림 묶음. 은행·카드 알림(대금 미납, 잔고 부족)과 두 지수의 투자 알림을 옆으로 넘기는 한 줄에 놓는다. 급하지 않은 오래된 값 알림은 맨 뒤에 둔다.
  // 투자 알림을 누르면 그 지수의 거래 내역 화면을, 은행·카드 알림을 누르면 알림에 적힌 달의 월별 내역 화면을 연다. 투자 알림의 ✕는 투자 페이지의 같은 카드도 걷는다.
  const alerts = ({ notices }, stock) => {
    const money = (late) => notices.filter((n) => (n.kind === "stale") === late).map((n) => ({ month: (n.date || today).slice(0, 7), color: NOTICE[n.kind]?.[0] || "orange", name: NOTICE[n.kind]?.[1] || "알림", text: n.text }));
    const asks = stock ? Object.keys(INDEX_NAME).flatMap((index) => askCards(stock, index, "KRW")).filter((c, i, list) => list.findIndex(({ ask }) => ask === c.ask) === i)
      .map((c) => ({ ...c, name: c.both ? c.name : `${INDEX_NAME[c.index]} ${c.name}` })) : [];
    return askStrip([...money(false), ...asks, ...money(true)]);
  };
  // 총자산 절. 총자산은 은행 잔고, 증권 평가액, 대기자금, 증권 현금의 합이다. 카드 사용액은 출금될 때까지 은행 잔고에 남아 있으므로, 카드 사용액 빼기를 켜면
  // 총자산에서 빼고 출금 전 카드 사용액 줄을 흐리게 쓴다. 은행 잔고 줄은 늘 실제 잔고다.
  // 증권 값을 받지 못했으면 합계 자리에 그 사실을 쓰고 은행과 카드 줄만 보인다.
  const assets = ({ accounts, cards }, stock) => {
    const unpaid = sum(cards, (c) => c.unpaid), bank = sum(accounts, (a) => a.balance), held = stock && holdings(stock);
    const total = held ? `<b>${won(bank + held.value + held.idle + held.cash - (view.minus ? unpaid : 0))}</b>` : `<b class="none">${stock === null ? "합계 없음" : "합계 계산 중"}</b>`;
    const note = held ? "" : `<span class="share">${stock === null ? "증권 값을 받지 못해 은행 잔고만 보여줘요" : "증권 값을 불러오고 있어요"}</span>`;
    const owed = assetRow("출금 전 카드 사용액", view.minus ? "총자산에서 제외" : "은행 잔고에 포함", won(unpaid));
    return `<h2 class="home-head">총자산<button type="button" class="check${view.minus ? " on" : ""}" aria-pressed="${view.minus}">${CHECK}<span>카드 사용액 빼기</span></button></h2>`
      + `<div class="home-sum">${total}${note}</div>`
      + rows([assetRow("은행 잔고", asOf(accounts.map((a) => a.asOf).filter(Boolean).sort().at(-1)), won(bank)), view.minus ? owed.replace('"asset-item"', '"asset-item off"') : owed,
              ...(held ? [assetRow("증권 평가액", asOf(held.time), won(held.value)),
                          ...(held.waiting ? [assetRow("대기자금", `${assetText(held.waiting.symbol)} ${assetShares(held.waiting.quantity)}`, won(held.idle))] : []),
                          assetRow("증권 현금", join(`원화 ${assetMoney(stock.accounts.KRW.cash, "KRW")}`, `달러 ${assetMoney(stock.accounts.USD.cash, "USD")}`), won(held.cash))] : [])]);
  };

  // 달력의 한 달. 날짜 칸에 날짜, 표시, 지출액, 수입액을 위에서 아래로 쓴다. 표시는 이벤트 캘린더의 별이고, 일정이 있으면 지수색, 지출 예정이 있으면 회색이다.
  const grid = (month, { days, events, upcoming }) => {
    const [y, m] = month.split("-").map(Number), lead = new Date(Date.UTC(y, m - 1, 1)).getUTCDay(), count = new Date(Date.UTC(y, m, 0)).getUTCDate();
    return "<i></i>".repeat(lead) + Array.from({ length: count }, (_, i) => {
      const day = `${month}-${String(i + 1).padStart(2, "0")}`, { spend = 0, income = 0 } = days[day] || {};
      const plans = events.filter((e) => e.date === day).length, dues = upcoming.filter((u) => u.date === day).length;
      const label = [longDay(day), plans && `일정 ${plans}건`, dues && `지출 예정 ${dues}건`, spend && `지출 ${won(spend)}`, income && `수입 ${won(income)}`].filter(Boolean).join(", ");
      return `<button type="button" data-day="${day}"${day === today ? ' class="today"' : ""} aria-label="${label}"><b>${i + 1}</b>`
        + `<span class="marks">${plans ? '<i class="plan"></i>' : ""}${dues ? '<i class="due"></i>' : ""}</span>`
        + `<small>${spend ? `−${brief(spend)}` : ""}</small><small class="up">${income ? `+${brief(income)}` : ""}</small></button>`;
    }).join("");
  };
  // 매일 하는 일 한 줄. 누르면 그날의 체크를 적거나 지운다. 체크는 claude-svr이 그날의 일일 노트에 적는다. 지난 날에 체크하지 않은 일은 "안 했어요"로 쓴다.
  const task = (c, at) => `<div class="asset-item task${c.state === "done" ? " on" : ""}" role="checkbox" tabindex="0" aria-checked="${c.state === "done"}" data-check="${at}">`
    + `<div><strong>${assetText(c.title)}</strong><small>${join(c.time, { done: "했어요", missed: "안 했어요" }[c.state])}</small></div>${CHECK}</div>`;
  // 고른 날짜의 목록. 매일 하는 일의 체크리스트와 일정을 시각 순서로 쓰고, 이어서 거래와 지출 예정을 쓴다. 시각을 모르는 일정은 맨 뒤에 둔다.
  const dayView = () => {
    const { data } = last, day = view.day, node = page.querySelector(".home-day");
    if (!day) {
      node.innerHTML = '<div class="empty">날짜를 누르면 그날의 체크리스트와 일정, 거래가 나와요</div>';
      return;
    }
    const on = (list) => list.filter((item) => item.date === day), block = (name, list) => (list.length ? `<mark>${name}</mark>${rows(list)}` : "");
    const done = on(data.checks).filter((c) => c.state === "done").length;
    const body = block(`체크리스트 ${done}/${on(data.checks).length}`, on(data.checks).map((c) => task(c, data.checks.indexOf(c)))) + block("일정", on(data.events).sort((a, b) => (a.time || "99").localeCompare(b.time || "99")).map((e) => assetRow(assetText(e.title), assetText(e.place || ""), e.time || "시각 미정")))
      + block("거래", on(data.entries).sort(late).map((e) => entry(data, e, false)))
      + block("지출 예정", on(data.upcoming).map((u) => assetRow(assetText(u.name), assetText(sourceName(data, u.source)), won(u.amount))));
    node.innerHTML = `<h3>${longDay(day)}</h3>${body || '<div class="empty">일정과 거래가 없어요</div>'}`;
  };
  const DECIDE = '<div class="act"><button type="button" data-decision="reject">거절</button><button type="button" data-decision="approve">승인</button></div>';
  // 메시지에서 찾은 일정 제안. 어느 앱의 메시지인지 배지로 쓴다.
  const planList = () => {
    const node = page.querySelector(".plans"), list = last.data.plans;
    if (!node) return;
    node.innerHTML = `<p class="issue-asof">${list.length}건 · 승인하면 일정에 적고 거절하면 다시 안 물어요</p>` + list.slice(0, view.plans).map((p, i) =>
      `<div class="trade" data-plan="${i}"><div class="top"><b>${assetText(p.title)}</b><span class="badge">${assetText(p.app)}</span></div>`
        + `<p class="why">${join(longDay(p.date), p.time || "시각 미정", assetText(p.place))}</p>${DECIDE}</div>`).join("") + more(list, "plans", view.plans);
  };
  // 정기 항목 제안. 새로 더하는 제안과 기존 항목을 고치는 제안(`before`)을 배지로 가르고, 고치는 제안은 바뀌는 칸에 이전 값과 새 값을 함께 쓴다. 결제 수단은 바뀔 때만 쓴다.
  const proposalList = () => {
    const node = page.querySelector(".proposals"), list = last.data.proposals;
    if (!node) return;
    const row = (name, old, now) => `<div class="asset-item"><strong>${name}</strong><div><strong>${old}${now}</strong></div></div>`;
    const changed = (before, key, write) => (before && key in before ? `<s>${before[key] ? write(before[key]) : "없음"}</s> → ` : "");
    node.innerHTML = `<p class="issue-asof">${list.length}건 · 승인하면 일정에 적고 거절하면 다시 안 물어요</p>` + list.slice(0, view.proposals).map((p, i) => {
      const income = p.direction === "income", { before } = p;
      return `<div class="trade" data-proposal="${i}"><div class="top"><b>${assetText(p.name)}</b><span class="badge${before ? " llm" : ""}">${before ? "변경" : "새로 추가"}</span></div>`
        + `<p class="why">${p.dates.map(assetDay).join(", ")}에 ${income ? "들어왔어요" : "나갔어요"}</p><div class="rows">`
        + row("시기", changed(before, "rule", assetText), assetText(p.rule)) + row(income ? "수입" : "지출", changed(before, "amount", won), won(p.amount))
        + (before && "method" in before ? row("결제 수단", changed(before, "method", assetText), assetText(p.method || "모름")) : "")
        + `</div>${DECIDE}</div>`;
    }).join("") + more(list, "proposals", view.proposals);
  };
  // 분류하지 못한 지출과 수입을 이름마다 묶은 목록. 거래가 많은 이름부터 쓰고, 줄을 누르면 그 이름의 분류를 한 번에 고른다.
  const unsorted = ({ entries }) => {
    const names = new Map();
    entries.forEach((e, at) => {
      if (ASIDE[e.kind] || e.category !== UNSORTED || e.name === UNREAD) return;
      const held = names.get(e.name) || { name: e.name, at, count: 0, amount: 0, date: "" };
      names.set(e.name, { ...held, count: held.count + 1, amount: held.amount + (e.kind === "income" ? e.amount : -e.amount), date: e.date > held.date ? e.date : held.date });
    });
    return [...names.values()].sort((a, b) => b.count - a.count || Math.abs(b.amount) - Math.abs(a.amount));
  };
  const unsortedList = () => {
    const node = page.querySelector(".unsorted"), list = unsorted(last.data);
    if (!node) return;
    node.innerHTML = `<p class="issue-asof">${list.length}곳의 거래 ${sum(list, (n) => n.count)}건 · 누르면 분류를 한 번에 정해요</p>`
      + rows(list.slice(0, view.unsorted).map((n) => pressed(assetRow(assetText(n.name), `${n.count}건 · 최근 ${assetDay(n.date)}`, n.amount > 0 ? `<span class="up">+${won(n.amount)}</span>` : won(n.amount)), n.at))) + more(list, "unsorted", view.unsorted);
  };
  // 고른 달과 날짜를 달력에 표시한다.
  const mark = () => {
    Object.assign(seat, { month: view.month, day: view.day });
    const { spend = 0, income = 0 } = last.data.months[view.month] || {}, at = months.indexOf(view.month);
    page.querySelector(".month h4").textContent = monthName(view.month);
    page.querySelector(".month .prev").disabled = at === 0;
    page.querySelector(".month .next").disabled = at === months.length - 1;
    page.querySelector(".home-total").innerHTML = `지출 <b>${won(spend)}</b> 수입 <b class="up">${won(income)}</b>`;
    page.querySelectorAll("[data-day]").forEach((cell) => cell.classList.toggle("on", cell.dataset.day === view.day));
    page.querySelector("h2 .today").hidden = view.month === today.slice(0, 7) && view.day === today;
  };
  // 달을 넘기면 이번 달이면 오늘을 고르고, 다른 달이면 고른 날짜를 비운다. 그 달의 날짜를 이미 골랐으면 그대로 둔다.
  const turn = (i) => {
    view.month = months[i];
    if (view.day?.slice(0, 7) !== view.month) view.day = view.month === today.slice(0, 7) ? today : null;
    mark();
    dayView();
  };

  const fill = (given) => {
    last = given;
    const { data, stock, failed } = given, y = scrollY, before = today;
    today = seoulToday();
    // 열어 둔 동안 날짜가 바뀌면 오늘을 보던 달력을 새 오늘로 옮긴다.
    if (view.day === before) Object.assign(view, { month: today.slice(0, 7), day: today });
    months = range(data, today);
    if (!months.includes(view.month)) Object.assign(view, { month: today.slice(0, 7), day: today });
    // 새 값으로 다시 그려도 알림 묶음은 보던 카드에 머문다.
    const slid = page.querySelector(".asks .track")?.scrollLeft || 0;
    const above = (failed ? `<div class="notices">${lost(failed, data.time)}</div>` : "") + alerts(data, stock) + assets(data, stock);
    const middle = '<h2 class="events">달력<button type="button" class="today" hidden>오늘 보기</button></h2>'
      + `<div class="month"><button type="button" class="prev" aria-label="앞 달">${CARET}</button><h4></h4><button type="button" class="next" aria-label="다음 달">${CARET}</button></div>`
      + `<p class="home-total"></p><div class="week">${[..."일월화수목금토"].map((d) => `<i>${d}</i>`).join("")}</div><p class="home-legend"><span><i class="plan"></i>일정</span><span><i class="due"></i>지출 예정</span></p><div class="home-day"></div>`;
    const below = `<button type="button" class="asset-trades">월별 상세 내역${CHEVRON}</button>`
      + (data.plans.length ? '<h2>일정 제안</h2><div class="plans"></div>' : "")
      + (data.proposals.length ? '<h2>정기 항목 제안</h2><div class="proposals"></div>' : "") + (unsorted(data).length ? '<h2>분류할 거래</h2><div class="unsorted"></div>' : "");
    // 달력은 달의 범위가 바뀔 때만 새로 만들고, 다시 그릴 때는 칸만 바꾼다. 그래서 1분마다 새 값을 받아도 넘기던 달이 끊기지 않는다.
    const shape = `${months[0]} ${months.at(-1)} ${today.slice(0, 7)}`, same = drawn === shape && page.contains(box);
    if (same) {
      const head = page.querySelector("h2.events"), day = page.querySelector(".home-day");
      while (head.previousSibling) head.previousSibling.remove();
      while (day.nextSibling) day.nextSibling.remove();
      head.insertAdjacentHTML("beforebegin", above);
      day.insertAdjacentHTML("afterend", below);
      box.querySelectorAll(".grid").forEach((node, i) => (node.innerHTML = grid(months[i], data)));
      turn(months.indexOf(view.month));
    } else page.innerHTML = above + middle + below;
    drawn = shape;
    if (slid) page.querySelector(".asks .track")?.scrollTo(slid, 0);
    planList();
    proposalList();
    unsortedList();
    const total = page.querySelector(".home-sum b:not(.none)");
    if (total) roll(total, "home-sum");
    if (!same) box = slider(months.map((month) => [Object.assign(document.createElement("div"), { className: "grid", innerHTML: grid(month, data) })]), page.querySelector(".week"),
      { fit: true, start: months.indexOf(view.month), change: turn, name: "home-months", feel: true, home: months.indexOf(today.slice(0, 7)) });
    if (!page.classList.contains("off") && scrollY !== y) scrollTo(0, y);
  };

  onHide(() => last && fill(last));
  page.addEventListener("click", (event) => {
    const hit = (selector) => event.target.closest(selector);
    if (hit(".home-head .check")) {
      feelPress();
      view.minus = !view.minus;
      keep(MINUS, view.minus);
      return fill(last);
    }
    const hide = hit(".asks .hide");
    if (hide) {
      feelPress();
      return hideAsk(hide.closest("[data-ask]").dataset.ask);
    }
    const alert = hit(".asks .signal");
    if (alert) {
      feelPress();
      return alert.dataset.index ? visit(key, { trades: alert.dataset.index }) : descend(alert.dataset.month);
    }
    if (hit(".asset-trades")) {
      feelPress();
      return descend(view.month);
    }
    const step = hit(".month button");
    if (step) return box.go(months.indexOf(view.month) + (step.classList.contains("next") ? 1 : -1));
    const day = hit("[data-day]");
    if (day) {
      feelSlide();
      view.day = day.dataset.day;
      mark();
      return dayView();
    }
    if (hit("h2 .today")) {
      feelPress();
      view.day = today;
      if (view.month === today.slice(0, 7)) { mark(); return dayView(); }
      return box.go(months.indexOf(today.slice(0, 7)));
    }
    const wider = hit("[data-more]")?.dataset.more;
    if (wider) {
      feelPress();
      view[wider] += STEP;
      return { plans: planList, proposals: proposalList, unsorted: unsortedList }[wider]();
    }
    const ticked = hit("[data-check]");
    if (ticked) {
      if (ticked.classList.contains("busy")) return;
      feelPress();
      const { date, time, title, state } = last.data.checks[+ticked.dataset.check];
      ticked.classList.add("busy");
      ticked.classList.toggle("on", state !== "done");
      return send({ action: "check", date, time, title, done: state !== "done" }).then(() => ticked.isConnected && dayView());
    }
    const row = hit("[data-entry]");
    if (row) {
      feelPress();
      return sort(last.data, last.data.entries[+row.dataset.entry], send);
    }
    const decide = hit("[data-decision]");
    if (decide) {
      feelPress();
      const asked = decide.closest(".trade"), { plan, proposal } = asked.dataset;
      asked.querySelectorAll(".act button").forEach((button) => (button.disabled = true));
      send({ action: plan ? "plan" : "proposal", id: (plan ? last.data.plans[+plan] : last.data.proposals[+proposal]).id, decision: decide.dataset.decision })
        .then(() => asked.isConnected && asked.querySelectorAll(".act button").forEach((button) => (button.disabled = false)));
    }
  });
  return fill;
}

// 월별 내역 화면(`page`)을 그리는 함수를 돌려준다. `ledger.ts`가 홈 값(`data`)과 홈 값을 받지 못한 이유(`failed`)로 이 함수를 부른다. `month`는 처음 보일 달이다.
// 맨 위 달 이름 줄로 달을 넘기고, 그 아래에 그 달의 지출과 수입 합계, 그 달의 은행·카드 알림, 지출 예정, 항목별 지출, 사용 내역을 둔다. 달의 범위는 홈의 달력과 같다.
// 지출 예정은 아직 나가지 않은 돈이다. 이미 나간 돈은 사용 내역에 있으므로 지난 달에는 지출 예정 절을 두지 않는다.
export function ledgerPage(page, act, month) {
  // 사용 내역을 거르는 항목(`category`)과 보이는 사용 내역 수(`count`)는 달을 넘기면 처음으로 돌린다.
  const view = { month, category: null, count: STEP }, send = sender(act);
  let last = null, months = [];
  const fill = (given) => {
    last = given;
    const { data, failed } = given, y = scrollY, today = seoulToday(), now = today.slice(0, 7);
    months = range(data, today);
    if (!months.includes(view.month)) view.month = now;
    const at = months.indexOf(view.month), { spend = 0, income = 0, categories = [] } = data.months[view.month] || {};
    const notices = data.notices.filter((n) => (n.date || today).startsWith(view.month)).map((n) => card(NOTICE[n.kind]?.[0] || "orange", NOTICE[n.kind]?.[1] || "알림", join(n.date && assetDay(n.date), n.amount && won(n.amount)), n.text));
    const upcoming = data.upcoming.filter((u) => u.date.startsWith(view.month)).sort((a, b) => a.date.localeCompare(b.date));
    const list = data.entries.filter((e) => e.date.startsWith(view.month) && (!view.category || (e.kind === "spend" && e.category === view.category))).sort(late);
    // 항목마다 금액과 그 달 지출에서 차지하는 비중을 쓰고 비중만큼 막대를 긋는다. 항목을 누르면 사용 내역을 그 항목으로 거르고, 다시 누르면 거르지 않는다.
    const kinds = [...categories].sort((a, b) => b.amount - a.amount).map((c) => {
      const share = spend > 0 ? Math.max(0, c.amount) / spend * 100 : 0;
      return `<button type="button" class="kind${view.category === c.name ? " on" : ""}" data-kind-name="${assetText(c.name).replaceAll('"', "&quot;")}" aria-pressed="${view.category === c.name}">`
        + `${assetRow(assetText(c.name), `${c.count}건`, won(c.amount), `${share.toFixed(1)}%`)}<span class="bar"><i style="width: ${share}%"></i></span></button>`;
    }).join("");
    page.innerHTML = `<div class="month"><button type="button" class="prev" aria-label="앞 달"${at === 0 ? " disabled" : ""}>${CARET}</button><h4>${monthName(view.month)}</h4>`
      + `<button type="button" class="next" aria-label="다음 달"${at === months.length - 1 ? " disabled" : ""}>${CARET}</button></div>`
      + `<p class="home-total">지출 <b>${won(spend)}</b> 수입 <b class="up">${won(income)}</b></p>`
      + (failed || notices.length ? `<div class="notices">${lost(failed, data.time)}${notices.join("")}</div>` : "")
      + (view.month >= now ? `<h2>지출 예정</h2><div class="home-dues">${upcoming.length ? `<p class="issue-asof">${upcoming.length}건 · ${won(sum(upcoming, (u) => u.amount))}</p>`
        + rows(upcoming.map((u) => assetRow(assetText(u.name), join(`${assetDay(u.date)} (${weekday(u.date)})`, assetText(sourceName(data, u.source))), won(u.amount)))) : '<div class="empty">예정된 지출이 없어요</div>'}</div>` : "")
      + `<h2>항목별 지출</h2><div class="home-spend">${kinds || '<div class="empty">지출이 없어요</div>'}</div>`
      + `<h2>사용 내역</h2><div class="home-entries">${list.length ? `<p class="issue-asof">${view.category ? `${assetText(view.category)} ${list.length}건만 보여줘요. ` : ""}지출이나 수입을 누르면 분류를 바꿔요</p>`
        + rows(list.slice(0, view.count).map((e) => entry(data, e, true))) + more(list, "count", view.count) : '<div class="empty">거래가 없어요</div>'}</div>`;
    if (scrollY !== y) scrollTo(0, y);
  };
  page.addEventListener("click", (event) => {
    const hit = (selector) => event.target.closest(selector), step = hit(".month button"), kind = hit("[data-kind-name]"), row = hit("[data-entry]");
    if (step) {
      feelSlide();
      Object.assign(view, { month: months[months.indexOf(view.month) + (step.classList.contains("next") ? 1 : -1)], category: null, count: STEP });
      // 보는 달을 주소에 적어, 새로 고쳐도 그 달을 연다.
      const params = new URLSearchParams(location.search);
      params.set("ledger", view.month);
      history.replaceState(history.state, "", `?${params}`);
    } else if (kind) {
      feelSlide();
      Object.assign(view, { category: view.category === kind.dataset.kindName ? null : kind.dataset.kindName, count: STEP });
    } else if (hit("[data-more]")) {
      feelPress();
      view.count += STEP;
    } else {
      if (!row) return;
      feelPress();
      return sort(last.data, last.data.entries[+row.dataset.entry], send);
    }
    fill(last);
  });
  return fill;
}

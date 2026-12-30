// @ts-nocheck
import "./home-view.css";
import { CARET, assetDay, assetMoney, assetRow, assetText } from "./asset-view";
import { weekday } from "../shared/format";
import { keep, kept } from "../shared/keep";
import { slider, toast } from "../shared/motion";
import { roll } from "../shared/roll";
import { life } from "../shared/route";
import { feelPress, feelSlide } from "../shared/telegram";
// 홈 조각. 홈의 글씨와 그림은 모두 이 파일에 있고, 공개 화면(`home.ts`)은 Worker가 홈 값을 건넨 뒤에만 이 파일을 `import()`로 불러온다.
// 빌드는 이 파일과 `home-view.css`를 `assets/home-view-*.js`·`assets/home-view-*.css`로 따로 낸다. 금액·날짜 글씨와 종목 줄은 투자 조각(`asset-view.ts`)의 것을 쓴다.
// 홈 값의 뜻(거래, 분류, 잔고, 카드 미결제액, 지출 예정)은 claude-svr의 home-agent가 정하고, 이 파일은 총자산 합과 카드 사용액 빼기만 계산한다.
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
// 홈 맨 위 알림 카드의 종류마다 신호등 색과 제목. 카드 모양은 거래 내역 화면의 집행 신호등 카드와 같다.
const NOTICE = { unpaid: ["red", "카드 대금 미납"], short: ["red", "잔고 부족"], stale: ["orange", "오래된 값"] };
const card = (color, name, side, text, more = "") => `<div class="trade gate"><div class="top ask"><span><i class="lamp ${color}"></i><b>${name}</b></span><span class="day">${side}</span></div>`
  + `<p class="why">${assetText(text)}</p>${more}</div>`;
// 사용 내역, 정기 항목 제안, 분류할 거래의 이름은 앞의 `STEP`건, `FEW`건, `SOME`곳만 보이고, 더 보기를 누를 때마다 `STEP`개씩 더 보인다.
const STEP = 10, FEW = 2, SOME = 5;
const more = (list, name, count) => (list.length > count ? `<div class="news-box"><button type="button" class="more" data-more="${name}">${list.length - count}개 더 보기${CARET}</button></div>` : "");

// 증권 값. 계좌 요약(`stock`)의 보유 종목 평가액 합(`value`)과 원화·달러 주문 가능 현금의 합(`cash`)을 요약을 만든 시각의 환율로 원 단위 정수로 바꾼다.
const holdings = (stock) => {
  const krw = (v, currency) => (currency === "USD" ? v * stock.rate : v);
  return { value: Math.round(sum(stock.items, (item) => krw(item.value, item.currency))), cash: Math.round(sum(Object.entries(stock.accounts), ([currency, held]) => krw(held.cash, currency))),
           time: stock.live?.time || stock.time };
};

// 홈 페이지(`page`)를 그리는 함수를 돌려준다. `home.ts`가 홈 값(`data`), 계좌 요약(`stock`), 홈 값을 받지 못한 이유(`failed`)로 이 함수를 부른다.
// `act(body)`는 정기 항목 결정이나 분류를 서버에 보내고, 처리했으면 `true`를, 아니면 이유를 돌려준다. 400번대는 결정할 제안이나 고칠 줄이 그사이 바뀐 경우다.
export function homePage(page, act) {
  // 고른 상태. 보고 있는 달(`month`)과 날짜(`day`, 없으면 `null`), 사용 내역을 거르는 항목(`category`), 보이는 사용 내역 수(`count`), 제안 수(`proposals`), 분류할 이름 수(`unsorted`)는 기기에 남기지 않는다.
  const view = { minus: kept(MINUS) === true, month: "", day: null, category: null, count: STEP, proposals: FEW, unsorted: SOME };
  let last = null, today = "", months = [], box = null, drawn = "";
  const sourceName = (id) => [...last.data.accounts, ...last.data.cards].find((source) => source.id === id)?.name || "";

  // 총자산 절. 총자산은 은행 잔고, 증권 평가액, 증권 현금의 합이다. 카드 사용액 빼기를 켜면 아직 출금되지 않은 카드 사용액을 총자산과 은행 잔고에서 뺀다.
  // 증권 값을 받지 못했으면 합계 자리에 그 사실을 쓰고 은행 잔고만 보인다.
  const assets = ({ accounts, cards }, stock) => {
    const unpaid = sum(cards, (c) => c.unpaid), bank = sum(accounts, (a) => a.balance) - (view.minus ? unpaid : 0), held = stock && holdings(stock);
    const total = held ? `<b>${won(bank + held.value + held.cash)}</b>` : `<b class="none">${stock === null ? "합계 없음" : "합계 계산 중"}</b>`;
    const note = !held ? (stock === null ? "증권 값을 받지 못해 은행 잔고만 보여줘요" : "증권 값을 불러오고 있어요")
      : unpaid ? `출금 전 카드 사용액 ${won(unpaid)} ${view.minus ? "제외" : "포함"}` : "";
    return `<h2 class="home-head">총자산<button type="button" class="check${view.minus ? " on" : ""}" aria-pressed="${view.minus}">${CHECK}<span>카드 사용액 빼기</span></button></h2>`
      + `<div class="home-sum">${total}<span class="share">${note}</span></div>`
      + rows([assetRow("은행 잔고", view.minus ? "카드 사용액을 뺀 값" : `계좌 ${accounts.length}개`, won(bank)),
              ...(held ? [assetRow("증권 평가액", asOf(held.time), won(held.value)), assetRow("증권 현금", "원화와 달러 주문 가능 현금", won(held.cash))] : [])]);
  };
  // 은행과 카드 절. 계좌마다 은행 잔고를, 카드마다 아직 출금되지 않은 사용액을 마지막으로 확인한 시각과 함께 쓴다.
  const sources = ({ accounts, cards }) => "<h2>은행과 카드</h2>" + rows([
    ...accounts.map((a) => assetRow(assetText(a.name), asOf(a.asOf), won(a.balance))),
    ...cards.map((c) => (c.detail ? assetRow(assetText(c.name), asOf(c.asOf), won(c.unpaid), "출금 전 사용액") : assetRow(assetText(c.name), "출금된 대금이 그날의 지출로 들어가요", "내역 없음")))]);

  // 달력의 한 달. 날짜 칸에 날짜, 표시, 지출액, 수입액을 위에서 아래로 쓴다. 표시는 이벤트 캘린더의 별이고, 일정이 있으면 지수색, 지출 예정이 있으면 회색이다. 매일 반복하는 일정은 표시하지 않는다.
  const grid = (month, { days, events, upcoming }) => {
    const [y, m] = month.split("-").map(Number), lead = new Date(Date.UTC(y, m - 1, 1)).getUTCDay(), count = new Date(Date.UTC(y, m, 0)).getUTCDate();
    return "<i></i>".repeat(lead) + Array.from({ length: count }, (_, i) => {
      const day = `${month}-${String(i + 1).padStart(2, "0")}`, { spend = 0, income = 0 } = days[day] || {};
      const plans = events.filter((e) => e.date === day && !e.daily).length, dues = upcoming.filter((u) => u.date === day).length;
      const label = [longDay(day), plans && `일정 ${plans}건`, dues && `지출 예정 ${dues}건`, spend && `지출 ${won(spend)}`, income && `수입 ${won(income)}`].filter(Boolean).join(", ");
      return `<button type="button" data-day="${day}"${day === today ? ' class="today"' : ""} aria-label="${label}"><b>${i + 1}</b>`
        + `<span class="marks">${plans ? '<i class="plan"></i>' : ""}${dues ? '<i class="due"></i>' : ""}</span>`
        + `<small>${spend ? `−${brief(spend)}` : ""}</small><small class="up">${income ? `+${brief(income)}` : ""}</small></button>`;
    }).join("");
  };
  // 누르면 `entries[at]`의 이름에 붙일 분류를 고르는 줄.
  const pressed = (row, at) => row.replace('"asset-item"', `"asset-item" role="button" tabindex="0" data-entry="${at}"`);
  // 거래 한 줄. 지출은 −, 수입은 +를 붙이고, 합계에 들어가지 않는 본인 이체와 카드 대금은 부호 없이 회색으로 쓴다. 지출과 수입 줄을 누르면 그 이름의 분류를 고른다. 읽지 못한 알림은 누를 수 없다.
  const entry = (e, dated) => {
    const aside = ASIDE[e.kind], unsorted = !aside && e.category === UNSORTED, name = assetText(e.name) + (unsorted ? `<span class="badge">${UNSORTED}</span>` : "");
    const at = join(dated && assetDay(e.date), e.time), sub = join(at, aside || (unsorted ? "" : assetText(e.category)), assetText(sourceName(e.source)));
    const amount = aside ? won(e.amount) : e.name === UNREAD && !e.amount ? "금액 모름" : e.kind === "income" ? `<span class="up">+${won(e.amount)}</span>` : `−${won(e.amount)}`;
    const row = assetRow(name, sub, amount);
    return aside ? row.replace('"asset-item"', '"asset-item aside"') : e.name === UNREAD ? row : pressed(row, last.data.entries.indexOf(e));
  };
  const late = (a, b) => `${b.date} ${b.time}`.localeCompare(`${a.date} ${a.time}`);
  // 고른 날짜의 목록. 일정을 시각 순서로 쓰고, 이어서 거래와 지출 예정을 쓴다. 시각을 모르는 일정은 맨 뒤에 둔다.
  const dayView = () => {
    const { data } = last, day = view.day, node = page.querySelector(".home-day");
    if (!day) {
      node.innerHTML = '<div class="empty">날짜를 누르면 그날의 일정과 거래가 나와요</div>';
      return;
    }
    const on = (list) => list.filter((item) => item.date === day), block = (name, list) => (list.length ? `<mark>${name}</mark>${rows(list)}` : "");
    const body = block("일정", on(data.events).sort((a, b) => (a.time || "99").localeCompare(b.time || "99")).map((e) => assetRow(assetText(e.title), join(e.daily && "매일", assetText(e.place || "")), e.time || "시각 미정")))
      + block("거래", on(data.entries).sort(late).map((e) => entry(e, false)))
      + block("지출 예정", on(data.upcoming).map((u) => assetRow(assetText(u.name), assetText(sourceName(u.source)), won(u.amount))));
    node.innerHTML = `<h3>${longDay(day)}</h3>${body || '<div class="empty">일정과 거래가 없어요</div>'}`;
  };
  // 보고 있는 달의 항목별 지출과 사용 내역. 항목마다 금액과 그 달 지출에서 차지하는 비중을 쓰고 비중만큼 막대를 긋는다. 항목을 누르면 사용 내역을 그 항목으로 거르고, 다시 누르면 거르지 않는다.
  const monthView = () => {
    const { data } = last, name = `${+view.month.slice(5)}월`, { spend = 0, categories = [] } = data.months[view.month] || {};
    const list = data.entries.filter((e) => e.date.startsWith(view.month) && (!view.category || (e.kind === "spend" && e.category === view.category))).sort(late);
    const spends = page.querySelector(".home-spend"), entries = page.querySelector(".home-entries");
    spends.previousElementSibling.textContent = `${name} 항목별 지출`;
    entries.previousElementSibling.textContent = `${name} 사용 내역`;
    spends.innerHTML = categories.length ? [...categories].sort((a, b) => b.amount - a.amount).map((c) => {
      const share = spend > 0 ? Math.max(0, c.amount) / spend * 100 : 0;
      return `<button type="button" class="kind${view.category === c.name ? " on" : ""}" data-kind-name="${assetText(c.name).replaceAll('"', "&quot;")}" aria-pressed="${view.category === c.name}">`
        + `${assetRow(assetText(c.name), `${c.count}건`, won(c.amount), `${share.toFixed(1)}%`)}<span class="bar"><i style="width: ${share}%"></i></span></button>`;
    }).join("") : '<div class="empty">지출이 없어요</div>';
    entries.innerHTML = list.length ? `<p class="issue-asof">${view.category ? `${assetText(view.category)} ${list.length}건만 보여줘요. ` : ""}지출이나 수입을 누르면 분류를 바꿔요</p>`
      + rows(list.slice(0, view.count).map((e) => entry(e, true))) + more(list, "count", view.count)
      : '<div class="empty">거래가 없어요</div>';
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
        + '</div><div class="act"><button type="button" data-decision="reject">거절</button><button type="button" data-decision="approve">승인</button></div></div>';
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
    const { spend = 0, income = 0 } = last.data.months[view.month] || {}, at = months.indexOf(view.month);
    page.querySelector(".month h4").textContent = monthName(view.month);
    page.querySelector(".month .prev").disabled = at === 0;
    page.querySelector(".month .next").disabled = at === months.length - 1;
    page.querySelector(".home-total").innerHTML = `지출 <b>${won(spend)}</b> 수입 <b class="up">${won(income)}</b>`;
    page.querySelectorAll("[data-day]").forEach((cell) => cell.classList.toggle("on", cell.dataset.day === view.day));
    page.querySelector("h2 .today").hidden = view.month === today.slice(0, 7) && view.day === today;
  };
  // 달을 넘기면 그 달의 지출로 바꾼다. 이번 달이면 오늘을 고르고, 다른 달이면 고른 날짜를 비운다. 그 달의 날짜를 이미 골랐으면 그대로 둔다.
  const turn = (i) => {
    if (months[i] !== view.month) Object.assign(view, { month: months[i], category: null, count: STEP });
    if (view.day?.slice(0, 7) !== view.month) view.day = view.month === today.slice(0, 7) ? today : null;
    mark();
    dayView();
    monthView();
  };

  const fill = (given) => {
    last = given;
    const { data, stock, failed } = given, y = scrollY, before = today;
    today = new Date(Date.now() + 9 * 36e5).toISOString().slice(0, 10);
    // 열어 둔 동안 날짜가 바뀌면 오늘을 보던 달력을 새 오늘로 옮긴다.
    if (view.day === before) Object.assign(view, { month: today.slice(0, 7), day: today });
    // 달력은 값이 있는 가장 이른 달부터 가장 늦은 달까지 한 달씩 옆으로 넘긴다.
    const known = [today, ...Object.keys(data.months), ...Object.keys(data.days), ...data.events.map((e) => e.date), ...data.upcoming.map((u) => u.date)].map((day) => day.slice(0, 7)).sort();
    months = [];
    for (let [y, m] = known[0].split("-").map(Number); ; m === 12 ? (y += 1, m = 1) : m += 1) {
      months.push(`${y}-${String(m).padStart(2, "0")}`);
      if (months.at(-1) >= known.at(-1)) break;
    }
    if (!months.includes(view.month)) Object.assign(view, { month: today.slice(0, 7), day: today });
    const notices = [...(failed ? [card("orange", "연결 끊김", "", `${failed} 아래는 ${asOf(data.time).replace(" 기준", "")}에 받은 값이에요.`, '<div class="act one"><button type="button" data-retry>다시 시도</button></div>')] : []),
      ...data.notices.map((n) => card(NOTICE[n.kind]?.[0] || "orange", NOTICE[n.kind]?.[1] || "알림", join(n.date && assetDay(n.date), n.amount && won(n.amount)), n.text))];
    const upcoming = [...data.upcoming].sort((a, b) => a.date.localeCompare(b.date));
    const above = (notices.length ? `<div class="notices">${notices.join("")}</div>` : "") + assets(data, stock) + sources(data);
    const middle = '<h2 class="events">달력<button type="button" class="today" hidden>오늘 보기</button></h2>'
      + `<div class="month"><button type="button" class="prev" aria-label="앞 달">${CARET}</button><h4></h4><button type="button" class="next" aria-label="다음 달">${CARET}</button></div>`
      + `<p class="home-total"></p><div class="week">${[..."일월화수목금토"].map((d) => `<i>${d}</i>`).join("")}</div><p class="home-legend"><span><i class="plan"></i>일정</span><span><i class="due"></i>지출 예정</span></p><div class="home-day"></div>`;
    const below = "<h2>지출 예정</h2>" + (upcoming.length ? rows(upcoming.map((u) => assetRow(assetText(u.name), join(`${assetDay(u.date)} (${weekday(u.date)})`, assetText(sourceName(u.source))), won(u.amount)))) : '<div class="empty">예정된 지출이 없어요</div>')
      + (data.proposals.length ? '<h2>정기 항목 제안</h2><div class="proposals"></div>' : "") + (unsorted(data).length ? '<h2>분류할 거래</h2><div class="unsorted"></div>' : "")
      + '<h2></h2><div class="home-spend"></div><h2></h2><div class="home-entries"></div>';
    // 달력은 달의 범위가 바뀔 때만 새로 만들고, 다시 그릴 때는 칸만 바꾼다. 그래서 1분마다 새 값을 받아도 넘기던 달이 끊기지 않는다.
    const range = `${months[0]} ${months.at(-1)} ${today.slice(0, 7)}`, same = drawn === range && page.contains(box);
    if (same) {
      const head = page.querySelector("h2.events"), day = page.querySelector(".home-day");
      while (head.previousSibling) head.previousSibling.remove();
      while (day.nextSibling) day.nextSibling.remove();
      head.insertAdjacentHTML("beforebegin", above);
      day.insertAdjacentHTML("afterend", below);
      box.querySelectorAll(".grid").forEach((node, i) => (node.innerHTML = grid(months[i], data)));
      turn(months.indexOf(view.month));
    } else page.innerHTML = above + middle + below;
    drawn = range;
    proposalList();
    unsortedList();
    const total = page.querySelector(".home-sum b:not(.none)");
    if (total) roll(total, "home-sum");
    if (!same) box = slider(months.map((month) => [Object.assign(document.createElement("div"), { className: "grid", innerHTML: grid(month, data) })]), page.querySelector(".week"),
      { fit: true, start: months.indexOf(view.month), change: turn, name: "home-months", feel: true, home: months.indexOf(today.slice(0, 7)) });
    if (!page.classList.contains("off") && scrollY !== y) scrollTo(0, y);
  };

  // 분류 고르기 상자. 고른 분류는 같은 이름의 거래에 모두 적용된다.
  const sort = ({ name, category }) => {
    const count = last.data.entries.filter((e) => !ASIDE[e.kind] && e.name === name).length;
    const sheet = Object.assign(document.createElement("div"), { className: "help-card home-sort" }), shut = () => sheet.remove();
    life.signal.addEventListener("abort", shut, { once: true });
    sheet.innerHTML = `<div class="card"><h3>${assetText(name)}<button type="button" class="close" aria-label="닫기">✕</button></h3><p>고른 분류를 이름이 같은 거래 ${count}건에 모두 적용해요</p><div class="tabs"></div></div>`;
    sheet.querySelector(".tabs").append(...last.data.categories.map((label) => Object.assign(document.createElement("button"), { type: "button", textContent: label, className: label === category ? "on" : "" })));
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
  const send = (body) => act(body).then((heard) => heard === true || toast(/^4/.test(heard) ? "그사이 내용이 바뀌어 처리하지 못했어요" : "답을 받지 못했어요. 바뀌지 않았으면 다시 눌러 주세요"));

  page.addEventListener("click", (event) => {
    const hit = (selector) => event.target.closest(selector);
    if (hit(".home-head .check")) {
      feelPress();
      view.minus = !view.minus;
      keep(MINUS, view.minus);
      return fill(last);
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
    const kind = hit("[data-kind-name]");
    if (kind) {
      feelSlide();
      Object.assign(view, { category: view.category === kind.dataset.kindName ? null : kind.dataset.kindName, count: STEP });
      return monthView();
    }
    const wider = hit("[data-more]")?.dataset.more;
    if (wider) {
      feelPress();
      view[wider] += STEP;
      return { count: monthView, proposals: proposalList, unsorted: unsortedList }[wider]();
    }
    const row = hit("[data-entry]");
    if (row) {
      feelPress();
      return sort(last.data.entries[+row.dataset.entry]);
    }
    const decide = hit("[data-decision]");
    if (decide) {
      feelPress();
      const asked = decide.closest("[data-proposal]");
      asked.querySelectorAll(".act button").forEach((button) => (button.disabled = true));
      send({ action: "proposal", id: last.data.proposals[+asked.dataset.proposal].id, decision: decide.dataset.decision })
        .then(() => asked.isConnected && asked.querySelectorAll(".act button").forEach((button) => (button.disabled = false)));
    }
  });
  return fill;
}

// @ts-nocheck
import "./wealth-view.css";
import { CALENDAR, CARET, CHECK, CHEVRON, assetCards, assetDay, assetMoney, assetRemember, assetRow, assetShares, assetSign, assetSum, assetText, assetUnits, assetView, assetWhole, dateSheet, hush } from "./asset-view";
import { briefs } from "./brief";
import { apart, daysIn, join, later, monthBefore, noticeCards, rows, seoulToday, short, spanKind, spanName, spanSheet, sum, wholeMonth, won } from "./home-view";
import { ASSET } from "../shared/account";
import { gaugeCard, indexInk } from "../shared/card";
import { INDEX_NAME, paint } from "../shared/chrome";
import { tone } from "../shared/format";
import { slider, tabLine } from "../shared/motion";
import { roll } from "../shared/roll";
import { descend, life } from "../shared/route";
import { DIMS, legend, nearest, onTap, shape } from "../shared/svg";
import { feelPress, feelSlide } from "../shared/telegram";
// 자산 조각. 자산 페이지의 글씨와 그림은 이 파일에 있고, 공개 화면(`asset.ts`)은 Worker가 계좌 요약이나 홈 값을 건넨 뒤에만 이 파일을 `import()`로 불러온다.
// 수익률과 배율의 그림 카드는 투자 조각(`asset-view.ts`)의 `assetCards`를, 금액과 기간의 글씨는 홈 조각(`home-view.ts`)의 것을 쓴다.

// 지출과 총자산의 그림 카드 세 장. 폭 `W`, 높이 `H`의 그림에서 위 `T`부터 아래 `B`까지, 왼쪽 `L`부터 오른쪽 `R`까지 선을 긋는다. 왼쪽에는 세로축 금액을 쓴다.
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
// HTML 속성에 쓰는 글.
const quoted = (text) => assetText(text).replaceAll('"', "&quot;");
const gapText = (v, more, less) => (v ? `${won(Math.abs(v))} ${v > 0 ? more : less}` : "같음");
// 상태 글씨. 앞 달보다 늘었으면 빨간색, 줄었으면 파란색으로 쓴다.
const tint = (box, v) => ["up", "down"].forEach((name, i) => box.querySelector(".state").classList.toggle(name, i ? v < 0 : v > 0));

// 그림이 다루는 기간(`scope`). `kind`는 달 전체(`month`), 날짜 하나(`day`), 고른 기간(`range`)이고, `from`부터 `to`까지다.
// 가로축의 날짜. 달은 1·10·20·30일을, 고른 기간은 처음과 끝, 그 사이를 셋으로 나눈 날짜를 쓴다. `X(n)`은 첫날에서 `n`일 뒤의 가로 자리다.
const dates = (svg, { kind, from, to }, X) => {
  const far = apart(from, to), ticks = kind === "range" ? [...new Set([0, 1, 2, 3].map((n) => Math.round(far * n / 3)))] : [0, 9, 19, 29];
  ticks.forEach((n) => svg.append(shape("text", { x: X(n), y: H - 8, "text-anchor": "middle", "font-size": 11, fill: DIMS }, kind === "range" ? assetDay(later(from, n)) : `${n + 1}일`)));
};

// 항목별 지출 카드. 기간의 지출(`list`)을 항목마다 더해 세로 막대 하나를 금액이 큰 순서로 왼쪽부터 세우고, 폭을 넘는 항목은 옆으로 밀어 본다. 막대를 누르면 그 항목의 금액과 비중을 쓰고, 다시 누르면 합계로 돌아간다.
const kindCard = (entries, view) => {
  const { box, svg, head } = gaugeCard("", W, H, "ledger-kinds"), spend = sum(entries, (e) => e.amount);
  const list = [...new Set(entries.map((e) => e.category))].map((name) => { const own = entries.filter((e) => e.category === name); return { name, count: own.length, amount: sum(own, (e) => e.amount) }; }).sort((a, b) => b.amount - a.amount);
  const picked = list.find((c) => c.name === view.category), high = Math.max(1, ...list.map((c) => c.amount));
  head(picked ? `${picked.name} ${picked.count}건 · ${(spend > 0 ? Math.max(0, picked.amount) / spend * 100 : 0).toFixed(1)}%` : "", won(picked ? picked.amount : spend), "막대를 누르면 그 항목의 금액을 봐요");
  const bars = Object.assign(document.createElement("div"), { className: `bars${picked ? " picked" : ""}` });
  bars.innerHTML = list.map((c) => `<button type="button" class="${c === picked ? "on" : ""}" data-kind-name="${quoted(c.name)}" aria-pressed="${c === picked}" aria-label="${quoted(c.name)} ${won(c.amount)}">`
    + `<span class="column"><small>${c.amount < 0 ? "−" : ""}${short(Math.abs(c.amount))}</small><i style="--share: ${Math.max(0, c.amount) / high}"></i></span><span class="label">${assetText(c.name)}</span></button>`).join("") || '<div class="empty">지출이 없어요</div>';
  bars.addEventListener("scroll", () => { view.left = bars.scrollLeft; }, { passive: true });
  svg.replaceWith(bars);
  return box;
};
// 지난달 비교 카드. 1일부터 더해 온 지출을 고른 달은 지수색 선, 앞 달은 회색 선으로 긋고, 이번 달은 오늘까지만 긋는다. 날짜 하나를 고르면 그 달의 선에서 그날까지를 견준다.
// 기간을 고르면 첫날부터 더해 온 지출을 바로 앞의 같은 길이와 견준다. 그림을 누르면 그날까지의 지출을 견준다. 첫 거래가 있는 달보다 앞은 견주지 않는다.
const paceCard = (data, scope, today) => {
  const { box, svg, head } = gaugeCard("", W, H, "ledger-pace"), long = scope.kind === "range", month = scope.from.slice(0, 7), past = monthBefore(month);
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
    head(old.length ? `${than}보다 ${gapText(now[at] - then, "더 씀", "덜 씀")}` : "", won(now[at]), `${long ? `${assetDay(start)}~${assetDay(later(start, at))}` : `${name} 1일~${at + 1}일`} 지출`);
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
    head(change ? `${named(last.at)}보다 ${gapText(change, "늘어남", "줄어듦")}` : "", won(one[shown]), join(one.at === current && stock?.items ? "지금" : named(one.at) + (monthly ? " 말" : ""), one.whole == null ? "은행 기록이 없어 투자자산만" : `투자자산 ${won(one.stocks)}`));
    tint(box, change);
  };
  const seen = monthly ? list.findIndex((m) => m.at === scope.from.slice(0, 7)) : list.findLastIndex((m) => m.at <= scope.to);
  paint(seen < 0 ? list.length - 1 : seen);
  onTap(svg, (x) => { feelSlide(); paint(nearest(xs, x)); });
  return box;
};

// 내 자산 절. 총자산을 큰 값으로 쓰고, 그 아래 자세히 보기 단추를 누르면 총자산을 이루는 항목마다 합계와 세부 이름, 세부 금액을 펼친다. 은행과 카드 값은 홈 값(`data`)에서, 증권 값은 계좌 요약(`stock`)에서 읽는다.
// 총자산은 은행 잔고, 증권 평가액, 증권 현금의 합이다. 카드 사용액은 출금될 때까지 은행 잔고에 남아 있으므로, 카드 사용액 빼기 단추를 켜면(`view.minus`) 총자산에서 뺀다.
// 증권 평가액은 지수마다 나누고, 대기자금(SGOV)은 증권 현금에 넣는다. 금액은 제목 오른쪽 단위 단추로 고른 단위(`view.unit`)로 쓰고, 다른 통화 금액은 요약을 만든 시각의 환율로 바꾼다.
// 계좌 요약이나 홈 값이 없으면 합계 자리에 그 사실을 쓰고, 받은 쪽의 항목만 둔다. 계좌 요약이 없으면 환율을 모르므로 원화로만 쓴다. `lost`는 홈 값을 받지 못했는지다.
const holding = (data, stock, lost, view) => {
  const unit = stock ? view.unit : "KRW", into = (v, currency) => (currency === unit ? v : unit === "KRW" ? v * stock.rate : v / stock.rate);
  const money = (v) => `${v < 0 ? "−" : ""}${assetMoney(v, unit)}`, total = (lines) => sum(lines, ([, v]) => v);
  const part = (name, lines, off) => `<div class="asset-part${off ? " off" : ""}"><strong><span>${name}</span><span>${money(total(lines))}</span></strong>`
    + lines.map(([label, v]) => `<small><span>${assetText(label)}</span><span>${money(v)}</span></small>`).join("") + "</div>";
  const bank = (data?.accounts || []).map((a) => [a.name, into(a.balance, "KRW")]), owed = (data?.cards || []).filter((c) => c.detail).map((c) => [c.name, into(c.unpaid, "KRW")]);
  const [name, other, failed] = stock ? ["은행", "증권", lost] : ["증권", "은행", stock === null];
  let figure = `<b class="none">${failed ? "합계 없음" : "합계 계산 중"}</b><span class="share">${failed ? `${name} 값을 받지 못해 ${other} 값만 보여요` : `${name} 값을 불러오고 있어요`}</span>`, tools = "", held = "";
  if (stock) {
    const worth = (list) => sum(list, (it) => into(it.value, it.currency)), of = (sector) => worth(stock.items.filter((it) => it.sector === sector));
    const shares = Object.entries(INDEX_NAME).map(([sector, name]) => [name, of(sector)]), stray = stock.items.filter((it) => it.sector !== "sgov" && !INDEX_NAME[it.sector]);
    if (stray.length) shares.push([stray.length > 1 ? "그 외" : stray[0].name, worth(stray)]);
    const cash = [["현금", into(stock.accounts.KRW?.cash || 0, "KRW")], ["달러", into(stock.accounts.USD?.cash || 0, "USD")], ["SGOV", of("sgov")]];
    if (data) figure = `<b>${money(total(bank) + total(shares) + total(cash) - (view.minus ? total(owed) : 0))}</b>`;
    tools = `<span class="tools">${data ? `<button type="button" class="check${view.minus ? " on" : ""}" aria-pressed="${view.minus}">${CHECK}<span>카드 사용액 빼기</span></button>` : ""}${assetUnits(unit)}</span>`;
    held = part("증권 평가액", shares) + part("증권 현금", cash);
  }
  return `<h2 class="asset-head">내 자산${tools}</h2>${assetSum(figure)}`
    + `<button type="button" class="asset-more" aria-expanded="${view.open}">${view.open ? "접기" : "자세히 보기"}${CARET}</button><div class="asset-parts"${view.open ? "" : " hidden"}>${data ? part("은행 잔고", bank) + part("출금 전 카드 사용액", owed, stock && view.minus) : ""}${held}</div>`;
};

// 그림 묶음의 범위. 총자산이면 지출과 총자산의 그림 세 장을, 지수면 그 지수의 수익률과 배율 그림 세 장을 보인다.
const SCOPES = { whole: "총자산", ...INDEX_NAME };
// 자산 페이지(`page`)를 그리는 함수를 돌려준다. `asset.ts`가 홈 값(`data`)과 계좌 요약(`stock`)으로 이 함수를 부른다. 계좌 요약은 받기 전이면 `undefined`, 받지 못했으면 `null`이고, `lost`는 홈 값을 받지 못했는지다.
// 맨 위에 두 지수의 투자 요약 카드를 두고, 내 자산과 은행·카드 알림, 그림 묶음, 상세 보유 종목, 투자 거래 내역과 거래 상세 내역을 여는 단추를 차례로 둔다.
export function assetPage(page) {
  // 금액 단위, 카드 사용액 빼기, 그림의 범위(`scope`)와 수익률 그림의 단추는 기기에 남긴다. 내 자산의 항목을 펼쳤는지(`open`), 범위마다 보고 있는 그림 카드(`card`), 지출 그림의 기간(`from`, `to`)과
  // 고른 항목(`category`), 막대 그림을 옆으로 민 거리(`left`), 수익률 그림에서 고른 날짜(`pin`)는 남기지 않고, 페이지를 1분마다 다시 그리는 동안만 쓴다.
  const FRESH = { category: null, left: 0 }, view = { ...assetView(), ...wholeMonth(seoulToday().slice(0, 7)), ...FRESH, open: false, card: {} }, pin = { day: null };
  const remember = () => assetRemember({ unit: view.unit, minus: view.minus, scope: view.scope, judge: view.judge, money: view.money, since: view.since });
  let last = null;
  const brief = briefs(page, ASSET, () => fill(last));
  // 지출과 총자산의 그림 카드와 그 아래 줄의 단추. 기간 단추는 세 그림과 거래 상세 내역 화면이 함께 쓰는 기간을 고르고, 항목을 고르면 그 항목의 거래를 거래 상세 내역 화면에서 여는 단추를 더한다.
  const spending = ({ data, stock }) => {
    const today = seoulToday(), { from, to } = view, span = { kind: spanKind(view), from, to }, spent = data.entries.filter((e) => e.kind === "spend" && e.date >= from && e.date <= to);
    const row = `<button type="button" class="since period">${CALENDAR}<span>${spanName(view, today)}</span></button>` + (view.category ? `<button type="button" class="since on" data-open="ledger" data-category="${quoted(view.category)}">${assetText(view.category)} 거래 보기</button>` : "");
    return { name: "money-charts", row, cards: [["항목별 지출", kindCard(spent, view)], [span.kind === "range" ? "앞 기간 비교" : "지난달 비교", paceCard(data, span, today)], ["총자산 변화", wealthCard(data, span, today, stock)]] };
  };
  // 지수(`index`)의 수익률과 배율 그림 카드와 그 아래 줄의 기준일 단추.
  // 배율 카드의 현재 배율은 그 지수 종목의 평가액(Worker가 실시간 체결가로 다시 평가한 값)으로 셈한 섹터 배율(지수 노출 ÷ 평가액 합)이다. 종목마다 지수 대비 배수(`multiple`)는 계좌 요약에 있다.
  const performing = ({ stock }, index) => {
    const own = stock.items.filter((item) => item.sector === index), capital = sum(own, (item) => item.value);
    const current = capital > 0 && own.every((item) => Number.isFinite(item.multiple)) ? sum(own, (item) => item.value * item.multiple) / capital : null;
    const base = stock.performance?.sectors?.[index], perf = base?.leverage ? { ...base, leverage: { ...base.leverage, current } } : base, days = perf?.returns?.days || [];
    const cards = assetCards(perf, index, { live: stock.live?.time || stock.time, futures: stock.live?.futures, rate: stock.rate }, pin, view, remember);
    const since = view.since ? days.filter((day) => day <= view.since).at(-1) || days[0] : days[0];
    return { name: "asset-cards", cards, row: days.length > 1 ? `<button type="button" class="since${view.since ? " on" : ""}" data-since="${since}" aria-label="수익률 기준일 바꾸기">${CALENDAR}<span>${assetDay(since)}</span></button>` : "" };
  };
  // 수익률 그림의 기준일을 고르는 달력 상자. 첫날부터 마지막 정산일까지의 거래일만 고를 수 있고, 고른 기준일은 두 지수가 함께 쓴다.
  // 기준점 메뉴의 최고점·최저점은 기준일을 첫날 뒤 지수(`returns.index`, 기초 ETF 1배 누적 수익률)의 종가가 가장 높은 날과 가장 낮은 날로, 시작점은 첫날로 옮긴다. 지수 값이 없으면 메뉴에 시작점만 둔다.
  const sinceSheet = (start) => {
    const { days, index = [] } = last.stock.performance.sectors[view.scope].returns, extreme = (better) => {
      const at = index.reduce((best, value, i) => (better(value, index[best]) ? i : best), 0);
      return () => ({ start: days[at], end: days[at] });
    };
    dateSheet({ title: "수익률 기준일", first: days[0], start, single: true, can: (day) => days.includes(day),
                menu: "기준점", resets: [...(index.length === days.length ? [["최고점", extreme((a, b) => a > b)], ["최저점", extreme((a, b) => a < b)]] : []), ["시작점", () => ({ start: days[0], end: days[0] })]],
                done: (picked) => { view.since = picked.start === days[0] ? null : picked.start; pin.day = null; remember(); charts(); } }, life.signal);
  };
  // 그림 묶음. 맨 위에 범위 단추를, 그 아래에 카드 이름 탭 줄(`tabLine`)과 그림 카드, 기간이나 기준일 단추를 둔다. 탭을 누르면 그 카드로 넘기고, 넘기면 보고 있는 카드의 탭을 고른 탭으로 쓴다.
  // 수익률과 배율 카드의 맥락 글씨(세션 이름과 기준 시각)는 카드에서 빼 탭 줄 아래 줄(`meta`)에 모으고, 보고 있는 카드의 글씨만 보인다. 배율 카드를 보는 동안에는 기준일 단추를 감추고 그 자리 높이만 남긴다.
  const charts = () => {
    const box = page.querySelector(".asset-charts"), { scope } = view, whole = scope === "whole", ready = whole ? last.data : last.stock;
    box.innerHTML = `<div class="scope" role="group" aria-label="그림의 범위">${Object.entries(SCOPES).map(([name, label]) => `<button type="button" data-scope="${name}"${name === scope ? ' class="on"' : ""} aria-pressed="${name === scope}">${label}</button>`).join("")}</div>`;
    const { name, cards, row } = ready ? (whole ? spending(last) : performing(last, scope)) : { cards: [] };
    if (!cards.length) {
      const failed = whole ? last.lost : last.stock === null;
      return box.insertAdjacentHTML("beforeend", `<p class="status">${ready ? "그림 값이 아직 없어요." : `${whole ? "은행" : "증권"} 값을 ${failed ? "받지 못했어요." : "불러오고 있어요."}`}</p>`);
    }
    const head = Object.assign(document.createElement("h2"), { className: "asset-tabs" }), meta = Object.assign(document.createElement("p"), { className: "issue-asof meta" });
    const mark = tabLine(head, cards.map(([label]) => label), (i) => track.go(i)), below = Object.assign(document.createElement("div"), { className: "since-row", innerHTML: row });
    box.append(head);
    const stamps = whole ? [] : cards.map(([, card]) => {
      const top = card.querySelector(".top:not(.title)"), ctx = top.querySelector(".ctx");
      top.remove();
      return meta.appendChild(ctx);
    });
    if (!whole) box.append(meta);
    let drawn = false;
    const { left } = view, track = slider(cards.map(([, card]) => [card]), box.lastElementChild, { start: Math.min(view.card[scope] || 0, cards.length - 1), name, feel: true, home: 0, change: (i) => {
      mark(i, drawn);
      drawn = true;
      stamps.forEach((ctx, j) => { ctx.hidden = i !== j; });
      below.classList.toggle("off", cards[i][0] === "배율");
      view.card[scope] = i;
    } });
    if (row) track.append(below);
    if (whole) track.querySelector(".bars").scrollLeft = left;
  };
  // 상세 보유 종목. 나스닥, 바이오 종목을 차례로 쓰고, 어느 지수에도 들지 않는 종목은 맨 끝에 둔다. 대기자금(SGOV)은 내 자산의 증권 현금에만 쓴다. 금액은 고른 단위로 쓰고, 다른 통화 금액은 요약을 만든 시각의 환율로 바꾼다.
  // 원화 단위에서 원화 취득가(`purchaseKrw`, 매수일 환율로 쌓은 값)가 있는 달러 종목은 평가액 − 원화 취득가로 환차손익을 넣은 손익과 손익률을 쓴다.
  const holdings = ({ items, rate }) => {
    const { unit } = view, into = (v, currency) => (currency === unit ? v : unit === "KRW" ? v * rate : v / rate), names = Object.keys(INDEX_NAME), place = ({ sector }) => (names.indexOf(sector) + 1 || names.length + 1);
    return items.filter((item) => item.sector !== "sgov").sort((a, b) => place(a) - place(b)).map((item) => {
      const value = into(item.value, item.currency), bought = unit === "KRW" && item.currency === "USD" && item.purchaseKrw > 0;
      const profit = bought ? value - item.purchaseKrw : into(item.profit, item.currency), ratio = bought ? value / item.purchaseKrw - 1 : item.rate;
      return assetRow(assetText(item.name), join(assetShares(item.quantity), INDEX_NAME[item.sector] || "배율 계산 제외"), assetMoney(value, unit),
        `<span class="${tone(profit)}">${assetSign(profit)}${assetMoney(profit, unit, true)} (${Math.abs(ratio * 100).toFixed(1)}%)</span>`);
    });
  };
  // 두 지수의 요약(`digests`)을 카드 하나에 쓴다. 한 줄 요약은 지수마다 한 줄이고, 카드의 때는 늦게 쓴 요약을 따른다.
  const told = (digests = {}) => {
    const list = Object.entries(INDEX_NAME).flatMap(([index, name]) => (digests[index] ? [{ name, ...digests[index] }] : []));
    return list.length && { name: "invest", title: "투자 요약", at: list.map((one) => one.at).sort().at(-1), lead: list.map((one) => one.lead).join("\n"),
      more: `<dl>${list.map((one) => `<div><dt>${one.name}</dt><dd>${assetText(one.text)}</dd></div>`).join("")}</dl>` };
  };
  const fill = (given) => {
    last = given;
    const { data, stock, lost } = given, list = stock ? holdings(stock) : [], today = seoulToday();
    if (view.from > today) Object.assign(view, FRESH, wholeMonth(today.slice(0, 7)));
    page.innerHTML = `${brief(told(data?.digests))}${holding(data, stock, lost, view)}${data ? noticeCards(data) : ""}<div class="asset-charts"></div>`
      + `<h2>상세 보유 종목</h2>${list.length ? rows(list) : `<p class="status">${stock ? "들고 있는 종목이 없어요." : stock === null ? "증권 값을 받지 못했어요." : "증권 값을 불러오고 있어요."}</p>`}`
      + `<button type="button" class="asset-trades" data-open="trades">투자 거래 내역${CHEVRON}</button><button type="button" class="asset-trades" data-open="ledger">거래 상세 내역${CHEVRON}</button>`;
    if (stock && data) roll(page.querySelector(".asset-sum b:not(.veiled)"), `total-sum-${view.unit}`);
    charts();
  };
  page.addEventListener("click", (event) => {
    const hit = (selector) => event.target.closest(selector), unit = hit("[data-unit]"), scope = hit("[data-scope]"), kind = hit("[data-kind-name]"), open = hit("[data-open]"), since = hit("[data-since]"), total = hit(".asset-sum");
    if (total) return hush(total);
    if (unit || hit(".asset-head .check")) {
      if (unit?.dataset.unit === view.unit) return;
      feelSlide();
      if (unit) view.unit = unit.dataset.unit; else view.minus = !view.minus;
      remember();
      return fill(last);
    }
    if (hit(".asset-more")) {
      feelPress();
      view.open = !view.open;
      return fill(last);
    }
    if (scope) {
      if (scope.dataset.scope === view.scope) return;
      feelSlide();
      view.scope = scope.dataset.scope;
      remember();
      paint(view.scope);
      return charts();
    }
    if (kind) {
      feelSlide();
      view.category = view.category === kind.dataset.kindName ? null : kind.dataset.kindName;
      return charts();
    }
    if (hit(".period")) {
      feelPress();
      return spanSheet(last.data, view, seoulToday(), (span) => { Object.assign(view, FRESH, span); charts(); });
    }
    if (since) {
      feelPress();
      return sinceSheet(since.dataset.since);
    }
    if (!open) return;
    feelPress();
    if (open.dataset.open === "trades") return descend({ trades: 1 });
    descend({ ledger: view.to.slice(0, 7) }, { spent: { from: view.from, to: view.to, category: open.dataset.category || null } });
  });
  return fill;
}

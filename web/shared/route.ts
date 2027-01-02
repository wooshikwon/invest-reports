// @ts-nocheck
import * as alertsScreen from "../pages/alerts";
import * as chatScreen from "../pages/chat";
import * as docScreen from "../pages/doc";
import * as doorScreen from "../pages/door";
import * as fileScreen from "../pages/file";
import * as itemScreen from "../pages/item";
import * as ledgerScreen from "../pages/ledger";
import * as linksScreen from "../pages/links";
import * as monthScreen from "../pages/month";
import * as newsScreen from "../pages/news";
import * as reportScreen from "../pages/report";
import * as stockScreen from "../pages/stock";
import * as tradesScreen from "../pages/trades";
import * as workoutScreen from "../pages/workout";
import { ASSET, GOAL, HOME, LIFE } from "./account";
import { backEdge, backward } from "./back";
import { INDEX, latest, masthead, pageName, paint, ticker, topGlass, unglos } from "./chrome";
import { clear } from "./dock";
import { listed, parts, reportPart, reportText, texts } from "./data";
import { locked } from "./device";
import { kept } from "./keep";
import { forget } from "./live";
import { unpress } from "./press";
import { cache, landed } from "./pull";
import { reach, scroller } from "./scroller";
import { tg } from "./telegram";
export let query = new URLSearchParams(location.search);
// 지수 단추로 고른 리포트는 주소의 `r`로 다시 연다. 텔레그램은 다시 연 뒤에도 처음 받은 `start_param`을 그대로 주므로 `r`을 먼저 읽는다.
// 홈 화면 바로가기는 `start_param` 없이 미니 앱을 열므로, 키가 없으면 리포트를 받기 전에 `r/index.json`에서 키를 정한다. 키는 지수 단추로 마지막에 고른 지수(`index`, 없으면 나스닥)의 가장 늦은 리포트다.
// 날짜가 붙은 키(`{YYYYMMDD}-{지수}`)는 이슈 화면에서만 그 리포트를 가리킨다. 다른 화면은 그 지수의 가장 늦은 리포트 키로 바꿔 쓰므로, 리포트 화면은 늘 지수의 가장 늦은 리포트를 그린다.
// 주소에 `issue`가 있으면 리포트 대신 그 번호의 이슈 하나를 보이는 이슈 화면을 그리고, `at`이 있으면 히스토리에서 그 날짜 항목을 고른다.
// 주소에 `stock`이 있으면 이슈 화면과 같은 틀에 그 티커의 종목 상세를 그린다.
// 주소에 `news`가 있으면 같은 틀에 그 ID의 종목 뉴스 기사를 그린다. `ticker`가 있으면 종목 상세에서 연 기사이고, 이전·다음 기사를 그 종목의 기사 목록에서 고른다.
// 주소에 `trades`가 있거나 집행 알림의 단추가 `start_param`으로 `trades-{지수}`를 주면 같은 틀에 그 지수의 거래 내역 화면을 그린다.
// 알림 단추로 연 화면은 그 지수의 최신 리포트 키를 `r`에, 지수를 `trades`에 적은 주소로 기록을 바꾼다.
// 봇 대화창 알림의 단추가 `start_param`으로 지수 키(`nasdaq`, `biotech`)를 주면 그 지수의 가장 늦은 리포트를 연다. 종목 뉴스 알림의 `news-{지수}`는 같은 리포트를 시장 페이지의 뉴스 탭으로 연다.
// 주소에 `alerts`가 있으면 같은 틀에 알림 화면을 그린다. 값이 `offers`면 제안 탭부터 보인다.
// 주소에 `links`가 있으면 같은 틀에 연결된 서버 화면을, `chat`이 있으면 대화 화면을 그린다.
// 주소에 `ledger`(YYYY-MM)가 있으면 같은 틀에 그 달부터 보이는 자산 상세 내역 화면을, `workout`이 있으면 그 번호의 운동 상세 화면을, `doc`이 있으면 그 번호의 목표 문서 화면을, `item`이 있으면 그 번호의 모음 항목 화면을, `file`이 있으면 문서에 붙인 그 번호의 파일 화면을 그린다.
const started = query.get("tgWebAppStartParam") || (tg && tg.initDataUnsafe && tg.initDataUnsafe.start_param) || "";
export const opened = started.replace(/^news-/, ""), news = opened !== started;
const INDEXES = ["nasdaq", "biotech"];
export let trades = INDEXES.find((index) => query.get("trades") === index || (!query.get("r") && opened === `trades-${index}`)) || "";
export let key = query.get("r") || (trades ? "" : opened);
export const report = document.getElementById("report");
// 세부 화면을 여는 주소의 이름.
const DEEP = ["issue", "stock", "trades", "news", "alerts", "links", "chat", "ledger", "month", "workout", "doc", "item", "file"];
// 미니 앱 안에서 다른 리포트로 옮기면 주소의 `r`을 바꿔 페이지를 다시 열므로 브라우저 기록이 하나씩 쌓인다. 기록마다 처음 연 리포트에서
// 몇 번 옮겨 왔는지(`depth`)를 `history.state`에 적는다. 옮기기 직전에 다음 깊이를 `sessionStorage`에 두고, 새 페이지가 그 값을 읽어 자기 기록에 적는다.
// 뒤로 가기로 돌아온 페이지는 자기 기록에 적힌 깊이를 그대로 쓴다. 지수 단추는 페이지를 다시 열지 않고 기록을 하나 더해 그 기록에 다음 깊이를 적는다.
// 리포트 화면과 종목 상세에서 옮겨 온 페이지와 종목 상세는 앞 화면의 리포트 키(`from`)도 같은 방법으로 자기 기록에 적는다. 이슈 화면과 거래 내역 화면, 뉴스 상세에서 옮겨 온 종목 상세 밖의 페이지는 빈 글자를 적는다.
export let depth = 0;
export let from = "";
export function initHistory() {
  depth = history.state?.depth ?? (+sessionStorage.getItem("depth") || 0);
  from = history.state?.from ?? (sessionStorage.getItem("from") || "");
  sessionStorage.removeItem("depth");
  sessionStorage.removeItem("from");
  history.replaceState({ ...history.state, depth, from }, "");
// 옮기기 직전의 화면 위치(`y`)도 자기 기록에 적는다. 브라우저는 리포트를 받아 그리기 전에 화면 위치를 되돌리려다 실패하므로, 되돌리기는 페이지가 맡는다.
  history.scrollRestoration = "manual";
}
// 이슈 화면(`issue`, `at`)과 종목 상세(`stock`, `session`), 거래 내역 화면(`trades`), 뉴스 상세(`news`, `ticker`), 알림 화면(`alerts`), 연결된 서버 화면(`links`), 대화 화면(`chat`), 자산 상세 내역 화면(`ledger`), 월 달력 화면(`month`), 운동 상세 화면(`workout`), 목표 문서 화면(`doc`), 모음 항목 화면(`item`), 파일 화면(`file`)은 `more`로 줄 때만 주소에 적고, 다른 리포트로 옮길 때는 지운다.
const address = (target, more) => {
  const params = new URLSearchParams(location.search);
  ["issue", "at", "stock", "session", "trades", "news", "ticker", "page", "alerts", "links", "chat", "talk", "ledger", "month", "workout", "doc", "item", "file"].forEach((name) => params.delete(name));
  Object.entries({ r: target, ...more }).forEach(([name, value]) => params.set(name, value));
  return params.toString();
};
// 바로가기 단추로 페이지를 열고 화면 위치를 옮긴 뒤 문서에 내는 이벤트 이름.
export const TURNED = "page-turned";
export const visit = (target, more = {}) => {
  history.replaceState({ ...history.state, y: scroller.scrollTop }, "");
  sessionStorage.setItem("depth", depth + 1);
  sessionStorage.setItem("from", (query.get("issue") || query.get("news") || trades) && !more.stock ? "" : key);
  location.search = address(target, more);
};
// 알림 화면(`alerts`)과 연결된 서버 화면(`links`), 대화 화면(`chat`), 자산 상세 내역 화면(`ledger`), 월 달력 화면(`month`), 운동 상세 화면(`workout`), 목표 문서 화면(`doc`), 모음 항목 화면(`item`), 파일 화면(`file`)은 문서를 다시 열지 않고 그 자리에서 그린다. 홈 값은 기기에 적지 않으므로, 문서를 다시 열면 홈 값을 새로 받을 때까지 기다려야 한다.
// 대화는 그 화면을 연 곳(`place`)을 함께 적어, 서버가 그곳에서 하던 대화를 이어 연다. 처음 보일 페이지(`page`), 문서에서 펼칠 장소(`spot`), 대화를 열자마자 보낼 말(`ask`)은 `state`로 기록에 적는다.
// 지금 보는 화면. `key`는 종류와 대상의 번호(`doc:7`)이고, 대상이 없는 화면은 종류(`home`)만 쓴다. `label`은 대화 목록에 쓰는 이름이다.
// 주소만으로 대상이나 이름을 알 수 없는 화면(목표와 모음의 쪽, 문서, 모음 항목)은 보이는 대상을 `stand`로 알린다.
const TABS = { [HOME]: "home", [GOAL]: "goal", [LIFE]: "life", [ASSET]: "invest" }, ITEMS = ["stock", "news", "workout", "file"];
let stood = null;
export const stand = (place) => { stood = place; };
const here = () => {
  const params = new URLSearchParams(location.search), { page = HOME, place } = history.state || {};
  if (params.get("chat")) return place;
  const deep = trades ? "trades" : DEEP.find((name) => params.get(name)), item = params.get(deep);
  if (stood && (deep ? stood.key === `${deep}:${item}` : page === GOAL)) return stood;
  const kind = deep || TABS[page] || "market";
  return { key: deep === "issue" ? `issue:${key}.${item}` : ITEMS.includes(deep) ? `${deep}:${item}` : kind, label: (deep ? document.getElementById("issue-bar").textContent : page).slice(0, 80) };
};
export const descend = (more, state = {}) => {
  history.replaceState({ ...history.state, y: scroller.scrollTop }, "");
  history.pushState({ depth: depth + 1, from: key, ...(more.chat ? { place: here() } : {}), ...state }, "", `?${address(key, more)}`);
  reshow(false);
};
// 앞 화면이 기록에 적은 것 하나를 읽고 지운다. 뒤로 가기로 돌아왔을 때 다시 쓰지 않는다.
export const taken = (name) => {
  const { [name]: value, ...rest } = history.state || {};
  if (value !== undefined) history.replaceState(rest, "");
  return value;
};
// 대화에서 바꾼 것(`view`, 서버 `changes.view`)을 볼 화면을 연다. 목표와 모음은 목표 탭의 그 쪽, 날짜는 홈 달력의 그날, 라이프는 식사나 사람 절이다.
export const reveal = ({ goal, doc, spot, item, shelf, day, life: part, ledger, alerts }) => {
  if (doc) return descend({ doc }, { spot: spot ?? null });
  if (item) return descend({ item });
  if (ledger) return descend({ ledger });
  if (alerts) return descend({ alerts });
  descend({}, part ? { page: LIFE, part } : day ? { page: HOME, day } : { page: GOAL, goal, shelf });
};
// 알림이 여는 화면. `view`는 주소의 `?` 뒤에 쓰는 값이고, 푸시를 눌러도 같은 값으로 문서를 연다. 비어 있으면 홈을 연다. 홈 값으로 그리는 화면은 그 자리에서 그리고, 시장과 거래 내역 화면은 문서를 다시 연다.
export const follow = (view) => {
  const more = Object.fromEntries(new URLSearchParams(view));
  if (!view) return descend({}, { page: HOME });
  if (more.chat || more.ledger) return descend(more, more.chat ? { place: undefined } : {});
  history.replaceState({ ...history.state, y: scroller.scrollTop }, "");
  sessionStorage.setItem("depth", depth + 1);
  sessionStorage.setItem("from", key);
  location.search = view;
};
export const fail = (message) => { report.innerHTML = `<p class="status">${message}</p>`; };
// 종목 상세는 리포트 대신 `r/stocks/{티커}.json`을 받아 그린다(`pages/stock.ts`). 거래 내역 화면은 리포트를 받지 않고 계좌 요약으로 그린다(`pages/trades.ts`).
export let symbol = query.get("stock");
// 한 화면이 받는 값과 거는 손길은 그 화면의 수명(`life`)에 묶는다. 화면을 바꾸면 수명을 끊어 앞 화면의 손길을 떼고, 늦게 받은 값으로 앞 화면을 그리지 않는다.
export let life = new AbortController();
// 뒤로 가기로 돌아온 화면이면 `returned`가 참이다. 처음 연 문서는 브라우저가 알려 주는 이동 종류로, 그 자리에서 다시 그린 화면은 기록 이동(`popstate`)인지로 정한다.
export let returned = performance.getEntriesByType("navigation")[0]?.type === "back_forward";
// 지수 단추와 뒤로 가기는 문서를 다시 열지 않고 그 자리에서 화면을 다시 그린다(`reshow`). 리포트 키와 깊이는 바뀐 기록에서 다시 읽는다.
// 앞 화면은 새 화면을 그리기 직전에 걷는다(`leave`). 지수 단추, 시세 줄, 바로가기 알약, 뒤로가기 단추와 뒤로 가기 띠, 말풍선, 그림 카드의 지수색 칠을 지우고,
// 실시간 값을 받는 곳을 비운 뒤 화면을 맨 위로 옮긴다.
export const leave = () => {
  stood = null;
  forget();
  unglos();
  unpress();
  document.querySelectorAll(".index-pick, .index-menu, .own-icons, .back-edge, .back-ring, button.back, body > .bubble").forEach((node) => node.remove());
  clear();
  document.getElementById("index-ink")?.ownerSVGElement.remove();
  document.documentElement.classList.remove("edging");
  masthead.classList.remove("stuck", "own", "plain");
  topGlass.classList.remove("off");
  report.classList.remove("flow");
  ticker.textContent = "";
  pageName.textContent = "";
  scroller.scrollTo(0, 0);
};
export const reshow = (back) => {
  life.abort();
  life = new AbortController();
  returned = back;
  query = new URLSearchParams(location.search);
  key = query.get("r") || opened;
  trades = INDEXES.find((index) => query.get("trades") === index) || "";
  symbol = query.get("stock");
  ({ depth = 0, from = "" } = history.state || {});
  present();
};
// 화면은 저마다 `mount(root, ctx)`로 본문 상자(`report`)에 그리고 `unmount()`로 걷는다. `ctx.signal`은 그 화면의 수명이다.
// 새 화면을 그리기 직전에 앞 화면을 걷고(`unmount`), 화면마다 같은 머리 상자와 바로가기를 걷은 뒤(`leave`) 새 화면을 그린다.
let screen = null;
const mount = (next, ctx) => {
  screen = next;
  return next.mount(report, { signal: life.signal, ...ctx });
};
// 본인만 보는 화면은 로그인하지 않은 홈 화면 앱에서는 로그인 상자로 그린다.
const personal = (next, title, ctx = {}) => (locked() ? mount(doorScreen, { title }) : mount(next, ctx));
// 리포트 화면이 아닌 화면은 머리 상자 대신 제목 띠를 쓰는 틀(`issue`)에 그린다.
const framed = () => !!(DEEP.some((name) => query.get(name)) || trades);
// 마지막으로 그린 리포트 화면의 값. 그 자리에서 다시 열면 `HOLD` 안에는 서버에 다시 묻지 않고 바로 그린다. 목록을 새로 받았으면(`relist`) 쓰지 않는다.
const HOLD = 10 * 60 * 1000;
let drawn = null;
export function present() {
  const { signal } = life;
  const ledger = query.get("ledger");
  const arrive = () => {
    screen?.unmount();
    screen = null;
    leave();
    document.documentElement.classList.toggle("issue", framed());
    paint(trades || symbol || ["issue", "news"].some((name) => query.get(name)) ? key.split("-")[1] : undefined);
    if (depth > 0 && !framed()) backEdge();
  };
  const dated = /^\d{8}-[a-z]+$/.test(key);
  const index = trades || (dated ? key.split("-")[1] : INDEX[key] ? key : INDEX[kept("index")] ? kept("index") : "nasdaq");
  (dated && query.get("issue") ? Promise.resolve(key) : listed.then((listing) => latest(listing, index))).then((found) => {
    if (!found) throw new Error("no report");
    // 주소의 `r`이 가장 늦은 리포트가 아니었으면 기록의 주소도 그 키로 바꿔, 다시 연 화면과 뒤로 가기가 같은 리포트를 연다.
    if (query.get("r") && query.get("r") !== found) {
      query.set("r", found);
      history.replaceState(history.state, "", `?${query}`);
    }
    key = found;
    if (trades) {
      arrive();
      if (!query.get("trades")) history.replaceState(history.state, "", `?r=${key}&trades=${trades}`);
      backward(["trades"], ASSET);
      return personal(tradesScreen, "거래 내역", { index: trades });
    }
    if (ledger) {
      arrive();
      backward(["ledger"], HOME);
      return personal(ledgerScreen, "자산 상세 내역", { month: ledger });
    }
    if (query.get("month")) {
      arrive();
      backward(["month"], HOME);
      return personal(monthScreen, "달력", { month: query.get("month") });
    }
    if (query.get("workout")) {
      arrive();
      backward(["workout"], LIFE);
      return personal(workoutScreen, "운동", { id: query.get("workout") });
    }
    if (query.get("doc")) {
      arrive();
      backward(["doc"], GOAL);
      return personal(docScreen, "문서", { id: query.get("doc") });
    }
    if (query.get("item")) {
      arrive();
      backward(["item"], GOAL);
      return personal(itemScreen, "모음", { id: query.get("item") });
    }
    if (query.get("file")) {
      arrive();
      backward(["file"], GOAL);
      return personal(fileScreen, "파일", { id: query.get("file") });
    }
    if (query.get("alerts")) {
      arrive();
      backward(["alerts"], "시장", "지수");
      return personal(alertsScreen, "알림");
    }
    if (query.get("links")) {
      arrive();
      backward(["links"], HOME);
      return personal(linksScreen, "연결된 서버");
    }
    if (query.get("chat")) {
      arrive();
      backward(["chat"], HOME);
      return personal(chatScreen, "대화", { talk: Number(query.get("talk")) || null });
    }
    // 뉴스 상세는 리포트 대신 뉴스 Worker의 기사를 받아 그린다(`pages/news.ts`).
    if (query.get("news")) {
      return newsScreen.newsArticle(query.get("news")).then((data) => {
        if (signal.aborted) return;
        arrive();
        mount(newsScreen, { data, ticker: query.get("ticker") || "" });
      });
    }
    if (symbol) {
      arrive();
      if (!/^[A-Z][A-Z.-]{0,9}$/.test(symbol)) throw new Error("bad symbol");
      return fetch(`r/stocks/${symbol}.json`, { cache }).then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
        .then((data) => mount(stockScreen, { data }));
    }
    // 리포트 화면은 요약 카드 값과 설명 세 절(`outlook`)을 받은 뒤 그리고, 이슈 과거 맥락은 그린 뒤 받아 붙인다. 이슈 화면은 이슈 과거 맥락을 받은 뒤 그리고 요약 카드 값은 받지 않는다.
    const issue = !!query.get("issue");
    return listed.then((listing) => {
      if (signal.aborted) return;
      if (drawn && !issue && drawn.key === found && drawn.listing === listing && Date.now() - drawn.at < HOLD) {
        arrive();
        return mount(reportScreen, drawn.given);
      }
      const history = reportPart(key, "history", listing).catch(() => null);
      const outlook = issue ? null : reportPart(key, "outlook", listing).catch(() => null);
      return Promise.all([reportText(found), issue ? null : reportPart(key, "cards", listing), issue ? history : null, outlook]).then(([body, cards, past, notes]) => {
        delete texts[found];
        delete parts[`${found}/history`];
        delete parts[`${found}/cards`];
        delete parts[`${found}/outlook`];
        if (signal.aborted) return;
        arrive();
        const given = { body, listing, cards, history: issue ? past : history, outlook: notes };
        if (!issue) drawn = { key: found, listing, at: Date.now(), given };
        mount(reportScreen, given);
      });
    });
  }).then(() => { if (returned && framed()) reach(history.state?.y, report, signal); }).catch(() => {
    if (signal.aborted) return;
    arrive();
    fail(query.get("news") ? "기사를 찾지 못했다." : symbol ? "종목을 찾지 못했다." : "리포트를 찾지 못했다.");
  }).finally(() => landed());
}
export function initRoute() {
  if (framed()) document.documentElement.classList.add("issue");
}
export function initPopstate() {
  addEventListener("popstate", () => reshow(true));
  // 다른 문서로 돌아갈 때 브라우저가 간직한 화면을 그대로 보이면, 단추가 적은 페이지(`land`)를 열도록 다시 그린다.
  addEventListener("pageshow", ({ persisted }) => { if (persisted && sessionStorage.getItem("land")) reshow(true); });
}

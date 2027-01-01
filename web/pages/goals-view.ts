// @ts-nocheck
import "./goals-view.css";
import { CARET, CHECK, assetRow, assetText } from "./asset-view";
import { GOAL } from "../shared/account";
import { briefText, briefs } from "./brief";
import { amount, bar, cells, dayText, dday, isTime, lineChart, pace, planned, shortDay } from "./goal-figures";
import { STEP, confirming, more, rows, sender, seoulToday } from "./home-view";
import { toast } from "../shared/motion";
import { life } from "../shared/route";
import { feelPress } from "../shared/telegram";
// 목표 조각. 목표 페이지의 글씨와 그림은 모두 이 파일과 홈의 목표 절이 함께 쓰는 그림(`goal-figures.ts`)에 있고, 공개 화면(`goals.ts`)은 Worker가 홈 값을 건넨 뒤에만 이 파일을 `import()`로 불러온다.
// 목표와 지표의 값, 할 일의 상태는 claude-svr의 home-agent가 정하고, 이 파일은 받은 값을 그리고 체크와 적은 값, 마침과 그만둠, 지우기를 보낸다. 목표는 대화에서 만든다.
const KIND = { steady: "꾸준히", finish: "끝내기", record: "기록", pile: "쌓기" }, CLOSED = { done: "마침", quit: "그만둠" };
const PLUS = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 3v10M3 8h10"/></svg>';
const TRASH = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2.8 4.4h10.4M6.2 4.4V3a.8.8 0 0 1 .8-.8h2a.8.8 0 0 1 .8.8v1.4M4.2 4.4l.5 8.2a1.1 1.1 0 0 0 1.1 1h4.4a1.1 1.1 0 0 0 1.1-1l.5-8.2M6.7 7v4M9.3 7v4"/></svg>';
const later = (day, n) => new Date(Date.parse(day) + n * 864e5).toISOString().slice(0, 10);
const named = ({ label, kind }) => assetText(label || KIND[kind]);
const isOpen = ({ state }) => state === "open", writes = ({ kind }) => kind === "record" || kind === "pile";

// 날짜 블록. 한 주가 세로 한 줄이고 월요일이 맨 위다. 한 날은 칠하고, 시작일 앞과 오지 않은 날은 테두리만 둔다. 주가 `WEEKS`보다 적으면 남은 자리를 오지 않은 날로 채운다.
const WEEKS = 20;
const blocks = ({ weeks, days }, { first, closed }, today) => {
  const until = closed || today, done = new Set(days);
  return `<div class="goal-days" role="img" aria-label="${weeks.length}주 동안 ${days.length}일">${Array.from({ length: Math.max(WEEKS, weeks.length) * 7 }, (_, i) => {
    const day = later(weeks[0].date, i);
    return `<i class="${[done.has(day) ? "on" : day < first || day > until ? "off" : "", day === today && !closed && "today"].filter(Boolean).join(" ")}"></i>`;
  }).join("")}</div>`;
};
// 할 일의 칸이 `MOST`개보다 많으면 막대로 그린다.
const MOST = 30;
const FIGURE = {
  steady: blocks,
  finish: ({ total, done }) => (total ? cells(total, done, MOST) : ""),
  record: (one) => (one.values.length > (one.target == null) ? lineChart(one) : ""),
  pile: ({ total, target, plan }) => bar(total / target, plan == null ? null : plan / target),
};
const change = ({ change: gap, unit }) => (gap == null ? "" : gap ? `처음보다 ${amount(Math.abs(gap), unit)} ${gap > 0 ? "늘어남" : isTime(unit) ? "단축" : "줄어듦"}` : "처음과 같음");
// 이름 오른쪽의 글씨. 끝내기는 남은 날, 꾸준히는 지난주, 기록은 처음과의 차이, 쌓기는 계획과의 차이다.
const SIDE = { steady: ({ weeks }) => (weeks.length > 1 ? `지난주 ${weeks.at(-2).count}일` : ""), finish: (_, { left }) => dday(left), record: change, pile: pace };
const none = (text) => `<b class="none">${text}</b>`, over = (value, whole) => `<b>${assetText(value)}</b> <small>/ ${assetText(whole)}</small>`;
const VALUE = {
  steady: ({ weeks, times }, { state }) => over(`${state === "open" ? "이번 주" : "마지막 주"} ${weeks.at(-1).count}`, `${times}일`),
  finish: ({ total, done }) => (total ? over(done, `${total}개`) : none("할 일 없음")),
  record: ({ values, unit }) => (values.length ? `<b>${assetText(amount(values.at(-1).value, unit))}</b>` : none("기록 없음")),
  pile: ({ total, target, unit }) => over(amount(total, isTime(unit) ? unit : ""), amount(target, unit)),
};
const remain = ({ last, left }) => (left == null ? "" : left > 0 ? `${dayText(last)}까지 ${left}일 남았어요` : left ? `기한이 ${-left}일 지났어요` : "오늘까지예요");
const upNext = ({ title, date }) => `다음: ${title}, ${dayText(date)}`;
// 그림 아래의 글씨. 이름 오른쪽에 남은 날을 쓰지 않는 지표에는 남은 날을 함께 쓴다. 쌓기와 꾸준히의 남은 날은 펼쳤을 때만 쓴다.
const FOOT = {
  steady: (one, goal, opened) => ["채운 칸은 한 날, 빈 칸은 하지 않은 날이에요", opened && remain(goal)],
  finish: ({ next, total }, { tasks, state }) => [next ? upNext(next) : isOpen({ state }) && tasks.some((task) => task.state === "missed") && "기한이 지난 할 일이 남았어요", !total && isOpen({ state }) && "할 일은 대화에서 더할 수 있어요"],
  record: (one, goal) => [remain(goal)],
  pile: ({ plan, unit }, goal, opened) => [plan != null && `흰 선은 ${isOpen(goal) ? "오늘" : "끝낸 날"}까지 계획한 ${amount(planned(plan), unit)}이에요`, opened && remain(goal)],
};
// 할 일 한 줄. 이름 아래에 할 날과 시각을, 되풀이하는 일은 규칙과 시각을 쓴다. 체크할 수 있는 일은 줄을 눌러 체크한다. 끝난 목표의 할 일은 누르지 못한다.
const task = ({ id, title, date, time, rule, state }, open) => {
  const when = [rule || (date && dayText(date)), time].filter(Boolean).join(" "), tail = state === "missed" ? (open ? "지남" : "안 함") : "", on = state === "done" ? " on" : "";
  const text = `<div><strong>${assetText(title)}</strong><small>${[assetText(when), tail && `<em>${tail}</em>`].filter(Boolean).join(" ")}</small></div>`;
  return open && state ? `<div class="asset-item goal-task${on}" role="checkbox" tabindex="0" aria-checked="${!!on}" data-task="${id}">${text}${CHECK}</div>` : `<div class="asset-item goal-task still${on}">${text}${on && CHECK}</div>`;
};
// 지난 기록의 줄. 기록과 쌓기는 날짜마다의 값을 늦은 것부터 쓰고, 진행 중인 목표에서는 누르면 고친다. 꾸준히는 지난주부터 주마다 한 날수를 쓴다.
const history = (one, open) => (writes(one)
  ? one.values.map(({ date, value }) => { const row = assetRow(dayText(date), "", assetText(amount(value, one.unit))); return open ? row.replace('"asset-item"', `"asset-item" role="button" tabindex="0" data-day="${date}"`) : row; }).reverse()
  : one.kind === "steady" ? one.weeks.slice(0, -1).map(({ date, count }) => assetRow(`${shortDay(date)} ~ ${shortDay(later(date, 6))}`, "", `${count}일`)).reverse() : []);

// 값을 적는 상자. 하루에 값 하나이고, 이미 적은 날짜(`day`)를 고르면 그 값을 고친다. 적은 값의 날짜를 바꾸면 새 날짜에 적은 뒤 앞 날짜의 값을 지운다. 단위가 초인 값은 시간, 분, 초로 나눠 적는다.
const CLOCK = [["시간", 3600], ["분", 60], ["초", 1]], TOP = 1e9;
const valueSheet = (one, day, act) => {
  const sheet = Object.assign(document.createElement("div"), { className: "help-card home home-note goal-sheet" }), { signal } = life, today = seoulToday(), units = isTime(one.unit) ? CLOCK : [[one.unit, 1]];
  sheet.innerHTML = `<div class="card"><h3>${day ? "기록 고치기" : "기록 적기"}<button type="button" class="close" aria-label="닫기">✕</button></h3><fieldset><div class="line"><label class="chip"><b></b><input type="date" max="${today}" aria-label="날짜"></label></div>`
    + `<div class="line">${units.map(([unit]) => `<label><input inputmode="decimal" autocomplete="off" enterkeyhint="done" maxlength="14" aria-label="${assetText(unit || "값").replaceAll('"', "&quot;")}"><span>${assetText(unit)}</span></label>`).join("")}</div>`
    + `${one.kind === "pile" ? "<p>그날 한 양을 모두 더해서 적어요.</p>" : ""}<p role="status" hidden></p><div class="act${day ? "" : " one"}">${day ? '<button type="button" class="remove">지우기</button>' : ""}<button type="button" class="send">저장</button></div></fieldset></div>`;
  const at = (name) => sheet.querySelector(name), date = at("[type=date]"), boxes = [...sheet.querySelectorAll("[inputmode]")], held = () => one.values.find((item) => item.date === date.value);
  let quit = () => {}, picked = day || today, base = "";
  const tell = (text) => { at("[role=status]").textContent = text; at("[role=status]").hidden = !text; };
  // 적은 값. 비었거나 수가 아니면 `null`이다.
  const read = () => {
    const texts = boxes.map((box) => box.value.replaceAll(",", "").trim());
    if (!texts.some(Boolean) || texts.some((text) => !/^(\d+(\.\d+)?)?$/.test(text))) return null;
    const value = texts.reduce((total, text, i) => total + text * units[i][1], 0);
    return value <= TOP ? value : null;
  };
  const wrote = () => JSON.stringify([date.value, boxes.map((box) => box.value)]);
  const paint = () => { date.previousSibling.textContent = dayText(date.value); at(".send").disabled = read() == null; };
  const put = (value) => { let left = value; boxes.forEach((box, i) => { const part = units.length === 1 ? left : i < 2 ? Math.floor(left / units[i][1]) : left; box.value = value == null || units.length > 1 && !part ? "" : `${part}`; left -= part * units[i][1]; }); };
  const room = () => Object.assign(sheet.style, { top: `${visualViewport.offsetTop}px`, height: `${visualViewport.height}px` });
  const shut = () => {
    quit();
    sheet.remove();
    signal.removeEventListener("abort", shut);
    visualViewport.onresize = visualViewport.onscroll = null;
  };
  const leave = () => {
    if (at("fieldset").disabled || wrote() === base) return shut();
    quit = confirming("저장하지 않고 닫을까요?", "", shut);
  };
  // 요청을 차례로 보낸다. 기다리는 동안에는 닫기 단추만 누를 수 있다. 상자를 이미 닫았으면 적지 못한 이유를 화면 아래에 띄운다.
  const send = async (list, failed) => {
    at("fieldset").disabled = true;
    for (const body of list) {
      const heard = await act({ action: "goal", measure: one.id, ...body });
      if (heard === true) continue;
      const why = heard === "404" ? "그사이 지운 기록이에요." : failed;
      at("fieldset").disabled = false;
      if (sheet.isConnected && heard !== "404") return tell(why);
      toast(why);
      return shut();
    }
    shut();
  };
  date.value = picked;
  put(held()?.value);
  paint();
  base = wrote();
  sheet.addEventListener("input", ({ target }) => {
    // 날짜는 비울 수 없으므로, 지우면 고르기 전 날짜로 되돌린다. 새로 적을 때 이미 적은 날짜를 고르면 그 값을 보인다.
    if (target === date) {
      picked = date.value ||= picked;
      if (!day && held()) put(held().value);
    }
    paint();
  });
  sheet.addEventListener("keydown", ({ key, target }) => { if (key === "Enter" && target.matches("[inputmode]")) target.blur(); });
  sheet.addEventListener("click", (event) => {
    const hit = (selector) => event.target.closest(selector);
    if (event.target === sheet || hit(".close")) return leave();
    // 컴퓨터의 브라우저는 날짜 칸의 글씨를 눌러도 고르는 판을 띄우지 않는다.
    if (event.target === date) return date.showPicker?.();
    if (!hit("button")) return;
    feelPress();
    if (hit(".send")) {
      if (day && wrote() === base) return shut();
      tell("저장하고 있어요.");
      return send([{ do: "value", date: date.value, value: read() }, ...(day && day !== date.value ? [{ do: "value-remove", date: day }] : [])], "저장하지 못했어요. 다시 눌러 주세요.");
    }
    quit = confirming("이 기록을 지울까요?", "", () => { tell("지우고 있어요."); send([{ do: "value-remove", date: day }], "지우지 못했어요. 다시 눌러 주세요."); });
  });
  signal.addEventListener("abort", shut);
  visualViewport.onresize = visualViewport.onscroll = room;
  document.body.append(sheet);
  room();
};

// 목표 페이지(`page`)를 그리는 함수(`fill`)와 목표 하나를 펼치는 함수(`pick`)를 돌려준다. `goals.ts`가 홈 값(`data`)으로 `fill`을 부른다. `feed.act(body)`는 요청을 서버에 보낸다.
export function goalPage(page, feed) {
  // 펼친 목표(`id`)와 거기서 고른 지표(`measure`)와 목록(`pane`), 보이는 줄 수(`count`), 끝난 목표를 펼쳤는지(`past`)는 기기에 남기지 않는다. 목표는 한 번에 하나만 펼친다.
  const FEW = 5, send = sender(feed.act), view = { id: 0, measure: 0, pane: "", count: FEW, past: false };
  let last = null;
  const goalOf = (id) => last.data.goals.find((goal) => goal.id === id), cardOf = (id) => page.querySelector(`.goal[data-goal="${id}"]`);
  const shownOf = (goal) => goal.measures.find((one) => one.id === view.measure) || goal.measures[0];
  const unfold = (id) => Object.assign(view, { id, measure: 0, pane: "", count: FEW });
  // 펼친 자리. 할 일과 지난 기록이 모두 있으면 탭으로 나눠 한 목록만 보인다. 기록과 쌓기는 목록 제목 오른쪽의 더하기 단추로 값을 적는다.
  const body = (goal, one) => {
    const open = isOpen(goal), past = history(one, open), lists = { ...(goal.tasks.length && { "할 일": goal.tasks.map((item) => task(item, open)) }), ...((past.length || open && writes(one)) && { "지난 기록": past }) }, names = Object.keys(lists);
    const name = names.includes(view.pane) ? view.pane : names[0], list = lists[name];
    const head = names.length > 1 ? `<div class="tabs panes">${names.map((title) => `<button type="button" data-pane="${title}"${title === name ? ' class="on"' : ""} aria-pressed="${title === name}">${title}</button>`).join("")}</div>` : `<mark>${name}</mark>`;
    return `<div class="goal-more">${name ? `<div class="head">${head}${name !== "할 일" && open && writes(one) ? `<button type="button" class="write" aria-label="기록 적기">${PLUS}</button>` : ""}</div>${list.length ? rows(list.slice(0, view.count)) + more(list, "count", view.count) : '<div class="empty">아직 기록이 없어요</div>'}` : ""}`
      + `<div class="ends">${open ? `<button type="button" data-state="quit">${CLOSED.quit}</button><button type="button" data-state="done"${one.reached && one.kind !== "steady" ? ' class="on"' : ""}>${CLOSED.done}</button>` : '<button type="button" data-state="open">다시 하기</button>'}<button type="button" class="remove" aria-label="목표 지우기">${TRASH}</button></div></div>`;
  };
  // 목표 카드. 접은 카드는 대표 지표를 보이고, 끝난 목표는 이름과 끝난 날만 보인다. 펼친 카드는 지표가 여럿이면 탭으로 고른 지표를 보인다.
  const card = (goal, today) => {
    const opened = view.id === goal.id, open = isOpen(goal), one = opened ? shownOf(goal) : goal.measures[0], many = opened && goal.measures.length > 1, foot = FOOT[one.kind](one, goal, opened).filter(Boolean);
    const side = open ? SIDE[one.kind](one, goal) : `${dayText(goal.closed)} ${CLOSED[goal.state]}`;
    return `<section class="goal${opened ? " open" : ""}" data-goal="${goal.id}"><div class="goal-face">${open && !many ? `<p class="goal-kind">${named(one)}</p>` : ""}`
      + `<button type="button" class="goal-name" aria-expanded="${opened}"><strong>${assetText(goal.name)}</strong><span>${assetText(side)}</span>${CARET}</button>`
      + (many ? `<div class="tabs kinds">${goal.measures.map((item) => `<button type="button" data-measure="${item.id}"${item === one ? ' class="on"' : ""} aria-pressed="${item === one}">${named(item)}</button>`).join("")}</div>` : "")
      + (open || opened ? `<p class="goal-value">${VALUE[one.kind](one, goal)}</p>${FIGURE[one.kind](one, goal, today)}${foot.map((text) => `<p class="goal-foot">${assetText(text)}</p>`).join("")}` : "") + `</div>${opened ? body(goal, one) : ""}</section>`;
  };
  const brief = briefs(page, GOAL, () => draw());
  const draw = () => {
    const { data } = last, today = seoulToday(), y = scrollY, open = data.goals.filter(isOpen), past = data.goals.filter((goal) => !isOpen(goal)), list = (some) => some.map((goal) => card(goal, today)).join("");
    const told = data.digests?.goals;
    page.innerHTML = `${brief(told && { name: "goals", title: "목표 요약", at: told.at, lead: told.lead, more: briefText(told.text) })}${data.goals.length ? "<h2>진행 중</h2>" : ""}${list(open) || `<div class="empty">${past.length ? "" : "아직 목표가 없어요<br>"}이루고 싶은 일을 대화에서 말하면 여기에 만들어요</div>`}`
      + (past.length ? `<h2><button type="button" class="goal-past" aria-expanded="${view.past}">끝난 목표 ${past.length}${CARET}</button></h2>${view.past ? list(past) : ""}` : "");
    if (!page.classList.contains("off") && scrollY !== y) scrollTo(0, y);
  };
  // 요청을 보내는 동안 그 카드의 단추를 막고, 답을 받으면 서버에 적힌 값으로 다시 그린다. 처리했으면 `true`를 돌려준다.
  const ask = (id, request) => {
    cardOf(id).querySelectorAll(".ends button").forEach((button) => (button.disabled = true));
    return send({ action: "goal", id, ...request }).then((heard) => { draw(); return heard === true; });
  };
  // 마치거나 그만둔 목표는 끝난 목표를 펼쳐 그 자리에서 보인다. 되돌린 목표도 옮겨 간 자리에서 보인다.
  const close = (id, state) => ask(id, { do: "edit", state }).then((done) => {
    if (!done) return;
    view.past ||= state !== "open";
    unfold(0);
    draw();
    cardOf(id)?.scrollIntoView({ block: "center" });
  });
  page.addEventListener("click", (event) => {
    const hit = (selector) => event.target.closest(selector), id = +hit(".goal")?.dataset.goal, measure = hit("[data-measure]"), pane = hit("[data-pane]"), state = hit("[data-state]"), ticked = hit("[data-task]"), day = hit("[data-day]");
    if (hit(".goal-past")) {
      feelPress();
      view.past = !view.past;
      return draw();
    }
    if (!id) return;
    if (measure || pane) {
      if ((measure || pane).classList.contains("on")) return;
      feelPress();
      Object.assign(view, measure ? { measure: +measure.dataset.measure, count: FEW } : { pane: pane.dataset.pane, count: FEW });
      return draw();
    }
    if (hit(".goal-face")) {
      feelPress();
      unfold(view.id === id ? 0 : id);
      return draw();
    }
    if (hit("[data-more]")) {
      feelPress();
      view.count += STEP;
      return draw();
    }
    const goal = goalOf(id);
    if (ticked) {
      if (ticked.classList.contains("busy")) return;
      feelPress();
      const done = !ticked.classList.contains("on");
      ticked.classList.add("busy");
      ticked.classList.toggle("on", done);
      return send({ action: "schedule", do: "check", id: +ticked.dataset.task, done }).then(() => ticked.isConnected && draw());
    }
    if (day || hit(".write")) {
      feelPress();
      return valueSheet(shownOf(goal), day?.dataset.day, feed.act);
    }
    if (state) {
      feelPress();
      return close(id, state.dataset.state);
    }
    if (!hit(".remove")) return;
    feelPress();
    confirming("이 목표를 지울까요?", `<p>적은 기록과 할 일도 함께 지우고 되돌릴 수 없어요.${isOpen(goal) ? " 기록을 남기려면 그만둠을 골라 주세요." : ""}</p>`, () => ask(id, { do: "remove" }));
  });
  return {
    fill: (given) => { last = given; draw(); },
    pick: (id) => { unfold(id); draw(); return cardOf(id); },
  };
}

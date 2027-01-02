// @ts-nocheck
import "./people-view.css";
import { assetRow, assetText } from "./asset-view";
import { PLUS, STEP, apart, confirming, more, rows, seoulToday, slashDay, until } from "./home-view";
import { homeHeld } from "../shared/homefeed";
import { toast } from "../shared/motion";
import { PLAIN } from "../shared/plain";
import { life } from "../shared/route";
import { feelPress } from "../shared/telegram";
// 라이프 페이지의 사람 절(`peoplePart`)과 사람 상자(`personSheet`). 라이프 조각(`life-view.ts`)만 이 파일을 쓴다.
// 만난 날과 다음 약속, 다음 생일, 정한 간격을 넘겼는지는 claude-svr의 home-agent가 정하고, 이 파일은 받은 값을 보이고 사용자가 고른 사람과 고친 칸을 보낸다. 모르는 날짜와 생일은 빈 글자다.
const dayText = (day, today) => (day.slice(0, 4) === today.slice(0, 4) ? slashDay(day) : day.replaceAll("-", "/"));
// 마지막으로 만난 날과 그 뒤로 지난 날수.
const lastText = (day, today) => { const n = apart(day, today); return `(${n > 1 ? `${n}일 전` : n ? "어제" : "오늘"})`; };
// 같은 이름인지 가리는 값. 띄어쓰기와 대소문자는 가리지 않는다.
const key = (name) => name.replace(/\s/g, "").toLowerCase();

// 사람 상자. 챙기는 사람(`person`)을 고치거나, `person`이 없으면 챙길 사람을 더한다. 만난 적 있는 사람(`others`)과 카카오톡 친구(`friends`)가 있으면 먼저 이름으로 찾아 고르거나 적은 이름을 그대로 쓰고, 둘 다 없으면 바로 이름을 적는다.
// 만난 적 있는 사람은 서버가 이름으로 찾으므로 고른 뒤에 이름을 바꾸지 못한다. 더할 때는 이름과 채운 칸만, 고칠 때는 바꾼 칸만 보낸다.
// 서버가 적지 못하면 상자를 그대로 두고 이유를 쓰고, 그사이 없어진 사람이면 상자를 닫는다. 적었으면 `saved(name)`을 부른다.
const NAME = 40, RELATION = 20, SOON = 30, DATES = 3;
const EVERY = [[14, "2주"], [30, "한 달"], [60, "두 달"], [90, "석 달"], [180, "반년"], [365, "1년"]];
const daysIn = (month) => new Date(Date.UTC(2028, +month, 0)).getUTCDate();
const two = (n) => `${n}`.padStart(2, "0");
const options = (count, unit) => Array.from({ length: count }, (_, i) => `<option value="${two(i + 1)}">${i + 1}${unit}</option>`).join("");
const personSheet = (person, { list, others, friends }, act, saved) => {
  const sheet = Object.assign(document.createElement("div"), { className: "help-card home home-note schedule-sheet person-sheet" }), { signal } = life, today = seoulToday(), able = !person && others.length + friends.length > 0;
  const paces = [...EVERY, ...(person?.every && !EVERY.some(([days]) => days === person.every) ? [[person.every, `${person.every}일`]] : [])].sort(([a], [b]) => a - b);
  const line = (name, label, more = "") => `<div class="line"><span>${label}</span><input name="${name}" ${PLAIN} enterkeyhint="done" aria-label="${label}"${more}></div>`;
  const known = !person ? "" : `<div class="line"><span>만난 날</span><p>${person.met.slice(0, DATES).map((day, i) => `${dayText(day, today)}${i ? "" : ` ${lastText(day, today)}`}`).join(", ") || "아직 기록이 없어요"}</p></div>`
    + (person.next ? `<div class="line"><span>약속</span><p>${dayText(person.next.date, today)}${person.next.time && ` ${person.next.time}`} ${assetText(person.next.title)}</p></div>` : "");
  sheet.innerHTML = `<div class="card"><h3>${person ? "챙기는 사람" : "챙길 사람 더하기"}<button type="button" class="close" aria-label="닫기">✕</button></h3><fieldset>`
    + `<div class="find" hidden><input name="find" maxlength="${NAME}" ${PLAIN} enterkeyhint="done" aria-label="이름 찾기" placeholder="이름을 찾거나 적어 주세요"><div class="found"></div></div>`
    + `<div class="facts">${known}${line("name", "이름", ` maxlength="${NAME}"`).replace("</div>", '<button type="button" class="wipe" aria-label="다른 사람 고르기">✕</button></div>')}${line("nicks", "별명", ' maxlength="240" placeholder="쉼표로 나눠요"')}${line("relation", "관계", ` maxlength="${RELATION}"`)}`
    + `<div class="line"><span>생일</span><label class="chip"><b></b><select name="month" aria-label="생일의 달"><option value="">없음</option>${options(12, "월")}</select></label><label class="chip"><b></b><select name="date" aria-label="생일의 날"></select></label><small>양력</small></div>`
    + `<p class="pace">만나고 싶은 간격</p><div class="tabs">${[["", "안 정함"], ...paces].map(([days, label]) => `<button type="button" data-every="${days}">${label}</button>`).join("")}</div></div><p role="status" hidden></p>`
    + `<div class="act${person ? "" : " one"}">${person ? '<button type="button" class="rest">챙기지 않기</button><button type="button" class="remove">지우기</button>' : ""}<button type="button" class="send">저장</button></div></fieldset></div>`;
  const at = (name) => sheet.querySelector(name), field = (name) => at(`[name="${name}"]`), get = (name) => field(name).value.trim();
  // 고른 친구나 만난 적 있는 사람(`chosen`)과 칸을 채운 때의 값(`start`). 사람을 고르는 동안(`finding`)에는 `start`가 없다.
  let every = null, chosen = {}, start = null, finding = able, quit = () => {};
  const read = () => ({ name: get("name"), nicks: get("nicks").split(",").map((name) => name.trim()).filter(Boolean), relation: get("relation"), every, birthday: get("month") && `${get("month")}-${get("date")}` });
  const tell = (text) => { at("[role=status]").textContent = text; at("[role=status]").hidden = !text; };
  const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  const taken = (name) => list.some((one) => one.id !== person?.id && [one.name, ...one.nicks].some((text) => key(text) === key(name)));
  // 보낼 수 없는 값의 안내.
  const flaw = ({ name, nicks }) => (nicks.some((nick) => nick.length > NAME) ? `별명은 ${NAME}자까지 적을 수 있어요.` : [name, ...nicks].some(taken) ? "이미 챙기는 사람의 이름이에요." : "");
  // 적은 글이 이름에 있는 사람. 아직 다 쓰지 않은 글자의 자음은 빼고 찾는다.
  const search = () => {
    const typed = get("find"), part = key(typed).replace(/[ㄱ-ㅎ]+$/, ""), held = taken(typed);
    const option = (name, side, attrs) => `<button type="button" ${attrs}><span>${assetText(name)}</span><small>${side}</small></button>`;
    const group = (title, found, attr, side) => { const hits = found.filter(({ name }) => key(name).includes(part)); return hits.length ? `<mark>${title}</mark>${hits.map((one) => option(one.name, side(one), `data-${attr}="${one.id}"`)).join("")}` : ""; };
    at(".found").innerHTML = (typed ? option(typed, held ? "이미 챙기는 사람이에요" : "이 이름으로 더하기", held ? "disabled" : "data-typed") : "")
      + group("만난 적 있는 사람", others, "other", ({ last }) => last && `${dayText(last, today)}에 만났어요`) + group("카카오톡 친구", friends, "friend", ({ birthday }) => birthday && `생일 ${birthday.replace("-", "/")}`);
    at(".found").scrollTop = 0;
  };
  const draw = () => {
    at(".find").hidden = !finding;
    at(".facts").hidden = at(".act").hidden = finding;
    if (finding) { tell(""); return search(); }
    const now = read(), bad = flaw(now), month = get("month"), count = daysIn(month || 1);
    if (field("date").length !== count) {
      const date = get("date");
      field("date").innerHTML = options(count, "일");
      field("date").value = date && +date <= count ? date : "01";
    }
    field("date").parentNode.hidden = !month;
    sheet.querySelectorAll(".chip").forEach(({ firstChild, lastChild }) => { firstChild.textContent = lastChild.selectedOptions[0].textContent; firstChild.classList.toggle("none", !lastChild.value); });
    sheet.querySelectorAll("[data-every]").forEach((button) => { const on = button.dataset.every === `${every ?? ""}`; button.classList.toggle("on", on); button.setAttribute("aria-pressed", on); });
    at(".wipe").hidden = !able;
    field("name").readOnly = !!chosen.other;
    at(".send").disabled = !now.name || !!bad;
    tell(bad);
  };
  const fill = ({ name = "", nicks = [], relation = "", birthday = "", every: days = null }) => {
    Object.entries({ name, nicks: nicks.join(", "), relation, month: birthday.slice(0, 2) }).forEach(([name, value]) => (field(name).value = value));
    every = days;
    finding = false;
    draw();
    if (birthday) field("date").value = birthday.slice(3);
    draw();
    start = read();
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
    if (at("fieldset").disabled || finding || same(read(), start)) return shut();
    quit = confirming("저장하지 않고 닫을까요?", "", shut);
  };
  // 요청 하나를 보낸다. 기다리는 동안에는 닫기 단추만 누를 수 있다. 상자를 이미 닫았으면 적지 못한 이유를 화면 아래에 띄운다.
  const send = (body, failed) => {
    at("fieldset").disabled = true;
    return act({ action: "person", ...body, ...(person && { id: person.id }) }).then((heard) => {
      if (heard === true || heard === "404") shut(); else at("fieldset").disabled = false;
      if (heard === true) return true;
      const why = heard === "404" ? (person ? "이미 지운 사람이에요." : "친구 목록이 바뀌었어요. 다시 골라 주세요.") : heard === "400" ? "이 이름이나 별명으로는 저장할 수 없어요." : failed;
      if (sheet.isConnected) tell(why); else toast(why);
      return false;
    });
  };
  const save = () => {
    const now = read(), body = Object.fromEntries(Object.entries(now).filter(([name, value]) => !same(value, start[name])));
    if (person && !Object.keys(body).length) return shut();
    tell("저장하고 있어요.");
    send(person ? { do: "edit", ...body } : { do: "add", ...(chosen.friend && { friend: chosen.friend }), name: now.name, ...body }, "저장하지 못했어요. 다시 눌러 주세요.").then((done) => done && saved(now.name));
  };
  sheet.addEventListener("input", draw);
  sheet.addEventListener("keydown", ({ key, target }) => { if (key === "Enter" && target.matches("input")) target.blur(); });
  sheet.addEventListener("click", (event) => {
    const hit = (selector) => event.target.closest(selector), pick = hit(".found button"), pace = hit("[data-every]");
    if (event.target === sheet || hit(".close")) return leave();
    if (!hit("button")) return;
    feelPress();
    if (pick) {
      const { other, friend } = pick.dataset;
      chosen = { other, friend };
      return fill(other ? others.find(({ id }) => `${id}` === other) : friend ? friends.find(({ id }) => id === friend) : { name: get("find") });
    }
    if (hit(".wipe")) { finding = true; return draw(); }
    if (pace) { every = +pace.dataset.every || null; return draw(); }
    if (hit(".send")) return save();
    if (hit(".rest")) {
      tell("저장하고 있어요.");
      return send({ do: "care", care: false }, "저장하지 못했어요. 다시 눌러 주세요.").then((done) => done && toast("더하기 단추에서 다시 고를 수 있어요"));
    }
    quit = confirming("이 사람을 지울까요?", "<p>함께한 식사와 일정은 남고, 다시 만나도 챙길지 묻지 않아요.</p>", () => { tell("지우고 있어요."); send({ do: "remove" }, "지우지 못했어요. 다시 눌러 주세요."); });
  });
  signal.addEventListener("abort", shut);
  visualViewport.onresize = visualViewport.onscroll = room;
  document.body.append(sheet);
  room();
  if (finding) draw(); else fill(person || {});
};

// 그 사람에게 가장 가까운 약속이나 생일. 약속은 언제든, 생일은 `SOON`일 안에 있을 때만 낸다.
const ahead = ({ next, turn }, today) => [next && { ...next, kind: "약속" }, turn && apart(today, turn) <= SOON && { date: turn, time: "", kind: "생일" }].filter(Boolean).sort((a, b) => `${a.date} ${a.time || "99"}`.localeCompare(`${b.date} ${b.time || "99"}`))[0];
// 정한 간격을 넘긴 사람, 가장 가까운 약속이나 생일이 있는 사람, 나머지의 차례로 놓는다. 나머지는 더한 순서다.
const ranked = (list, today) => { const rank = (one) => (one.due ? "0" : ahead(one, today)?.date || "9"); return [...list].sort((a, b) => rank(a).localeCompare(rank(b))); };
// 사람 한 줄. 이름 아래에 마지막으로 만난 날을, 오른쪽에 가장 가까운 약속이나 생일까지 남은 날과 그 날짜를 쓴다. 정한 간격보다 오래 만나지 못했으면 이름 옆에 배지를 단다.
const line = (one, today) => {
  const soon = ahead(one, today);
  return assetRow(`<span>${assetText(one.name)}</span>${one.due ? '<span class="badge">오랜만</span>' : ""}`, `<span>${one.last ? `${dayText(one.last, today)}에 만났어요 ${lastText(one.last, today)}` : "아직 만난 기록이 없어요"}</span>`, soon ? until(apart(today, soon.date)) : "", soon && `${soon.kind} ${dayText(soon.date, today)}${soon.time && ` ${soon.time}`}`)
    .replace('"asset-item"', `"asset-item" role="button" tabindex="0" data-person="${one.id}"`);
};
// 사람 절의 제목. 오른쪽 끝에 챙길 사람을 더하는 단추를 둔다.
export const PEOPLE_HEAD = `<h2 class="people-head">사람<button type="button" class="write" aria-label="챙길 사람 더하기">${PLUS}</button></h2>`;
// 사람 절을 라이프 페이지(`page`)의 `.people`에 그리는 함수를 돌려준다. `act`는 요청을 보내는 함수다(`homefeed.ts`).
export function peoplePart(page, act) {
  // 보이는 사람 수(`count`)는 기기에 남기지 않는다.
  let count = 5, people = null;
  const draw = () => {
    const today = seoulToday(), list = ranked(people.list, today);
    page.querySelector(".people").innerHTML = list.length ? rows(list.slice(0, count).map((one) => line(one, today))) + more(list, "people", count) : '<div class="empty">아직 챙기는 사람이 없어요</div>';
  };
  // 저장한 사람이 더 보기 아래에 있으면 화면이 그대로이므로 저장한 사실을 알린다.
  const saved = (name) => { if (!ranked(homeHeld().life.people.list, seoulToday()).slice(0, count).some((one) => one.name === name)) toast("저장했어요"); };
  page.addEventListener("click", (event) => {
    const hit = (selector) => event.target.closest(selector), wider = hit(".people [data-more]"), row = hit("[data-person]");
    if (!wider && !row && !hit(".people-head .write")) return;
    feelPress();
    if (!wider) return personSheet(row && people.list.find((one) => one.id === +row.dataset.person), people, act, saved);
    count += STEP;
    draw();
  });
  return (given) => {
    people = given;
    draw();
  };
}

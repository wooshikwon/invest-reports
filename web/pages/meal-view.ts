// @ts-nocheck
import "./meal-view.css";
import { assetRow, assetText } from "./asset-view";
import { STEP, card, drinkWeek, more, recordSheet, rows, sender, seoulToday, slashDay } from "./home-view";
import { feelPress } from "../shared/telegram";
import { viewer } from "../shared/viewer";
// 라이프 페이지의 식사와 술 절(`mealPart`)과 식사 상자(`mealSheet`). 라이프 조각(`life-view.ts`)이 쓰고, 식사 한 줄(`mealLine`)과 상자는 홈의 고른 날짜(`home-view.ts`)도 쓴다.
// 식사의 기록과 짐작, 물음은 claude-svr의 home-agent가 정하고, 이 파일은 받은 값을 보이고 사용자가 고른 답과 고친 기록을 보낸다. 모르는 사람과 술은 `null`이다.
const KINDS = { out: "외식", delivery: "배달", drink: "술자리", home: "집밥" };
const PLUS = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 3v10M3 8h10"/></svg>';
const GLASS = '<svg class="glass" viewBox="0 0 16 16" role="img" aria-label="술"><path d="M4 2.5h8l-.6 4.2a3.4 3.4 0 0 1-6.8 0ZM8 9.8v3.7M5.6 13.5h4.8M4.4 5.4h7.2"/></svg>';
const SHOT = '<svg viewBox="0 0 16 16" role="img" aria-label="사진"><path d="M2.5 5.4a1 1 0 0 1 1-1h1.9l1-1.6h3.2l1 1.6h1.9a1 1 0 0 1 1 1v6.2a1 1 0 0 1-1 1h-9a1 1 0 0 1-1-1Z"/><circle cx="8" cy="8.4" r="2.2"/></svg>';
const GUESS = '<span class="badge">추정</span>';
const at = ({ day, time }) => `${slashDay(day)}${time && ` ${time}`}`;

// 식사 상자의 칸. 술의 종류와 양은 마셨다고 고른 때만 보인다. 목록(`SPIRITS`)에 없는 종류를 적어 둔 식사는 그 종류도 단추로 보인다.
const SPIRITS = ["소주", "맥주", "막걸리", "와인", "위스키", "사케", "하이볼"];
const PEOPLE = 10, NAME = 20, POURS = 5;
const chips = (name, list) => `<div class="tabs ${name}">${list.map(([value, label]) => `<button type="button" data-value="${value}">${label}</button>`).join("")}</div>`;
const FORM = `<div class="facts">${chips("kinds", Object.entries(KINDS))}`
  + '<div class="line"><span>언제</span><label class="chip"><b></b><input type="date" aria-label="날짜"></label><label class="chip"><b></b><input type="time" aria-label="시각"></label></div>'
  + `<label class="line"><span>음식</span><input name="food" maxlength="60" autocomplete="off"></label><label class="line"><span>가게</span><input name="place" maxlength="60" autocomplete="off"></label>`
  + `<div class="line"><span>사람</span><input name="people" maxlength="240" autocomplete="off" aria-label="함께 먹은 사람" placeholder="쉼표로 나눠요">${chips("alone", [["alone", "혼자"]])}</div>`
  + `<div class="line"><span>술</span>${chips("drank", [["true", "마심"], ["false", "안 마심"]])}</div><div class="tabs spirits"></div><div class="pours"></div></div>`;
// 식사 상자. 식사(`meal`)를 고치거나, `meal`이 없으면 오늘의 식사를 새로 적는다. 종류를 골라야 저장한다. 고른 답을 다시 누르면 모름으로 돌아간다.
export const mealSheet = (meal, act) => recordSheet({
  action: "meal", name: "home-note meal-sheet", word: "식사를", title: meal ? `<span>식사${meal.guess ? GUESS : ""}</span>` : "식사 적기", record: meal, settled: meal && !meal.guess, body: FORM,
  open: (sheet, ready) => {
    const node = (selector) => sheet.querySelector(selector), field = (name) => node(`[name="${name}"]`), [day, time] = sheet.querySelectorAll(".chip input");
    let { kind = "", drank = null } = meal || {}, alone = meal?.people?.length === 0, drinks = (meal?.drinks || []).map((one) => ({ ...one }));
    const people = () => field("people").value.split(",").map((name) => name.trim()).filter(Boolean);
    const spirits = [...new Set([...SPIRITS, ...drinks.map((one) => one.kind)])];
    node(".spirits").innerHTML = spirits.map((name, i) => `<button type="button" data-value="${i}">${assetText(name)}</button>`).join("");
    const pours = () => {
      node(".pours").innerHTML = drinks.map((one, i) => `<label><span>${assetText(one.kind)}</span><input data-pour="${i}" maxlength="20" autocomplete="off" placeholder="양"></label>`).join("");
      node(".pours").querySelectorAll("input").forEach((input, i) => (input.value = drinks[i].amount));
    };
    const paint = () => {
      const mark = (name, chosen) => node(`.${name}`).querySelectorAll("button").forEach((button) => { const on = chosen(button.dataset.value); button.classList.toggle("on", on); button.setAttribute("aria-pressed", on); });
      mark("kinds", (value) => value === kind);
      mark("alone", () => alone);
      mark("drank", (value) => value === String(drank));
      mark("spirits", (value) => drinks.some((one) => one.kind === spirits[value]));
      node(".spirits").querySelectorAll("button:not(.on)").forEach((button) => (button.disabled = drinks.length >= POURS));
      node(".spirits").hidden = node(".pours").hidden = drank !== true;
      day.previousSibling.textContent = slashDay(day.value);
      time.previousSibling.textContent = time.value || "시각";
      time.previousSibling.classList.toggle("none", !time.value);
    };
    day.value = meal?.day || seoulToday();
    day.max = seoulToday();
    time.value = meal?.time || "";
    ["food", "place"].forEach((name) => (field(name).value = meal?.[name] || ""));
    field("people").value = (meal?.people || []).join(", ");
    pours();
    paint();
    let picked = day.value;
    sheet.addEventListener("input", ({ target }) => {
      // 날짜는 비울 수 없으므로, 지우면 고르기 전 날짜로 되돌린다.
      if (target === day) picked = day.value ||= picked;
      if (target.name === "people") alone = false;
      if (target.dataset.pour) drinks[target.dataset.pour].amount = target.value;
      paint();
      ready();
    });
    sheet.addEventListener("click", ({ target }) => {
      // 컴퓨터의 브라우저는 날짜와 시각 칸의 글씨를 눌러도 고르는 판을 띄우지 않는다.
      if (target === day || target === time) return target.showPicker?.();
      if (target.matches(".photo img") && target.src) return viewer(target);
      const button = target.closest(".facts button"), group = button?.parentNode.classList, value = button?.dataset.value;
      if (!button) return;
      if (group.contains("kinds")) kind = value;
      if (group.contains("alone") && (alone = !alone)) field("people").value = "";
      if (group.contains("drank")) drank = String(drank) === value ? null : value === "true";
      if (group.contains("spirits")) {
        const name = spirits[value];
        drinks = drinks.some((one) => one.kind === name) ? drinks.filter((one) => one.kind !== name) : [...drinks, { kind: name, amount: "" }];
        pours();
      }
      paint();
      ready();
    });
    return {
      read: () => ({ day: day.value, time: time.value, kind, place: field("place").value.trim(), food: field("food").value.trim(), people: alone ? [] : people().length ? people() : null,
        drank, drinks: drank ? drinks.map((one) => ({ kind: one.kind, amount: one.amount.trim() })) : [] }),
      able: () => !!kind,
      flaw: () => (people().length > PEOPLE || people().some((name) => name.length > NAME) ? `사람은 ${PEOPLE}명까지, 이름은 ${NAME}자까지 적을 수 있어요.` : ""),
    };
  },
}, act);

// 식사 한 줄. 가게와 음식 아래에 때(`when`)와 함께 먹은 사람을 쓰고, 술을 마셨거나 사진이 있으면(`shot`) 오른쪽에 그림으로 보인다. 가게와 음식을 모르면 식사의 종류를 쓴다. 서버가 짐작한 식사에는 추정 배지를 단다.
export const mealLine = (meal, when = meal.time, shot = "") => assetRow(`<span>${assetText([meal.place, meal.food].filter(Boolean).join(" ") || KINDS[meal.kind])}</span>${meal.guess ? GUESS : ""}`,
  `${when && `<time>${when}</time>`}${meal.people ? `<span>${assetText(meal.people.join(", ") || "혼자")}</span>` : ""}`, (meal.drank ? GLASS : "") + shot)
  .replace('"asset-item"', `"asset-item" role="button" tabindex="0" data-meal="${meal.id}"`);
// 식사와 술 절의 제목. 오른쪽 끝에 식사를 새로 적는 단추를 둔다.
export const MEAL_HEAD = `<h2 class="meal-head">식사와 술<button type="button" class="write" aria-label="식사 적기">${PLUS}</button></h2>`;
// 식사와 술 절을 라이프 페이지(`page`)의 `.meals`에 그리는 함수를 돌려준다. 이번 주 술 마신 날수와 요일, 답을 기다리는 물음, 최근 식사를 차례로 둔다. `act`는 요청을 보내는 함수다(`homefeed.ts`).
export function mealPart(page, act) {
  // 보이는 물음 수(`asks`)와 식사 수(`meals`)는 기기에 남기지 않는다.
  const count = { asks: 2, meals: 5 }, send = sender(act);
  let list = [], drink = null;
  const draw = () => {
    const asks = list.filter((meal) => meal.ask), node = page.querySelector(".meals");
    node.innerHTML = !list.length ? '<div class="empty">아직 기록이 없어요</div>' : `<div class="life-sum"><b>${drink.count}일</b><span>이번 주에 술 마신 날</span></div>${drinkWeek(drink.days, seoulToday())}`
      + (asks.length ? `<div class="asks">${asks.slice(0, count.asks).map((meal) => card("orange", "식사 확인", at(meal), meal.ask.text, `<div class="act picks">${meal.ask.choices.map((choice) => `<button type="button" data-ask="${list.indexOf(meal)}">${assetText(choice)}</button>`).join("")}</div>`)).join("")}${more(asks, "asks", count.asks)}</div>` : "")
      + `<mark>최근 식사</mark>${rows(list.slice(0, count.meals).map((meal) => mealLine(meal, at(meal), meal.photos.length ? SHOT : "")))}${more(list, "meals", count.meals)}`;
  };
  page.addEventListener("click", (event) => {
    const hit = (selector) => event.target.closest(selector), wider = hit(".meals [data-more]"), row = hit("[data-meal]"), answer = hit("[data-ask]"), write = hit(".meal-head .write");
    if (!wider && !row && !answer && !write) return;
    feelPress();
    if (wider) {
      count[wider.dataset.more] += STEP;
      return draw();
    }
    if (!answer) return mealSheet(row && list.find((meal) => meal.id === row.dataset.meal), act);
    const buttons = answer.parentNode.querySelectorAll("button");
    buttons.forEach((button) => (button.disabled = true));
    send({ action: "answer", id: list[answer.dataset.ask].ask.id, choice: answer.textContent }).then(() => buttons.forEach((button) => (button.disabled = false)));
  });
  return (meals) => {
    ({ list, drink } = meals);
    draw();
  };
}

// @ts-nocheck
import { EVENT_HELP, explain } from "../shared/help";
import { glide, homing, slider } from "../shared/motion";
import { life, report, visit } from "../shared/route";
import { feelPress } from "../shared/telegram";
// 이벤트 캘린더를 발표가 주가에 닿는 거래일마다 한 장으로 모아 넘기는 묶음으로 바꾸고, 위에 날짜 띠를 둔다.
// 날짜 띠에는 리포트 날짜 뒤 35일까지 이벤트가 있는 날짜와 리포트 날짜를 두고, 리포트 날짜 전에는 `build.py`가 넣은 지난 이벤트의 날짜를 모두 둔다.
// 거래일은 `build.py`가 소제목에 단 `data-day`를 쓰고, 35일 뒤 이벤트는 지운다. 예측과 예측과 일정 카드도 같은 거래일에 일정을 둔다. 처음에는 리포트 날짜를 보여 주고,
// 그날 이벤트가 없으면 빈 안내 한 줄을 둔다. 날짜를 누르면 그 날짜의 장으로 넘어가고, 다른 날짜를 보는 동안 절 제목 줄에 뜨는 "오늘 보기" 단추를 누르면 리포트 날짜의 장으로 넘어간다. 이벤트는 소제목과 갈래 블록을 늘 펼쳐 둔다.
export function events(date, listing) {
  const head = [...report.querySelectorAll("h2")].find((h) => h.textContent.trim() === "이벤트 캘린더");
  if (!head) return;
  head.classList.add("events");
  const shift = (day, n) => new Date(Date.parse(day) + n * 864e5).toISOString().slice(0, 10);
  const last = shift(date, 35);
  const groups = new Map([[date, []]]);
  // 첫 소제목 앞의 노드는 그대로 두고, 소제목부터 다음 소제목 앞까지는 그 소제목의 날짜 묶음에 넣는다.
  let group;
  for (let node = head.nextElementSibling; node && node.tagName !== "H2";) {
    const next = node.nextElementSibling;
    if (node.tagName === "H3") {
      const day = node.dataset.day;
      group = day <= last ? groups.get(day) || groups.set(day, []).get(day) : null;
    }
    if (group) group.push(node); else if (group === null) node.remove();
    node = next;
  }
  const days = [...groups.keys()].sort();
  if (!groups.get(date).length) {
    groups.get(date).push(Object.assign(document.createElement("div"), { className: "empty", textContent: "오늘 예정된 이벤트가 없습니다" }));
  }
  // 날짜 위 별: `build.py`가 소제목에 단 `data-level`을 세어, 중요도 높음과 보통은 지수색 별, 낮음은 회색 별로 그린다.
  const marks = (nodes) => {
    const levels = nodes.filter((node) => node.tagName === "H3" && node.dataset.level)
      .map((node) => (node.dataset.level === "low" ? "low" : "key"));
    const order = ["key", "low"].filter((level) => levels.includes(level));
    const dot = (level) => `<span class="lv-${level}"></span>`;
    const inner = levels.length > 5
      ? order.map((level) => dot(level) + `<em>${levels.filter((l) => l === level).length}</em>`).join("")
      : order.flatMap((level) => levels.filter((l) => l === level).map(dot)).join("");
    return `<i>${inner}</i>`;
  };
  const bar = document.createElement("div");
  bar.className = "days";
  bar.innerHTML = '<div class="strip"></div>';
  const strip = bar.firstChild;
  days.forEach((day) => {
    const [, m, d] = day.split("-");
    const button = document.createElement("button");
    button.innerHTML = `${marks(groups.get(day))}<b>${m}/${d}</b><small>${day === date ? "오늘" : "일월화수목금토"[new Date(day).getUTCDay()]}</small>`;
    strip.appendChild(button);
  });
  // 띠를 i번 날짜 상자가 화면 가운데에 오는 위치로 옮긴다. `now`면 바로 옮기고, 아니면 `glide`로 미끄러뜨린다. 띠에 손을 대면 미끄러뜨리기를 멈춘다.
  // 날짜를 눌러 장이 여러 장을 지나가는 동안에는 지나가는 날짜마다 띠를 옮기지 않고, 누른 날짜로만 옮긴다.
  // 처음에는 리포트 날짜의 장을 보이고, 처음 항목으로 돌릴 때(`motion.ts` `homing`)도 그 장으로 돌아간다.
  const first = Math.max(0, days.indexOf(date));
  // 보고 있는 날짜의 상자는 폭이 다른 상자(`unit`)의 두 배이고 폭을 바꾸는 동안에도 띠가 갈 곳이 같도록, 가운데 위치는 i번 상자가 보고 있는 날짜가 된 뒤의 자리로 셈한다.
  let seen = first, aim = null, sliding = null, unit = 0;
  const reach = (i, now = false) => {
    sliding?.();
    const center = strip.offsetLeft + i * (unit + parseFloat(getComputedStyle(strip).columnGap)) + unit;
    const left = Math.max(0, Math.min(bar.scrollWidth - bar.clientWidth, center - bar.clientWidth / 2));
    if (now) bar.scrollLeft = left;
    else sliding = glide(bar.scrollLeft, left, (x) => (bar.scrollLeft = x), () => (sliding = null));
  };
  bar.addEventListener("touchstart", () => { sliding?.(); sliding = null; }, { passive: true });
  // 절 제목 줄 오른쪽 끝의 "오늘 보기" 단추는 리포트 날짜를 고르고, 리포트 날짜를 보는 동안에는 숨긴다. 절 제목 글자 뒤에는 물음표 단추를 둔다. 절 제목의 글자는 `data-title`에 남긴다.
  const today = Object.assign(document.createElement("button"), { type: "button", className: "today", textContent: "오늘 보기" });
  today.addEventListener("click", () => { feelPress(); choose(first); });
  head.dataset.title = head.textContent.trim();
  head.append(today, explain("이벤트 캘린더", EVENT_HELP));
  const change = (i) => {
    today.hidden = i === first;
    [...strip.children].forEach((button, j) => button.classList.toggle("on", i === j));
    seen = i;
    if (aim === null) reach(i); else if (aim === i) aim = null;
  };
  // 날짜 상자는 가장 넓은 상자의 폭(`--day`)으로 맞추고, 띠를 보고 있는 날짜나 누른 날짜(`aim`)로 바로 옮긴다. 띠가 미끄러지는 중이면 그 날짜로 다시 미끄러뜨린다.
  const fill = () => {
    strip.style.removeProperty("--day");
    unit = Math.max(...[...strip.children].map((button) => button.getBoundingClientRect().width));
    strip.style.setProperty("--day", `${unit}px`);
    reach(aim ?? seen, !sliding);
  };
  const rail = Object.assign(document.createElement("div"), { className: "days-rail" });
  rail.append(bar);
  head.after(rail);
  const box = slider(days.map((day) => groups.get(day)), rail, { fit: true, start: first, change, name: "events", area: head, feel: true, home: first });
  box.prepend(rail);
  // 묶음이 처음 장으로 돌아가면 날짜 띠도 미끄러뜨리지 않고 리포트 날짜로 바로 옮긴다.
  homing(box, () => { aim = null; reach(first, true); });
  const resize = new ResizeObserver(fill);
  resize.observe(box);
  life.signal.addEventListener("abort", () => resize.disconnect());
  // 소제목마다 그 소제목과 다음 소제목 앞까지의 노드를 이벤트 상자 하나에 담는다.
  box.querySelectorAll(".slide > h3").forEach((h3) => {
    const event = Object.assign(document.createElement("div"), { className: "event" });
    h3.before(event);
    let node = h3.nextElementSibling;
    event.appendChild(h3);
    while (node && node.tagName !== "H3") {
      const next = node.nextElementSibling;
      event.appendChild(node);
      node = next;
    }
  });
  // 이벤트마다의 갈래 표(`build.py` `mark_events`)는 갈래마다 블록 하나인 묶음(`.branches`)으로 바꿔 그린다. 블록 첫 줄에 갈래 이름과 확률, 확률 변화를 쓰고 그 아래에 전개 예상을 쓰며,
  // 오늘과 이후 이벤트는 블록 바탕을 왼쪽부터 확률만큼(`--p`) 칠하고, 확률이 가장 높은 갈래 블록에 `top`을 단다.
  // 지난 이벤트(`judged`)는 실제 갈래 블록에 `hit`을 달아 갈래 이름 뒤에 "실제" 표식을, 전개 예상 아래에 실제 전개를 두고, 나머지 블록에는 `miss`를 단다.
  box.querySelectorAll("table.events").forEach((table) => {
    const judged = table.classList.contains("judged");
    const list = Object.assign(document.createElement("div"), { className: judged ? "branches judged" : "branches" });
    const rows = [...table.querySelectorAll("tbody tr")].map((row) => [row, parseFloat(row.querySelector(".chance")?.textContent)]);
    const top = Math.max(...rows.map(([, chance]) => chance).filter((chance) => !isNaN(chance)));
    rows.forEach(([row, chance]) => {
      const [name, odds, next] = row.cells, hit = row.classList.contains("hit");
      const block = list.appendChild(Object.assign(document.createElement("div"), { className: "branch" }));
      block.classList.toggle("top", !judged && chance === top);
      block.classList.toggle("hit", hit);
      block.classList.toggle("miss", judged && !hit);
      if (!isNaN(chance)) block.style.setProperty("--p", `${chance}%`);
      if (row.dataset.result) block.dataset.result = row.dataset.result;
      const line = block.appendChild(Object.assign(document.createElement("div"), { className: "line" }));
      const label = line.appendChild(Object.assign(document.createElement("span"), { className: "name" }));
      label.append(...name.childNodes);
      if (hit) label.append(Object.assign(document.createElement("span"), { className: "real", textContent: "실제" }));
      const value = line.appendChild(Object.assign(document.createElement("span"), { className: "chance" }));
      odds.querySelector("br")?.remove();
      value.append(...odds.childNodes);
      const outcome = next.querySelector(".outcome");
      outcome?.remove();
      const text = block.appendChild(Object.assign(document.createElement("p"), { className: "next" }));
      text.append(...next.childNodes);
      if (outcome) {
        const real = block.appendChild(Object.assign(document.createElement("p"), { className: "outcome" }));
        if (outcome.firstChild?.nodeType === 3) outcome.firstChild.textContent = outcome.firstChild.textContent.replace(/^→\s*/, "");
        real.append(Object.assign(document.createElement("b"), { textContent: "결과" }), ...outcome.childNodes);
      }
    });
    table.replaceWith(list);
  });
  // 이 절이 리포트 끝이라 묶음이 짧아지면 문서가 짧아져 화면이 위로 당겨지므로, 묶음은 이미 보인 높이보다 짧아지지 않게 한다.
  // 날짜를 넘겨 묶음이 짧아지기 전에 최소 높이를 맞추도록, 묶음을 누르기 시작할 때마다 다시 잰다.
  const hold = () => {
    box.style.minHeight = `${Math.max(box.getBoundingClientRect().height, parseFloat(box.style.minHeight) || 0)}px`;
  };
  box.addEventListener("pointerdown", hold, { passive: true });
  box.querySelector(".track").addEventListener("touchstart", () => (aim = null), { passive: true });
  // 이벤트 캘린더 밖에서 일정을 고를 때 쓴다. 띠를 그 일정의 날짜로 바로 옮기고 그 날짜의 장을 바로 보여 준다.
  // 캘린더와 예측과 예측과 일정 카드는 모두 일정이 주가에 닿는 거래일에 일정을 두므로 `day`의 장을 연다.
  // 35일 뒤라 장이 없는 날짜면 `day`에 가장 가까운 날짜를 고르고, 앞뒤 날짜가 같은 거리면 뒤 날짜를 고른다.
  head.pick = (day) => {
    const far = (d) => Math.abs(Date.parse(d) - Date.parse(day));
    const near = days.reduce((best, d) => (far(d) <= far(best) ? d : best));
    const i = days.indexOf(near);
    reach(i, true);
    if (i === seen) return;
    aim = i;
    box.go(i, true);
  };
  const arrow = '<svg width="6" height="10" viewBox="0 0 6 10" aria-hidden="true"><path d="M1 1l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  // 실제 갈래 줄에 `build.py`가 결과를 다룬 이슈(`data-result`, `리포트 키/이슈 번호`)를 달았으면 그 갈래 블록 끝에 "자세히 보기" 단추를 넣는다.
  // 단추를 누르면 그 이슈를 히스토리에 담은 가장 늦은 리포트(`r/index.json`의 `later`)의 이슈 화면을 열고 히스토리에서 결과 리포트 날짜를 고른다.
  // 그런 리포트가 없으면 결과 리포트의 그 이슈 화면을 연다.
  box.querySelectorAll(".branches .branch.hit[data-result]").forEach((block) => {
    const [source, number] = block.dataset.result.split("/");
    const go = block.appendChild(Object.assign(document.createElement("button"), { type: "button", className: "more" }));
    go.innerHTML = `자세히 보기${arrow}`;
    go.addEventListener("click", () => {
      feelPress();
      const [target, issue] = (listing[source]?.later?.[number] ?? block.dataset.result).split("/");
      visit(target, target === source ? { issue } : { issue, at: listing[source].date });
    });
  });
  const choose = (i) => {
    hold();
    if (i === seen) return;
    aim = i;
    reach(i);
    box.go(i);
  };
  [...strip.children].forEach((button, i) => button.addEventListener("click", () => choose(i)));
}

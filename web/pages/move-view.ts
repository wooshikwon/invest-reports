// @ts-nocheck
import { assetRow, assetText } from "./asset-view";
import { STEP, hours, more, moved, rows, slashDay } from "./home-view";
import { NONE, L, W, X, canvas, dayAt, dayAxis, headline, level, shade, word } from "./life-figure";
import { buttonSlider } from "../shared/motion";
import { descend } from "../shared/route";
import { shape } from "../shared/svg";
import { feelPress } from "../shared/telegram";
// 라이프 페이지의 운동 절과 운동 상세 화면. 값은 claude-svr의 home-agent가 정하고, 이 파일은 받은 값을 그린다. 모르는 값은 `null`이고 화면에서 뺀다.
// 1km에 걸린 초를 분과 초로 쓴다.
const paced = (pace) => `${Math.floor(Math.round(pace) / 60)}분 ${String(Math.round(pace) % 60).padStart(2, "0")}초`;
// 운동 종류의 색. 여기에 없는 종류는 회색으로 칠한다.
const KIND_COLOR = { "러닝": "var(--move)", "배드민턴": "#7fd3a8", "근력": "#1c6b47" }, kindColor = (kind) => KIND_COLOR[kind] || "var(--hint)";
// 주마다 종류별 운동 시간을 쌓은 막대와 목표(`goal`, 분) 점선.
const moveChart = ({ kinds, weeks }, goal) => {
  const T = 14, B = 120, svg = canvas(142), high = Math.max(goal, ...weeks.map(moved)), Y = (v) => B - v / high * (B - T);
  level(svg, Y(goal), { stroke: "var(--hint)", "stroke-dasharray": "3 4" });
  word(svg, 0, Y(goal) + 4, goal);
  word(svg, 0, B + 4, 0);
  weeks.forEach((week, i) => {
    const x = 42 + i * 39, back = weeks.length - 1 - i;
    kinds.filter((kind) => week.minutes[kind]).reduce((total, kind) => {
      const next = total + week.minutes[kind], height = Y(total) - Y(next);
      svg.append(shape("rect", { x, y: Y(next), width: 22, height: Math.max(1, height - 2), rx: 3, fill: kindColor(kind) }));
      return next;
    }, 0);
    if (!back || back % 2 === 0) word(svg, x + 11, 138, back ? slashDay(week.date) : "이번 주", { "text-anchor": "middle" });
  });
  return svg;
};
// 운동 기록 한 줄. 누르면 운동 상세 화면을 연다. 이름과 거리 아래에 시작한 날짜와 시각, 평균 심박수를, 운동 시간 아래에 1km를 달린 시간이나 kcal을 쓴다. 모르는 값은 뺀다.
const workout = ({ id, name, km, date, time, pulse, minutes, pace, kcal }) => assetRow(assetText(name) + (km ? ` ${km}km` : ""), `${slashDay(date)} ${time}${pulse ? ` 평균 심박수 ${pulse}` : ""}`,
  `${minutes}분`, pace ? `1km에 ${paced(pace)}` : kcal ? `${kcal.toLocaleString("ko-KR")}kcal` : "")
  .replace('"asset-item"', `"asset-item" role="button" tabindex="0" data-workout="${assetText(id)}"`);


// 하루의 활동 세 가지. 목표(`move.ring`)가 `null`인 활동은 링을 그리지 않는다.
const RINGS = [{ id: "kcal", name: "움직이기", unit: "kcal" }, { id: "minutes", name: "운동하기", unit: "분" }, { id: "stand", name: "일어서기", unit: "시간" }];
const ringChart = (day, aims) => {
  const svg = shape("svg", { viewBox: "0 0 120 120" });
  RINGS.filter(({ id }) => aims[id]).forEach(({ id }, i) => {
    const r = 53 - i * 15, whole = 2 * Math.PI * r, share = Math.min(1, (day[id] || 0) / aims[id]), ring = { cx: 60, cy: 60, r, fill: "none", stroke: `var(--${id})`, "stroke-width": 12 };
    svg.append(shape("circle", { ...ring, opacity: .2 }));
    if (share) svg.append(shape("circle", { ...ring, "stroke-linecap": "round", "stroke-dasharray": `${share * whole} ${whole}`, transform: "rotate(-90 60 60)" }));
  });
  return svg;
};
// 날마다 움직여 쓴 열량의 막대. 목표가 있으면 점선을 긋는다.
const dayChart = (days, pick, aim) => {
  const T = 12, B = 146, svg = canvas(170), high = Math.max(aim || 0, ...days.map(({ kcal }) => kcal)) || 1, Y = (v) => B - v / high * (B - T), top = aim || high;
  level(svg, Y(top), aim ? { stroke: "var(--hint)", "stroke-dasharray": "3 4" } : {});
  word(svg, 0, Y(top) + 4, top);
  word(svg, 0, B + 4, 0);
  days.forEach((day, i) => day.kcal && svg.append(shape("rect", { x: X(i) - 6, y: Y(day.kcal), width: 12, height: Math.max(2, B - Y(day.kcal)), rx: 3, fill: "var(--kcal)", opacity: shade(day, pick) })));
  dayAxis(svg, days);
  return svg;
};
// 운동 절. 단추 줄 아래에 하루의 활동과 주마다 한 운동을 한 장씩, 그 아래에 운동 기록을 둔다. 2주 그림에서 누른 날(`picks.day`)의 활동을 보이고, 누른 날이 없으면 기록이 있는 마지막 날을 보인다.
export const moveParts = (seat, move, goal, start, picks) => {
  const FEW = 5, { days, ring, weeks, list } = move, known = days.filter((day) => RINGS.some(({ id }) => day[id])), slides = [];
  const add = (name) => slides.push([name, Object.assign(document.createElement("div"), { className: "life-part" })]) && slides.at(-1)[1];
  if (known.length) {
    const box = add("활동"), paint = () => {
      const day = known.find(({ date }) => date === picks.day) || known.at(-1);
      box.innerHTML = headline(`${(day.kcal || 0).toLocaleString("ko-KR")}kcal`, slashDay(day.date)) + `<div class="rings">${ringChart(day, ring).outerHTML}<div>`
        + RINGS.map(({ id, name, unit }) => `<p><span><i style="background: var(--${id})"></i>${name}</span><b>${(day[id] || 0).toLocaleString("ko-KR")}${ring[id] ? `<small> / ${ring[id].toLocaleString("ko-KR")}</small>` : ""}<small>${unit}</small></b></p>`).join("")
        + `</div></div><div class="life-figure active">${dayChart(days, day.date, ring.kcal).outerHTML}</div>`;
    };
    box.addEventListener("click", ({ target, clientX }) => {
      const svg = target.closest(".active svg"), day = svg && days[dayAt(svg, clientX)];
      if (!known.includes(day)) return;
      feelPress();
      picks.day = day.date;
      paint();
    });
    paint();
  }
  if (list.length) {
    const week = weeks.at(-1), kinds = move.kinds.filter((kind) => weeks.some((one) => one.minutes[kind]));
    add("운동 시간").innerHTML = headline(`${moved(week)}분`, `이번 주 목표 ${goal.move}분`, `근력 ${week.strength}번 / ${goal.strength}번`) + `<div class="life-figure moves">${moveChart(move, goal.move).outerHTML}</div>`
      + `<p class="life-legend">${kinds.map((kind) => `<span><i style="background: ${kindColor(kind)}"></i>${assetText(kind)}</span>`).join("")}</p>`;
  }
  if (!slides.length) return void (seat.innerHTML = NONE);
  const top = seat.appendChild(document.createElement("i"));
  buttonSlider(slides.map(([, box]) => [box]), slides.map(([name]) => name), top, { name: "life-move", start: Math.min(start, slides.length - 1) });
  top.remove();
  if (!list.length) return;
  const held = Object.assign(seat.appendChild(document.createElement("div")), { className: "records" });
  const records = () => { held.innerHTML = rows(list.slice(0, picks.count || FEW).map(workout)) + more(list, "records", picks.count || FEW); };
  const open = ({ target }) => {
    const row = target.closest("[data-workout]");
    if (row) descend({ workout: row.dataset.workout });
    else if (target.closest("[data-more]")) {
      picks.count = (picks.count || FEW) + STEP;
      records();
    } else return;
    feelPress();
  };
  seat.insertBefore(Object.assign(document.createElement("mark"), { textContent: "기록" }), held);
  held.addEventListener("click", open);
  held.addEventListener("keydown", (event) => {
    if (event.key !== "Enter" && event.key !== " " || event.target.closest("button")) return;
    event.preventDefault();
    open(event);
  });
  records();
};

// 운동하는 동안의 심박수. 1분마다의 평균을 선으로 잇고, 기록이 없는 분에서는 선을 끊는다. 세로축에는 영역이 나뉘는 심박수(`zones`)를 쓴다.
const beatChart = (beats, zones) => {
  const known = beats.filter((beat) => beat != null), low = Math.min(...known) - 4, high = Math.max(...known) + 4, T = 8, B = 136, svg = canvas(160);
  const at = (i) => L + 4 + i * (W - L - 8) / Math.max(1, beats.length - 1), Y = (v) => B - (v - low) / (high - low) * (B - T);
  const marks = zones.filter((edge) => edge > low && edge < high);
  (marks.length ? marks : [low + 4, high - 4]).forEach((edge) => {
    level(svg, Y(edge));
    word(svg, 0, Y(edge) + 4, edge);
  });
  svg.append(shape("path", { d: beats.map((beat, i) => (beat == null ? "" : `${beats[i - 1] == null ? "M" : "L"}${at(i).toFixed(1)} ${Y(beat).toFixed(1)}`)).join(""), fill: "none", stroke: "var(--beat)", "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" }));
  const step = [5, 10, 15, 30, 60].find((n) => beats.length / n <= 6) || 120;
  for (let i = 0; i < beats.length; i += step) word(svg, at(i), 156, i ? `${i}분` : "0", { "text-anchor": i ? "middle" : "start" });
  return svg;
};
// 심박수 영역마다 머문 시간. 영역은 심박수가 높을수록 진하다.
const zoneRows = (spent, zones) => {
  const most = Math.max(...spent);
  return `<div class="zones">${spent.map((minutes, i) => `<div><span>영역 ${i + 1}<small>${i ? i < zones.length ? `${zones[i - 1]}~${zones[i] - 1}` : `${zones[i - 1]} 이상` : `${zones[0] - 1} 이하`}</small></span><em><i style="width: ${minutes / most * 100}%; opacity: ${.3 + i * .175}"></i></em><b>${minutes}분</b></div>`).reverse().join("")}</div>`;
};
// 1km마다 걸린 시간과 평균 심박수. 막대가 길수록 빠르다. 1km를 채우지 못한 마지막 구간은 거리를 쓴다.
const splitRows = (splits) => {
  const pace = ({ km, seconds }) => seconds / km, best = Math.min(...splits.map(pace));
  return `<div class="zones splits">${splits.map((split, i) => `<div><span>${split.km < .995 ? `${split.km}km` : `${i + 1}km`}</span><em><i style="width: ${best / pace(split) * 100}%"></i></em>${split.pulse ? `<small>${split.pulse}회/분</small>` : ""}<b>${paced(pace(split))}</b></div>`).join("")}</div>`;
};
// 달린 길의 모양. 서버는 위도와 경도 대신 그림 안의 자리(0~1000)만 보내므로 지도와 지명은 없다. 시작한 곳은 빈 점, 마친 곳은 채운 점이다.
const routeChart = (route) => {
  const wide = Math.max(...route.map(([x]) => x)), tall = Math.max(...route.map(([, y]) => y)), svg = shape("svg", { viewBox: `-40 -40 ${wide + 80} ${tall + 80}` }), [first, last] = [route[0], route.at(-1)];
  svg.append(shape("polyline", { points: route.map((point) => point.join(",")).join(" "), fill: "none", stroke: "var(--move)", "stroke-width": 16, "stroke-linejoin": "round", "stroke-linecap": "round" }));
  [[first, "var(--bg)"], [last, "var(--move)"]].forEach(([[cx, cy], fill]) => svg.append(shape("circle", { cx, cy, r: 20, fill, stroke: "#fff", "stroke-width": 8 })));
  return svg;
};
// 운동 상세 화면(`?workout={번호}`)의 본문(`page`)을 그리는 함수를 돌려준다. 기록이 없는 항목과 그림은 두지 않는다.
export const workoutPage = (page, id) => ({ data }) => {
  const one = data.life.move.list.find((workout) => workout.id === id), { zones } = data.life.move;
  if (!one) return void (page.innerHTML = '<p class="status">기록을 찾지 못했어요.</p>');
  const count = (value, unit) => value != null && `${value.toLocaleString("ko-KR")}${unit}`;
  const facts = [["운동 시간", hours(one.minutes)], ["거리", count(one.km, "km")], ["1km 평균", one.pace && paced(one.pace)], ["움직여 쓴 열량", count(one.kcal, "kcal")], ["평균 심박수", count(one.pulse, "회/분")], ["최고 심박수", count(one.high, "회/분")],
    ["오른 높이", count(one.up, "m")], ["1분에 걸음", count(one.cadence, "걸음")], ["노력도", one.effort && `${one.effort} / 10`], ["기온", count(one.temp, "°C")], ["습도", count(one.humidity, "%")]].filter(([, value]) => value);
  page.innerHTML = `<h3>${assetText(one.name)}</h3><p class="when">${slashDay(one.date)} ${one.time} ~ ${one.end}</p><div class="facts">${facts.map(([name, value]) => `<div><small>${name}</small><b>${value}</b></div>`).join("")}</div>`
    + (one.beats.length ? `<h2>심박수</h2><div class="life-figure beats">${beatChart(one.beats, zones).outerHTML}</div>${one.spent.length ? zoneRows(one.spent, zones) : ""}` : "")
    + (one.drop ? `<p class="drop"><span>마치고 1분 뒤 내려간 심박수</span><b>${one.drop}회/분</b></p>` : "")
    + (one.splits.length ? `<h2>구간</h2>${splitRows(one.splits)}` : "") + (one.route.length ? `<h2>경로</h2><div class="life-figure route">${routeChart(one.route).outerHTML}</div>` : "");
};

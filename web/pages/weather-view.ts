// @ts-nocheck
import "./weather-view.css";
import { assetText } from "./asset-view";
// 홈의 날씨 블록. 홈 조각(`home-view.ts`)이 고른 날짜의 제목과 할 일 목록 사이에 둔다. 값의 뜻(장소 이름, 날씨 종류, 이레 예보)은 claude-svr의 home-agent가 정한다.
// 맨 위에 장소를 작게 쓰고, 그 아래에 날씨 아이콘, 기온, 습도를 쓴다. 오늘은 현재 날씨를, 앞날은 그날의 예보를 쓴다.
// 배경은 시간대와 날씨 종류의 클래스로만 정한다. 두 클래스가 그대로면 다시 그려도 움직임이 처음으로 돌아가지 않는다.
const icon = (name, body) => `<svg viewBox="0 0 24 24" role="img" aria-label="${name}">${body}</svg>`;
const SUN = '<circle cx="12" cy="12" r="4.4"/><path d="M12 2.6v2.2M12 19.2v2.2M2.6 12h2.2M19.2 12h2.2M5.35 5.35l1.55 1.55M17.1 17.1l1.55 1.55M18.65 5.35L17.1 6.9M6.9 17.1l-1.55 1.55"/>';
const MOON = '<path d="M20 14.3A8.4 8.4 0 1 1 9.7 4a6.7 6.7 0 0 0 10.3 10.3Z"/>';
const CLOUD = '<path d="M7.2 19h9.9a3.9 3.9 0 0 0 .7-7.74 5.9 5.9 0 0 0-11.3.9A3.45 3.45 0 0 0 7.2 19Z"/>';
// 구름 뒤로 해나 달이 반쯤 보인다.
const SUN_BEHIND = '<path d="M13.4 5.9a3.7 3.7 0 0 1 6.6 3.6M16.6 1.6v1.5M22.9 7.9h-1.5M12.1 3.4l1.1 1.1M21.1 3.4L20 4.5"/>';
const MOON_BEHIND = '<path d="M14.3 5.6a4.6 4.6 0 0 0 2.2-3.5 4.7 4.7 0 0 1 3.6 7.6"/>';
const HIGH = `<g transform="translate(0 -3.6)">${CLOUD}</g>`;
const KINDS = {
  clear: ["맑음", SUN, MOON],
  partly: ["구름 조금", CLOUD + SUN_BEHIND, CLOUD + MOON_BEHIND],
  cloudy: ["흐림", CLOUD],
  fog: ["안개", `${HIGH}<path d="M5 18.6h11M8.5 21.6H19"/>`],
  rain: ["비", `${HIGH}<path d="M8.6 18.2l-1 3.2M12.6 18.2l-1 3.2M16.6 18.2l-1 3.2"/>`],
  snow: ["눈", `${HIGH}<path d="M8 18.6v.01M12 20.4v.01M16 18.6v.01M9.6 22v.01M14.4 22v.01" stroke-width="2"/>`],
  storm: ["천둥번개", `${HIGH}<path d="M12.6 13.2l-2.4 4h3.4l-2.2 4.4"/><path d="M7.4 18.2l-.8 2.6M17.2 18.2l-.8 2.6"/>`],
};
const minutes = (clock) => +clock.slice(0, 2) * 60 + +clock.slice(3, 5);
// 시간대. 새벽은 해 뜨기 90분 전부터, 아침은 해가 뜬 뒤 낮 길이의 3분의 1까지, 저녁은 해 지기 한 시간 전부터 진 뒤 한 시간까지다.
const band = (now, { sunrise, sunset }) => {
  const rise = minutes(sunrise), set = minutes(sunset);
  return now < rise - 90 || now >= set + 60 ? "night" : now < rise ? "dawn" : now < rise + (set - rise) / 3 ? "morning" : now < set - 60 ? "noon" : "evening";
};
const degree = (v) => `${Math.round(v) < 0 ? "−" : ""}${Math.abs(Math.round(v))}°`;
export const WEATHER = `<div class="weather" hidden><div class="sky" aria-hidden="true"><i class="light"></i><i class="cloud"></i><i class="cloud near"></i><span class="drops"><i class="fall"></i><i class="fall near"></i></span><i class="flash"></i></div><div class="say"></div></div>`;
// 고른 날짜(`day`)의 날씨를 블록(`node`)에 쓴다. `clock`은 서울의 지금 시각("HH:MM")이다. 지난 날짜와 예보가 없는 날짜, 날씨 값이 없을 때는 블록을 감춘다.
export function weather(node, value, day, today, clock) {
  const found = day >= today && value?.days.find((d) => d.day === day);
  node.hidden = !found;
  if (!found) return;
  const live = day === today, { kind, humidity } = live ? value.now : found, time = live ? band(minutes(clock), found) : "noon";
  const [name, bright, dark = bright] = KINDS[kind], look = `weather ${time} ${kind}${live ? "" : " ahead"}`;
  if (node.className !== look) node.className = look;
  const range = `<small>최고</small> ${degree(found.high)} <small>최저</small> ${degree(found.low)}`;
  node.querySelector(".say").innerHTML = `<p><span>${assetText(value.place)}</span>${live ? "" : "<span>예보</span>"}</p><div>${icon(name, time === "night" ? dark : bright)}`
    + (live ? `<b>${degree(value.now.temp)}</b><span class="side"><span>습도 ${humidity}%</span><span>${range}</span></span></div>`
      : `<b class="range">${range}</b><span class="side"><span>강수 확률 ${found.chance}%</span><span>습도 ${humidity}%</span></span></div>`);
}

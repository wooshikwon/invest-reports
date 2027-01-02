// @ts-nocheck
import "./map.css";
import { motion } from "../shared/motion";
import { feelPress } from "../shared/telegram";
// 지도 한 장. 번호를 쓴 핀과 핀을 잇는 길을 그린다. 문서의 날마다의 동선(`parts.ts`)과 대화의 길찾기가 함께 쓴다.
// 지도 그림은 OpenFreeMap에서 받고, MapLibre는 지도를 처음 그릴 때만 불러온다. 핀과 길은 기기 안에서만 그리며 지도 서버로 보내지 않는다.
// 작은 지도는 페이지의 스크롤을 막지 않도록 손가락으로 움직이지 않고, 크게 보기를 누르면 화면 전체로 펼쳐 움직이고 키운다.
const TILES = "https://tiles.openfreemap.org/styles/dark";
// 지도 그림의 층마다 앱의 바탕과 어울리게 바꿔 칠하는 색.
const PAINT = {
  background: ["background-color", "#222226"], water: ["fill-color", "#131c27"], landuse_park: ["fill-color", "#26302b"], landcover_wood: ["fill-color", "#242c28"], landuse_residential: ["fill-color", "#26262a"], building: ["fill-color", "#2b2b30"],
  highway_minor: ["line-color", "#37373d"], highway_major_inner: ["line-color", "#45454c"], highway_major_subtle: ["line-color", "#45454c"], highway_motorway_inner: ["line-color", "#50505a"], highway_path: ["line-color", "#34343a"],
  "aeroway-area": ["fill-color", "#2a2a2f"], "aeroway-runway": ["line-color", "#3a3a41"], "aeroway-runway-casing": ["line-color", "#3a3a41"], "aeroway-taxiway": ["line-color", "#303036"],
};
const GROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 4h6v6M10 20H4v-6M20 4l-7 7M4 20l7-7"/></svg>', SHUT = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>';
// 길의 종류마다의 선. 걷는 길은 점선, 길의 모양을 모르는 직선은 옅은 파선이고, 그 밖의 길은 실선이다.
const LINES = { way: {}, walk: { "line-dasharray": [.2, 1.8] }, line: { "line-dasharray": [1.6, 2], "line-opacity": .5 } };
// WebGL 지도는 브라우저가 몇 개까지만 허락한다. 화면에 들어온 지도만 만들고, `KEEP`개를 넘으면 오래전에 본 것부터 걷는다.
const KEEP = 3, alive = [];
const COLOR = "#9a86f5", CLOSE = 14.3, HANDS = ["dragPan", "scrollZoom", "touchZoomRotate", "doubleClickZoom"];
let library = null;
const loaded = () => (library ||= Promise.all([
  import("maplibre-gl"), import("maplibre-gl/dist/maplibre-gl-worker.mjs?url"), import("maplibre-gl/dist/maplibre-gl.css"), fetch(TILES).then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); }),
]).then(([gl, worker, , style]) => {
  gl.setWorkerUrl(worker.default);
  for (const layer of style.layers) {
    const named = layer.id.startsWith("place_"), [name, color] = PAINT[layer.id] || [];
    if (name) layer.paint = { ...layer.paint, [name]: color };
    if (named || layer.id.startsWith("highway_name")) layer.paint = { ...layer.paint, "text-color": "#8e939b", "text-halo-color": "#1b1b1e" };
    if (named && layer.layout?.["text-field"]) layer.layout["text-field"] = ["coalesce", ["get", "name:ko"], ["get", "name"]];
  }
  return { gl, style };
}).catch((error) => { library = null; throw error; }));

// 먼 곳 하나 때문에 나머지 핀이 겹치지 않게, 가운데(중앙값)에서 `NEAR`도 안에 핀이 셋 이상 있으면 그 핀들만 담는다.
const NEAR = .03;
// 핀 두 개의 가운데가 이 거리(px)보다 가까우면 겹친 것으로 본다.
const APART = 24;
const middle = (list) => [...list].sort((a, b) => a - b)[list.length >> 1];
const gathered = (pins) => {
  const [lat, lon] = [0, 1].map((n) => middle(pins.map(({ at }) => at[n]))), near = pins.filter(({ at }) => Math.abs(at[0] - lat) < NEAR && Math.abs(at[1] - lon) < NEAR);
  return near.length > 2 ? near : pins;
};

// 상자(`box`)에 지도를 그린다. `given`은 `{ pins: [{ name, at: [위도, 경도], no, note }], lines: [{ line: [[경도, 위도]…], kind }] }`이고, 핀에 쓰는 번호 `no`가 없으면 순서를 쓴다. 길의 모양은 `LINES`에 있다.
// 핀이나 크게 본 지도 아래의 카드를 누르면 `pick(n)`을 부른다. 돌려주는 `fill(given)`은 값을 바꿔 그리고, `focus(n)`은 그 핀으로 옮기며(-1이면 모두 보인다), `stop()`은 지도를 걷는다.
export function mapView(box, given, { pick = () => {} } = {}) {
  const node = Object.assign(document.createElement("div"), { className: "map" });
  node.innerHTML = `<div class="view"></div><p class="wait"></p><button type="button" class="grow" aria-label="지도 크게 보기">${GROW}</button><div class="cards"></div>`;
  const at = (name) => node.querySelector(name), cards = at(".cards"), grow = at(".grow"), hole = Object.assign(document.createElement("div"), { className: "map-hole" }), numbered = ({ no }, n) => no ?? n + 1;
  let held = given, map = null, gl = null, marks = [], on = -1, full = false, gone = false, making = false, seen = false;
  const spot = ({ at: [lat, lon] }) => [lon, lat];
  const light = () => [marks.map((mark) => mark.getElement()), [...cards.children]].forEach((list) => list.forEach((one, n) => one.classList.toggle("on", n === on)));
  const aim = (move) => {
    if (!map || !held.pins.length) return;
    const duration = move && !motion.matches ? 500 : 0;
    if (on >= 0) return map.easeTo({ center: spot(held.pins[on]), zoom: Math.max(map.getZoom(), CLOSE), duration });
    const bounds = new gl.LngLatBounds(), some = full ? held.pins : gathered(held.pins);
    some.forEach((pin) => bounds.extend(spot(pin)));
    if (some === held.pins) held.lines.forEach(({ line }) => line.forEach((point) => bounds.extend(point)));
    map.fitBounds(bounds, { padding: full ? { top: 110, bottom: 160, left: 44, right: 44 } : { top: 40, bottom: 46, left: 40, right: 40 }, maxZoom: 15, duration });
  };
  // 지금 배율에서 앞 핀과 겹치는 핀은 번호가 보일 만큼 옆으로 비켜 놓는다. 한쪽으로 몰려 지도 밖으로 나가지 않게 오른쪽과 왼쪽을 번갈아 찾는다.
  const apart = () => {
    const put = [];
    marks.forEach((mark) => {
      const { x, y } = map.project(mark.getLngLat());
      let side = 0;
      while (put.some((one) => Math.hypot(one.x - x - side, one.y - y) < APART)) side = side > 0 ? -side : 2 - side;
      put.push({ x: x + side, y });
      mark.setOffset([side, 0]);
    });
  };
  const draw = () => {
    cards.replaceChildren(...held.pins.map((pin, n) => {
      const card = Object.assign(document.createElement("button"), { type: "button" });
      card.append(Object.assign(document.createElement("small"), { textContent: pin.note || "" }), Object.assign(document.createElement("strong"), { textContent: `${numbered(pin, n)}. ${pin.name}` }));
      card.addEventListener("click", () => chosen(n));
      return card;
    }));
    if (map) {
      marks.forEach((mark) => mark.remove());
      map.getSource("way").setData({ type: "FeatureCollection", features: held.lines.map(({ line, kind = "" }) => ({ type: "Feature", properties: { kind: kind in LINES ? kind : "way" }, geometry: { type: "LineString", coordinates: line } })) });
      marks = held.pins.map((pin, n) => {
        const mark = Object.assign(document.createElement("button"), { type: "button", className: "pin", textContent: numbered(pin, n) });
        mark.setAttribute("aria-label", pin.name);
        mark.addEventListener("click", () => chosen(n));
        return new gl.Marker({ element: mark }).setLngLat(spot(pin)).addTo(map);
      });
      apart();
    }
    light();
  };
  const chosen = (n) => { feelPress(); focus(n); pick(n); };
  const focus = (n) => {
    on = n;
    light();
    aim(true);
    if (full && n >= 0) cards.children[n].scrollIntoView({ inline: "center", block: "nearest", behavior: motion.matches ? "instant" : "smooth" });
  };
  // 크게 본 지도는 본문 밖으로 옮겨 화면을 덮는다. 줄이면 있던 자리로 돌려놓는다.
  const spread = (big) => {
    if (big === full) return;
    full = big;
    if (big) {
      hole.style.height = `${node.offsetHeight}px`;
      node.replaceWith(hole);
      document.body.append(node);
    } else hole.replaceWith(node);
    node.classList.toggle("full", big);
    document[big ? "addEventListener" : "removeEventListener"]("keydown", escape);
    grow.innerHTML = big ? SHUT : GROW;
    grow.setAttribute("aria-label", big ? "지도 줄이기" : "지도 크게 보기");
    if (!map) return;
    HANDS.forEach((name) => map[name][big ? "enable" : "disable"]());
    map.resize();
    aim(false);
    if (big && on >= 0) cards.children[on].scrollIntoView({ inline: "center", block: "nearest" });
  };
  grow.addEventListener("click", () => { feelPress(); spread(!full); });
  const escape = ({ key }) => { if (key === "Escape") spread(false); };
  box.append(node);
  draw();
  const wait = at(".wait"), view = at(".view");
  const make = () => loaded().then(async ({ gl: found, style }) => {
    if (gone) return;
    gl = found;
    const made = new gl.Map({ container: view, style: structuredClone(style), center: held.pins.length ? spot(held.pins[0]) : [127, 37.5], zoom: 12, attributionControl: { compact: false }, dragRotate: false, pitchWithRotate: false, touchPitch: false });
    made.touchZoomRotate.disableRotation();
    HANDS.forEach((name) => made[name][full ? "enable" : "disable"]());
    await new Promise((done, failed) => { made.once("load", done); made.once("error", ({ error }) => { if (!made.isStyleLoaded()) failed(error); }); });
    if (gone) return made.remove();
    map = made;
    alive.push(self);
    alive.filter((one) => !one.seen()).slice(0, Math.max(0, alive.length - KEEP)).forEach((one) => one.drop());
    map.on("zoom", apart);
    map.addSource("way", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
    const line = { type: "line", source: "way", layout: { "line-cap": "round", "line-join": "round" } }, paint = { "line-color": COLOR, "line-width": 3.5, "line-opacity": .85 };
    for (const [id, more] of Object.entries(LINES)) map.addLayer({ ...line, id, filter: ["==", ["get", "kind"], id], paint: { ...paint, ...more } });
    wait.remove();
    draw();
    aim(false);
  }).catch(() => { wait.textContent = "지도를 불러오지 못했어요"; }).finally(() => { making = false; });
  const self = {
    seen: () => seen,
    drop: () => {
      if (!map) return;
      alive.splice(alive.indexOf(self), 1);
      map.remove();
      [map, marks] = [null, []];
      view.after(wait);
    },
  };
  const watch = new IntersectionObserver((rows) => {
    seen = rows.at(-1).isIntersecting;
    if (!seen) return;
    if (map) alive.push(...alive.splice(alive.indexOf(self), 1));
    else if (!making) { making = true; wait.textContent = "지도를 불러오고 있어요"; make(); }
  });
  watch.observe(node);
  return {
    fill: (next) => { const same = JSON.stringify(next.pins) === JSON.stringify(held.pins); held = next; if (!same) on = -1; draw(); if (!same) aim(true); },
    focus,
    stop: () => { gone = true; watch.disconnect(); document.removeEventListener("keydown", escape); self.drop(); hole.remove(); node.remove(); },
  };
}

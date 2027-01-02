// @ts-nocheck
import { CHECK } from "./asset-view";
import { mapView } from "./map";
import { partView } from "./parts";
import { feelPress, feelSlide, tg } from "../shared/telegram";
// A2UI v1.0 화면 하나를 그린다. 서버가 검사한 기본 카탈로그의 요소와 `Sheet`, 지도(`Map`), 문서의 부품(`Part`)만 온다. 이 파일이 모르는 요소는 그리지 않는다. 글은 모두 `textContent`로 넣는다.
// 값은 글자나 숫자, 참거짓이거나 데이터 모델의 자리(`{"@path": "/pick"}`)다. 입력 요소가 데이터를 바꾸면 같은 자리를 쓰는 요소를 다시 그린다.
export const el = (tag, className = "", more = {}) => Object.assign(document.createElement(tag), { className, ...more });
const button = (className, more = {}) => el("button", className, { type: "button", ...more });

// 웹 주소만 연다. 텔레그램 안에서는 텔레그램이 정한 브라우저로, 밖에서는 새 창으로 연다.
export const open = (url) => {
  if (!/^https?:\/\//.test(url)) return;
  if (tg?.initData && tg.openLink) tg.openLink(url); else window.open(url, "_blank", "noopener,noreferrer");
};

// 띄어 쓰지 않은 긴 글자는 여덟 자마다 줄을 바꿀 수 있게 한다.
const loose = (text) => String(text).replace(/\S{18,}/g, (word) => word.replace(/.{8}/gu, "$&\u200b"));
const inline = (text) => loose(text).split(/\*\*(.+?)\*\*/).map((part, i) => (i % 2 ? el("strong", "", { textContent: part }) : part)).filter(Boolean);
// 줄바꿈, `**굵게**`, 줄 첫머리의 `# `, `## `, `- `, `1. `을 그린 마디들. 번호 앞에 `- `를 붙인 줄은 번호만 쓴다.
export const rich = (text) => {
  const out = [];
  let list = null;
  for (const line of String(text).split("\n")) {
    const [, mark, number, rest] = /^(##? |(?:- )?(\d{1,3})\. |- )?(.*)$/.exec(line);
    if (number || mark === "- ") {
      const kind = number ? "OL" : "UL";
      if (list?.tagName !== kind) out.push(list = el(kind));
      list.append(el("li", "", number ? { value: +number } : {}));
      list.lastChild.append(...inline(rest));
      continue;
    }
    list = null;
    if (!rest.trim()) {
      if (out.length) out.at(-1).classList.add("apart");
      continue;
    }
    const node = el(mark === "# " ? "h3" : mark === "## " ? "h4" : "p");
    node.append(...inline(rest));
    out.push(node);
  }
  return out;
};

// 카탈로그의 아이콘 이름마다 24px 칸에 그린 선.
const P = {
  person: "M12 11.5a3.75 3.75 0 1 0 0-7.5 3.75 3.75 0 0 0 0 7.5ZM4.5 20c.8-3.7 3.7-5.5 7.5-5.5s6.7 1.8 7.5 5.5", call: "M5 4h3.5l1.5 4.5-2 1.5a12 12 0 0 0 6 6l1.5-2 4.5 1.5V19a1.5 1.5 0 0 1-1.5 1.5C10.5 20 4 13.5 3.5 5.5A1.5 1.5 0 0 1 5 4Z",
  calendar: "M4 6.5h16V20H4zM4 10.5h16M8 4v4M16 4v4", bell: "M12 4a5.5 5.5 0 0 0-5.5 5.5v4L5 16.5h14l-1.5-3v-4A5.5 5.5 0 0 0 12 4ZM10 19.5a2.2 2.2 0 0 0 4 0", heart: "M12 20S4 15 4 9.3A4.2 4.2 0 0 1 12 7.5a4.2 4.2 0 0 1 8 1.8C20 15 12 20 12 20Z",
  star: "M12 3.5l2.6 5.4 5.9.8-4.3 4.1 1.1 5.9-5.3-2.9-5.3 2.9 1.1-5.9L3.5 9.7l5.9-.8z", slash: "M4 4l16 16", eye: "M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12ZM12 14.7a2.7 2.7 0 1 0 0-5.4 2.7 2.7 0 0 0 0 5.4Z",
  speaker: "M4 9.5v5h3.5L12 19V5L7.5 9.5z", round: "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18Z", lock: "M5.5 11h13v9h-13z", tray: "M4 15v5h16v-5",
};
const ICONS = {
  accountCircle: "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18ZM12 12.5a3 3 0 1 0 0-6 3 3 0 0 0 0 6ZM6.5 19c.8-2.5 2.9-3.5 5.5-3.5s4.7 1 5.5 3.5", add: "M12 5v14M5 12h14", arrowBack: "M20 12H5M11 5.5 4.5 12l6.5 6.5", arrowForward: "M4 12h15M13 5.5l6.5 6.5-6.5 6.5",
  attachFile: "M17.5 8v8.5a5.5 5.5 0 0 1-11 0v-10a3.5 3.5 0 0 1 7 0v9.5a1.5 1.5 0 0 1-3 0V8", calendarToday: P.calendar, call: P.call, camera: "M4 7.5h3.5L9 5h6l1.5 2.5H20V19H4zM12 16.5a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7Z", check: "M5 12.5l4.5 4.5L19 7", close: "M6 6l12 12M18 6 6 18",
  delete: "M5 7h14M9.5 7V4.5h5V7M7 7l.8 13h8.4L17 7M10.5 11v5M13.5 11v5", download: `M12 4v11M7.5 10.5 12 15l4.5-4.5${P.tray}`, edit: "M4.5 19.5l1-4L16 5l3 3L8.5 18.5z", event: `${P.calendar}M13 14h3.5v3H13z`, error: `${P.round}M12 7.5v5.5M12 16.3v.2`, fastForward: "M4 6.5l7 5.5-7 5.5zM12.5 6.5l7 5.5-7 5.5z",
  favorite: P.heart, favoriteOff: P.heart + P.slash, folder: "M3.5 6h6l2 2.5h9V19h-17z", help: `${P.round}M9.5 9.5a2.5 2.5 0 1 1 3.7 2.2c-.8.5-1.2 1-1.2 2M12 16.5v.2`, home: "M4 11.5 12 4.5l8 7M6 10v9.5h12V10M10 19.5V14h4v5.5", info: `${P.round}M12 11v5.5M12 7.5v.2`,
  locationOn: "M12 21s7-6.3 7-11.5a7 7 0 0 0-14 0C5 14.7 12 21 12 21ZM12 12a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5Z", lock: `${P.lock}M8.5 11V8a3.5 3.5 0 0 1 7 0v3`, lockOpen: `${P.lock}M8.5 11V7a3.5 3.5 0 0 1 6.8-1.2`, mail: "M3.5 6h17v12.5h-17zM3.5 7l8.5 6.5L20.5 7", menu: "M4 7h16M4 12h16M4 17h16",
  moreVert: "M12 5.5v.2M12 12v.2M12 18.3v.2", moreHoriz: "M5.5 12h.2M12 12h.2M18.3 12h.2", notificationsOff: P.bell + P.slash, notifications: P.bell, pause: "M8.5 5.5v13M15.5 5.5v13", payment: "M3.5 6h17v12.5h-17zM3.5 10.5h17M7 15h3", person: P.person, phone: P.call,
  photo: "M4 5h16v14H4zM4 16l4.5-4.5 4 4 2.5-2.5 5 5M15.5 9.5v.2", play: "M7.5 5l11 7-11 7z", print: "M7 8.5V4h10v4.5M7 16.5H4v-8h16v8h-3M7 13.5h10V20H7z", refresh: "M19.5 12a7.5 7.5 0 1 1-2.2-5.3M19.5 3.5v4.5H15", rewind: "M20 6.5 13 12l7 5.5zM11.5 6.5l-7 5.5 7 5.5z", search: "M10.5 17a6.5 6.5 0 1 0 0-13 6.5 6.5 0 0 0 0 13ZM15.5 15.5l5 5",
  send: "M4 12 20.5 4 15 20.5l-3.5-7zM11.5 13.5 20.5 4", settings: "M4 7h9M17 7h3M4 17h3M11 17h9M15 9a2 2 0 1 0 0-4 2 2 0 0 0 0 4ZM9 19a2 2 0 1 0 0-4 2 2 0 0 0 0 4Z", share: "M12 15V4M8 7.5 12 3.5l4 4M6 11H5v9h14v-9h-1", shoppingCart: "M3 4.5h2.5l2.5 11h9.5l2-8H6.2M9.5 19.5v.2M16 19.5v.2",
  skipNext: "M6 5.5l9 6.5-9 6.5zM18 5.5v13", skipPrevious: "M18 5.5 9 12l9 6.5zM6 5.5v13", star: P.star, starHalf: `${P.star}M12 3.5v13.3`, starOff: P.star + P.slash, stop: "M6.5 6.5h11v11h-11z", upload: `M12 15V4M7.5 8.5 12 4l4.5 4.5${P.tray}`, visibility: P.eye, visibilityOff: P.eye + P.slash,
  volumeDown: `${P.speaker}M15.5 9.5a3.5 3.5 0 0 1 0 5`, volumeMute: P.speaker, volumeOff: `${P.speaker}M15.5 9.5l5 5M20.5 9.5l-5 5`, volumeUp: `${P.speaker}M15.5 9.5a3.5 3.5 0 0 1 0 5M18 7a7 7 0 0 1 0 10`, warning: "M12 4 21 19.5H3zM12 10v4.5M12 17v.2",
};
const icon = (name) => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${ICONS[name] || P.round}"/></svg>`;

const steps = (path) => path.split("/").slice(1).map((key) => key.replace(/~1/g, "/").replace(/~0/g, "~"));
const read = (data, path) => steps(path).reduce((value, key) => value?.[key], data);
const write = (data, path, value) => {
  const keys = steps(path), last = keys.pop();
  keys.reduce((node, key) => (node[key] ??= {}), data)[last] = value;
};
const FLEX = { start: "flex-start", end: "flex-end", center: "center", stretch: "stretch", spaceBetween: "space-between", spaceAround: "space-around", spaceEvenly: "space-evenly" };
const FIT = { scaleDown: "scale-down" };
const COLORS = ["--bg", "--text", "--hint", "--dim", "--accent", "--line", "--soft"], TALLEST = 4000, SETTLE = 400;
// 에이전트가 쓴 컴포넌트에 주는 모양. 문서의 부품(`parts.css`)과 같은 크기와 색이고, 클래스의 이름은 home-agent `pages.py` `guide`에 적혀 있다.
const KIT = `*{box-sizing:border-box}p,h2,h3{margin:0}h2{font-size:17px}button,input,select,textarea{font:inherit;color:inherit}button{margin:0;padding:0;border:0;background:none;text-align:left;cursor:pointer;-webkit-tap-highlight-color:transparent}`
  + `input,select,textarea{width:100%;min-height:40px;padding:8px 12px;border:1px solid var(--line);border-radius:10px;background:rgba(255,255,255,.05);font-size:16px}input[type=range]{min-height:28px;padding:0;border:0;background:none;accent-color:var(--goal)}input[type=checkbox]{width:20px;min-height:20px;accent-color:var(--goal)}`
  + `.lead{color:var(--accent);font-size:17px;font-weight:700}.group{margin:22px 0 8px;color:var(--hint);font-size:13px;font-weight:600}.box{padding:2px 16px;border-radius:16px;background:rgba(255,255,255,.05)}.box>*+*{border-top:1px solid rgba(255,255,255,.07)}`
  + `.row{display:flex;justify-content:space-between;align-items:center;gap:12px;width:100%;padding:12px 0;font-size:15px}.row>*{min-width:0}.hint{color:var(--hint);font-size:13px}.big{font-size:28px;font-weight:800;line-height:1.3}`
  + `.chips{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none}.chips::-webkit-scrollbar{display:none}:is(.lead,.hint,.box,.chips,.bar,input)+:is(.box,.chips,.bar,input){margin-top:12px}.chip{flex:none;min-height:34px;padding:6px 12px;border-radius:10px;background:rgba(255,255,255,.06);color:var(--hint);font-size:13px;font-weight:600}.chip.on{background:rgba(255,255,255,.16);color:#fff}`
  + `.mark{display:inline-block;padding:3px 9px;border-radius:8px;background:rgba(255,255,255,.08);color:var(--hint);font-size:13px;font-weight:600}.mark.ok{background:rgba(154,134,245,.18);color:var(--goal-soft)}.mark.todo{background:rgba(255,159,10,.16);color:var(--todo)}`
  + `.bar{height:8px;border-radius:4px;overflow:hidden;background:rgba(255,255,255,.1)}.bar>i{display:block;height:100%;border-radius:4px;background:var(--goal)}`;
// 컴포넌트의 스크립트가 쓰는 말. 밖으로는 높이, 간직할 값, 대화에 적을 말, 열 주소만 보낸다. 뒤의 셋은 사용자가 컴포넌트를 누르거나 적은 지 5초 안에만 보낸다.
const TOOLS = `let hand=0;["pointerdown","pointerup","keydown","input","change"].forEach((type)=>addEventListener(type,({isTrusted})=>{if(isTrusted)hand=performance.now()},true));`
  + `const tell=(value)=>parent.postMessage(value,"*"),held=(value)=>{if(hand&&performance.now()-hand<5000)tell(value)},keep=(value)=>held({keep:JSON.parse(JSON.stringify(value))}),say=(text)=>held({say:String(text)}),openUrl=(url)=>held({open:String(url)});`
  + `new ResizeObserver(()=>tell({height:Math.ceil(document.body.getBoundingClientRect().height)})).observe(document.body);`;
const json = (value) => JSON.stringify(value ?? null).replace(/</g, "\\u003c");
// 대화가 쓴 HTML 조각과 컴포넌트. 바깥 요청을 막은 iframe에 그리고, 글씨와 색은 앱과 같게 준다. 스크립트(`script`)가 있으면 앱과 출처가 다른 iframe에서 실행해, 앱의 값과 저장 공간에 닿지 못하게 한다.
// `keep(값)`은 사용자가 고른 값을 간직하고, `say(글)`은 대화에 적을 말을 건넨다. 주소는 `data`에 있는 것만 연다.
export const sandbox = ({ html, height, description, script, data, kept }, { keep, say } = {}) => {
  const root = getComputedStyle(document.documentElement), colors = [...COLORS.map((name) => `${name}:${root.getPropertyValue(name)}`), "--up:#ff5c5c", "--down:#5b9bff", "--goal:#9a86f5", "--goal-soft:#b9abfa", "--todo:#ffb340"].join(";");
  const node = el("iframe", "sheet", { title: description ?? "" }), size = (px, most) => { node.style.height = `${Math.min(most, Math.max(script ? 1 : 80, px))}px`; };
  node.setAttribute("sandbox", script ? "allow-scripts" : "");
  size(height, 900);
  node.srcdoc = `<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'${script ? "; script-src 'unsafe-inline'" : ""}"><meta name="viewport" content="width=device-width">`
    + `<style>:root{color-scheme:dark;${colors}}body{margin:0;font:14px/1.5 -apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Noto Sans KR",sans-serif;color:var(--text);word-break:keep-all}svg{display:block;max-height:100vh}${script ? `${KIT}body{display:flow-root;overflow:hidden}` : ""}</style><body>${html}`
    + (script ? `<script>${TOOLS}const data=${json(data)},kept=${json(kept)};</script><script>{${script.replace(/<\/(script)/gi, "<\\/$1")}\n}</script>` : "");
  if (!script) return node;
  const known = json(data);
  let seen = false, timer = 0;
  const heard = ({ source, data: said }) => {
    if (seen && !node.isConnected) return removeEventListener("message", heard);
    if (!node.contentWindow || source !== node.contentWindow || typeof said !== "object" || !said) return;
    seen = true;
    if (Number.isFinite(said.height)) return size(said.height, TALLEST);
    if ("keep" in said) { clearTimeout(timer); timer = setTimeout(() => keep?.(said.keep), SETTLE); }
    else if (!navigator.userActivation?.isActive) return;
    else if (typeof said.say === "string") say?.(said.say.slice(0, 300));
    else if (typeof said.open === "string" && said.open.startsWith("https://") && known.includes(JSON.stringify(said.open))) open(said.open);
  };
  addEventListener("message", heard);
  return node;
};

// 화면의 뿌리 마디(`node`)와, 화면을 버릴 때 부르는 `stop()`을 돌려준다. 입력 요소는 `data`를 바로 바꾸고 `edit()`를 부른다. 컴포넌트가 건넨 말은 `say(글)`로 보낸다. 서버에 알릴 단추를 누르면 `press(action, 단추의 글자)`를 부른다.
export function surface(components, data, { edit, press, say }) {
  const parts = new Map(components.map((part) => [part.id, part])), watchers = [], views = [];
  const now = (value) => (value?.["@path"] === undefined ? value : read(data, value["@path"]));
  // 값이 데이터의 자리면 그 자리가 바뀔 때마다 `apply`를 다시 부른다.
  const bind = (value, apply) => {
    if (value === undefined) return;
    if (value?.["@path"] !== undefined) watchers.push(() => apply(now(value)));
    apply(now(value));
  };
  const change = (value, next) => {
    write(data, value["@path"], next);
    edit();
    watchers.forEach((watch) => watch());
  };
  const stack = (kind) => ({ children, justify = "start", align = "stretch" }) => {
    const node = el("div", kind);
    Object.assign(node.style, { justifyContent: FLEX[justify], alignItems: FLEX[align] });
    node.append(...children.map(make));
    return node;
  };
  const field = (label, input, tag = "label") => {
    const node = el(tag, "field");
    if (label !== undefined) bind(label, (() => { const name = node.appendChild(el("span", "name")); return (text) => { name.textContent = text; }; })());
    node.append(input);
    return node;
  };
  // 글자를 적는 칸. 밖에서 바뀐 값만 칸에 넣어 적는 자리를 지킨다.
  const typing = (value, input, show = (v) => v ?? "", keep = (v) => v) => {
    bind(value, (v) => { if (input.value !== show(v)) input.value = show(v); });
    input.addEventListener("input", () => change(value, keep(input.value)));
    return input;
  };
  const draw = {
    Text: ({ text, variant }) => {
      const node = el("div", `text${variant === "caption" ? " caption" : ""}`);
      bind(text, (value) => node.replaceChildren(...rich(value ?? "")));
      return node;
    },
    Image: ({ url, description, fit = "fill", variant = "mediumFeature" }) => {
      const node = el("img", variant, { referrerPolicy: "no-referrer", decoding: "async" });
      node.style.objectFit = FIT[fit] || fit;
      bind(description ?? "", (text) => { node.alt = text; });
      node.addEventListener("error", () => { node.hidden = true; });
      bind(url, (src) => { node.hidden = !/^https:\/\//.test(src); if (!node.hidden) node.src = src; });
      return node;
    },
    Icon: ({ name }) => {
      const node = el("span", "icon");
      bind(name, (value) => { node.innerHTML = icon(value); });
      return node;
    },
    Row: stack("row"),
    Column: stack("column"),
    List: stack("column"),
    Card: ({ child }) => { const node = el("div", "box"); node.append(make(child)); return node; },
    Divider: ({ axis }) => el("div", axis === "vertical" ? "rule upright" : "rule"),
    Tabs: ({ tabs }) => {
      const node = el("div", "column"), line = node.appendChild(el("div", "tabs")), panes = tabs.map(({ child }) => make(child));
      const pick = (i) => { [...line.children].forEach((tab, j) => tab.classList.toggle("on", i === j)); panes.forEach((pane, j) => (pane.hidden = i !== j)); };
      tabs.forEach(({ title }, i) => {
        const tab = line.appendChild(button());
        bind(title, (text) => { tab.textContent = text; });
        tab.addEventListener("click", () => { feelSlide(); pick(i); });
      });
      node.append(...panes);
      pick(0);
      return node;
    },
    Button: ({ id, child, variant = "default", action }) => {
      const text = now(parts.get(child).text).replaceAll("**", ""), node = button(`act ${variant}`, { textContent: text });
      node.toggleAttribute("data-send", !!action.event);
      if (action.functionCall) bind(action.functionCall.args.url, (url) => { node.dataset.url = url; });
      node.addEventListener("click", () => {
        feelPress();
        if (action.functionCall) return open(now(action.functionCall.args.url));
        const { name, context = {} } = action.event;
        press({ name, sourceComponentId: id, context: Object.fromEntries(Object.entries(context).map(([key, value]) => [key, now(value)])) }, text);
      });
      return node;
    },
    TextField: ({ label, value, placeholder = "", variant }) => {
      const input = variant === "longText" ? el("textarea", "", { rows: 3 }) : el("input", "", { type: "text", ...(variant === "number" ? { inputMode: "decimal" } : {}) });
      bind(placeholder, (text) => { input.placeholder = text; });
      return field(label, typing(value, input));
    },
    CheckBox: ({ label, value }) => {
      const node = button("tick", { innerHTML: `${CHECK}<span></span>` });
      node.setAttribute("role", "checkbox");
      bind(label, (text) => { node.lastChild.textContent = text; });
      bind(value, (on) => node.setAttribute("aria-checked", String(!!on)));
      node.addEventListener("click", () => { feelSlide(); change(value, !now(value)); });
      return node;
    },
    ChoicePicker: ({ label, variant = "mutuallyExclusive", options, value, displayStyle = "checkbox", filterable }) => {
      const single = variant === "mutuallyExclusive", chips = displayStyle === "chips", list = el("div", chips ? "tabs" : "picks");
      const picks = options.map((option) => {
        const node = list.appendChild(button(chips ? "" : "tick", chips ? {} : { innerHTML: `${CHECK}<span></span>` })), name = chips ? node : node.lastChild;
        node.setAttribute("role", single ? "radio" : "checkbox");
        bind(option.label, (text) => { name.textContent = text; });
        node.addEventListener("click", () => {
          const held = now(value) ?? [], on = held.includes(option.value);
          if (single && on) return;
          feelSlide();
          change(value, single ? [option.value] : on ? held.filter((one) => one !== option.value) : [...held, option.value]);
        });
        return node;
      });
      if (single) list.setAttribute("role", "radiogroup");
      bind(value, (held) => picks.forEach((node, i) => {
        const on = !!held?.includes(options[i].value);
        node.classList.toggle("on", on);
        node.setAttribute("aria-checked", String(on));
      }));
      const node = field(label, list, "div");
      if (filterable) {
        const find = el("input", "", { type: "search", placeholder: "찾기" });
        find.addEventListener("input", () => picks.forEach((pick) => (pick.hidden = !pick.textContent.toLowerCase().includes(find.value.trim().toLowerCase()))));
        list.before(find);
      }
      return node;
    },
    Slider: ({ label, min = 0, max, value, steps: count }) => {
      const input = el("input", "", { type: "range", min, max, step: count ? (max - min) / count : max - min > 10 ? 1 : "any" }), node = field(label, input), shown = el("output");
      if (label === undefined) node.prepend(el("span", "name"));
      node.firstChild.after(shown);
      bind(value, (v) => {
        if (+input.value !== v) input.value = v ?? min;
        input.style.setProperty("--share", `${((v ?? min) - min) / (max - min) * 100}%`);
        shown.textContent = (+(v ?? min).toFixed(2)).toLocaleString("ko-KR");
      });
      input.addEventListener("input", () => change(value, +input.value));
      return node;
    },
    DateTimeInput: ({ label, value, enableDate, enableTime, min, max }) => {
      const type = enableDate && enableTime ? "datetime-local" : enableTime ? "time" : "date", input = el("input", "", { type });
      const show = (v) => (!v ? "" : type === "date" ? v.slice(0, 10) : type === "time" ? v.slice(v.indexOf("T") + 1).slice(0, 5) : v.slice(0, 16));
      bind(min, (v) => { input.min = show(v); });
      bind(max, (v) => { input.max = show(v); });
      return field(label, typing(value, input, show));
    },
    Sheet: (part) => sandbox(part, { say }),
    // 지도 아래에는 번호마다의 이름을 쓴다. 이름을 누르면 지도가 그 핀으로 옮긴다.
    Map: ({ pins, lines }) => {
      const node = el("div", "place-map"), names = el("ol"), light = (n) => [...names.children].forEach((row, i) => row.classList.toggle("on", i === n));
      const map = mapView(node, { pins, lines }, { pick: light });
      pins.forEach(({ name, note }, n) => {
        const row = names.appendChild(el("li")).appendChild(button());
        row.append(el("i", "", { textContent: n + 1 }), el("span", "", { textContent: name }), ...(note ? [el("small", "", { textContent: note })] : []));
        row.addEventListener("click", () => { feelPress(); light(n); map.focus(n); });
      });
      node.append(names);
      views.push(map);
      return node;
    },
    Part: ({ part, ...given }) => {
      const node = el("div");
      views.push(partView(node, part, given, { say }));
      return node;
    },
  };
  function make(id) {
    const part = parts.get(id), node = draw[part.component]?.(part) ?? el("div", "", { hidden: true });
    if (part.weight !== undefined) Object.assign(node.style, { flex: `${part.weight} 1 0`, minWidth: 0 });
    return node;
  }
  const root = el("div", "a2ui");
  root.append(make("root"));
  return { node: root, stop: () => views.forEach((view) => view.stop()) };
}

const UNDO = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8.5 5 4 9.5l4.5 4.5M4.5 9.5H14a5.2 5.2 0 0 1 0 10.5H9"/></svg>';
// 말 하나에서 바꾼 것. 줄마다 하나씩 쓰고, 바꾼 것을 볼 화면(`view`)이 있는 줄은 누르면 `go(view)`로 그 화면을 연다. 되돌릴 것이 있으면 오른쪽에 되돌리기 단추 하나를 둔다. 되돌린 줄은 긋고 그 사실을 쓴다. 되돌리지 못한 이유(`note`)는 그 아래에 쓴다.
const LINES = 4;
export const changed = (changes, undo, go, note = "") => {
  const node = el("div", "changes"), list = node.appendChild(el("ul"));
  changes.slice(0, LINES).forEach(({ text, undone, view }) => {
    const line = list.appendChild(el("li", undone ? "undone" : ""));
    if (view && !undone) {
      line.appendChild(button("go", { textContent: text })).addEventListener("click", () => { feelPress(); go(view); });
    } else line.append(el(undone ? "s" : "span", "", { textContent: text }));
    if (undone) line.append(el("small", "", { textContent: "되돌렸어요" }));
  });
  if (changes.length > LINES) list.append(el("li", "", { textContent: `외 ${changes.length - LINES}개` }));
  if (changes.some(({ undone }) => !undone)) {
    const back = button("undo", { innerHTML: UNDO });
    back.setAttribute("aria-label", "되돌리기");
    back.addEventListener("click", () => {
      feelPress();
      back.disabled = true;
      undo();
    });
    node.append(back);
  }
  if (note) node.append(el("p", "", { textContent: note }));
  return node;
};
// 웹에서 찾은 답의 출처. 함께 보이는 화면(`screen`)에 단추가 있는 출처는 뺀다.
export const sources = (links, screen) => {
  const shown = new Set([...(screen?.querySelectorAll("[data-url]") ?? [])].map((one) => one.dataset.url)), node = el("div", "links");
  links.filter(({ url }) => !shown.has(url)).forEach(({ name, url }) => node.appendChild(button("", { textContent: name })).addEventListener("click", () => { feelPress(); open(url); }));
  return node;
};

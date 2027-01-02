// @ts-nocheck
import { orb } from "./chat-orb";
import { changed, el, sources } from "./chat-screen";
import { pointed } from "../shared/dock";
import { GLIDE, motion } from "../shared/motion";
import { feelPress, feelSlide } from "../shared/telegram";
import { closeMic, level, listen, openMic, quiet, speak, wake } from "../shared/voice";
// 음성 모드. 원(`chat-orb.ts`)과 그 아래의 글(`NOW`)이 상태(`phase`)를 보인다. 듣는 상태(`hear`)는 말을 시작해서 서버가 글로 다 옮길 때까지, 작업하는 상태(`think`)는 답을 만들어 첫 소리가 날 때까지, 말하는 상태(`speak`)는 소리가 끝날 때까지다.
// 듣는 상태에서는 마이크(`mic`)도 보인다. 마이크가 켜져 말할 수 있으면 `ready`, 말소리가 들리면 `talk`이고, 다 듣고 글로 옮기는 동안에는 비어 있다. 대화를 열거나 마이크를 켜는 동안(`open`)에는 아직 말할 수 없다.
// 화면이 없으면 원을 가운데 크게 두고 그 아래에 글을 쓴다. 화면을 보는 동안에는 원이 아래 줄로 내려가고, 글은 화면과 아래 줄 사이에 쓴다.
// 넘기는 화면은 왼쪽부터 새것이다. 새 화면은 왼쪽에서 들어오고 보던 화면은 오른쪽으로 나간다. 이 화면을 연 뒤 띄운 화면이 없는 동안에는 원을 맨 왼쪽 자리로 세어, 지난 화면에서 되돌아올 수 있다.
const NOW = { open: "준비하고 있어요", rest: "눌러서 말하기", ready: "지금 말씀하세요", talk: "듣고 있어요", hear: "받아 적고 있어요", think: "작업하고 있어요. 누르면 멈춰요", speak: "말하고 있어요" };
const PRESS = { ready: ". 누르면 보내요", talk: ". 누르면 보내요", speak: ". 누르면 멈추고 들어요" };
const KEYS = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6.5h18V18H3zM6.5 10h.2M10.1 10h.2M13.7 10h.2M17.3 10h.2M6.5 14.3h.2M9.5 14.3h5M17.3 14.3h.2"/></svg>';
const TROUBLE = {
  NotAllowedError: "마이크를 쓸 수 없어요. 휴대폰 설정의 텔레그램에서 마이크를 켠 뒤 다시 시도해 주세요.",
  NotFoundError: "이 기기에서 마이크를 찾지 못했어요. 마이크를 연결한 뒤 다시 시도해 주세요.",
  NotReadableError: "다른 앱이 마이크를 쓰고 있어요. 그 앱을 닫은 뒤 다시 시도해 주세요.",
  NotSupportedError: "이 텔레그램에서는 마이크를 쓸 수 없어요. 텔레그램을 새로 받은 뒤 다시 열어 주세요.",
};
const base64 = (blob) => new Promise((done, fail) => {
  const reader = new FileReader();
  reader.onload = () => done(reader.result.split(",")[1]);
  reader.onerror = () => fail(reader.error);
  reader.readAsDataURL(blob);
});
// 가로로 이만큼 움직이면 화면을 넘기는 손길로 본다. 손을 뗄 때 폭의 이 비율을 넘겼거나 빠르게 밀었으면 넘긴다.
const SLOP = 8, FAR = .25, FAST = .4;

export function voiceMode(core, page, signal, turn) {
  const deck = el("div", "chat-screens"), dots = el("div", "chat-dots"), words = el("div", "chat-words"), now = el("p", "chat-now"), light = orb(level), ball = light.node;
  const box = el("div", "chat-voice"), keys = el("button", "chat-keys", { type: "button", innerHTML: KEYS });
  words.setAttribute("aria-live", "polite");
  keys.setAttribute("aria-label", "글로 대화하기");
  keys.addEventListener("click", turn);
  box.append(deck, dots, now, words);

  // `step`은 듣기나 말하기가 바뀔 때마다 하나 늘어, 앞 단계에서 기다리던 일이 늦게 끝나도 지금 단계를 바꾸지 않게 한다.
  // `starting`은 마이크를 켜고 있는 단계다.
  let on = false, phase = "rest", step = 0, starting = -1, ear = null, mouth = null, allowed = null, trouble = "";
  const set = (name, mic = "") => {
    phase = name;
    light.set(name, mic);
    now.textContent = NOW[mic || name];
    now.classList.toggle("on", !!mic);
    ball.setAttribute("aria-label", NOW[mic || name] + (PRESS[mic || name] ?? ""));
  };
  // 보낸 말의 상태. 서버가 녹음을 글로 옮기는 동안은 듣는 상태다.
  const working = ({ kind, state }) => ((state ? state.stage : kind) === "hear" ? "hear" : "think");
  const sent = () => phase === "think" || phase === "hear" && !ear;
  const hush = () => {
    step += 1;
    ear?.drop();
    mouth?.stop();
    ear = mouth = null;
  };
  const hear = async () => {
    hush();
    const mine = starting = step;
    set("open");
    if (trouble) { trouble = ""; draw(); }
    try {
      const found = await listen(() => { if (mine === step) set("hear", "talk"); });
      if (mine !== step) return found.drop();
      starting = -1;
      ear = found;
      set("hear", "ready");
      const sound = await ear.ended;
      if (mine !== step) return;
      ear = null;
      if (!sound) return set("rest");
      set("hear");
      const data = await base64(sound);
      if (mine === step) core.send({ kind: "hear", data, about: pointed(), screen: seen === null ? null : core.shown(seen) });
    } catch (error) {
      if (mine !== step) return;
      starting = -1;
      closeMic();
      trouble = TROUBLE[error.name] || TROUBLE.NotReadableError;
      set("rest");
      draw();
    }
  };
  // 손길로 들으면 앞 답의 남은 소리는 뒤에 와도 재생하지 않는다(`mute`).
  const tap = () => {
    if (core.run) core.run.mute = true;
    wake();
    hear();
  };
  ball.addEventListener("click", () => {
    if (phase === "think" && core.working() === true) { feelPress(); return core.stop(); }
    if (sent() || starting === step) return;
    feelPress();
    if (phase === "hear") ear.send(); else tap();
  });

  // 글. 알아들은 말, 처리하는 동안 지금 하는 일, 답, 바뀐 것, 출처를 차례로 쓴다.
  const says = (className, text) => text && words.append(el("p", className, { textContent: text }));
  const ask = (text, press) => {
    says("trouble", text);
    if (press) words.appendChild(el("button", "chat-again", { type: "button", textContent: "다시 시도" })).addEventListener("click", () => { feelPress(); press(); });
  };
  let written = "";
  const write = () => {
    const { run } = core, state = run?.state, changes = state?.changes.length ? state.changes : run?.undone.at(-1)?.changes ?? [];
    const key = JSON.stringify([state?.heard, state?.doing, state?.reply, state?.links, changes, run && [run.id, run.text, run.done, run.lost, core.notes.get(run.id)], trouble]);
    if (key === written) return;
    written = key;
    words.replaceChildren();
    says("heard", state?.heard || run?.text);
    if (run && !run.done && !state?.reply) says("doing", state?.doing);
    says("reply", state?.reply);
    if (changes.length) words.append(changed(changes, () => core.undo(run.id), core.go, core.notes.get(run.id)));
    if (state?.links.length) words.append(sources(state.links, core.screens.get(state.show)?.node));
    if (run?.lost) ask(run.lost, run.again);
    if (trouble) ask(trouble, tap);
  };

  // 화면 넘기기. `seen`은 보는 화면의 번호이고, 원을 보는 동안에는 `null`이다.
  const slides = new Map();
  let seen = null, fresh = false, drag = null, moved = false, timer = 0;
  const spot = (id) => core.deck.indexOf(id);
  const slide = (id) => {
    const { node, title } = core.screens.get(id);
    let one = slides.get(id);
    if (!one) slides.set(id, one = el("section", "chat-slide", { hidden: true }));
    if (one.lastChild !== node) one.replaceChildren(el("h3", "", { textContent: title }), node);
    if (!one.isConnected) deck.append(one);
    return one;
  };
  const put = (one, x) => { one.hidden = false; one.style.transform = x ? `translateX(${x})` : ""; };
  const still = () => {
    clearTimeout(timer);
    timer = 0;
    deck.classList.remove("move");
    slides.forEach((one, id) => { if (id === seen) put(one, ""); else one.hidden = true; });
  };
  // `side`가 -1이면 새로 볼 화면이 왼쪽에서, 1이면 오른쪽에서 들어온다. `dx`는 손가락이 이미 옮긴 거리다.
  const go = (id, side, dx = 0) => {
    const from = seen === null ? null : slides.get(seen);
    still();
    drag = null;
    seen = id;
    page.classList.toggle("wide", id === null);
    const to = id === null ? null : slide(id);
    if (from) put(from, `${dx}px`);
    if (to) put(to, `calc(${side * 100}% + ${dx}px)`);
    deck.offsetWidth;
    deck.classList.add("move");
    if (from) put(from, `${-side * 100}%`);
    if (to) put(to, "");
    timer = setTimeout(still, motion.matches ? 0 : GLIDE + 40);
    mark();
  };
  // 넘길 화면이 둘 이상이거나 원을 보는 동안 지난 화면이 있으면 점을 둔다. 원의 점은 그라데이션으로 칠한다.
  const mark = () => {
    const stops = [...(fresh ? [] : [null]), ...core.deck];
    dots.hidden = stops.length < 2;
    dots.replaceChildren(...stops.map((id) => {
      const dot = el("button", id === seen ? "on" : "", { type: "button" });
      dot.setAttribute("aria-label", id === null ? "말하기 보기" : `화면 보기: ${core.screens.get(id).title}`);
      dot.classList.toggle("orb", id === null);
      dot.addEventListener("click", () => { if (id !== seen) { feelSlide(); go(id, stops.indexOf(id) < stops.indexOf(seen) ? -1 : 1); } });
      return dot;
    }));
  };
  // 손가락을 왼쪽으로 밀면 지난 화면을, 오른쪽으로 밀면 새 화면을 본다. 왼쪽으로 넘길 화면이 없으면 사이드바(`chat-side.ts`)가 열리고, 오른쪽으로 넘길 화면이 없으면 뒤로 간다(`spare`).
  const beside = (dx) => {
    const i = spot(seen);
    if (dx < 0) return core.deck[i + 1];
    return i > 0 ? core.deck[i - 1] : i === 0 && !fresh ? null : undefined;
  };
  const spare = (dx) => beside(dx) === undefined;
  page.addEventListener("pointerdown", (event) => {
    moved = false;
    drag = on && event.isPrimary && !event.target.closest("input, textarea") && (seen === null || event.target.closest(".chat-screens")) ? { x: event.clientX, y: event.clientY, at: performance.now(), dx: 0 } : null;
  }, { signal });
  page.addEventListener("pointermove", (event) => {
    if (!drag) return;
    const dx = event.clientX - drag.x, dy = event.clientY - drag.y;
    if (!moved) {
      if (Math.hypot(dx, dy) < SLOP) return;
      if (Math.abs(dx) < Math.abs(dy) * 1.2 || spare(dx)) return void (drag = null);
      moved = true;
      still();
      try { page.setPointerCapture(event.pointerId); } catch {}
    }
    const id = beside(dx), side = dx < 0 ? 1 : -1;
    drag.dx = id === undefined ? dx / 3 : dx;
    still();
    if (seen !== null) put(slides.get(seen), `${drag.dx}px`);
    if (id != null) put(slide(id), `calc(${side * 100}% + ${drag.dx}px)`);
  }, { signal });
  const lift = (event) => {
    if (!drag || !moved) return void (drag = null);
    const { dx, at } = drag, id = beside(dx), side = dx < 0 ? 1 : -1, far = Math.abs(dx) > page.clientWidth * FAR || Math.abs(dx) / (performance.now() - at) > FAST;
    drag = null;
    if (id !== undefined && far && event.type === "pointerup") {
      feelSlide();
      return go(id, side, dx);
    }
    deck.classList.add("move");
    if (seen !== null) put(slides.get(seen), "");
    if (id != null) put(slides.get(id), `${side * 100}%`);
    timer = setTimeout(still, motion.matches ? 0 : GLIDE + 40);
  };
  ["pointerup", "pointercancel"].forEach((type) => page.addEventListener(type, lift, { signal }));
  // 마우스로 넘긴 뒤에 오는 누르기는 단추에 넘기지 않는다.
  page.addEventListener("click", (event) => { if (moved) { moved = false; event.stopPropagation(); event.preventDefault(); } }, { capture: true, signal });

  const draw = () => {
    if (!on) return;
    const { run } = core, show = run?.state?.show ?? null;
    if (sent() && core.busy()) set(working(run));
    slides.forEach((one, id) => { if (!core.screens.has(id)) { one.remove(); slides.delete(id); } });
    if (seen !== null && spot(seen) < 0) {
      seen = null;
      page.classList.add("wide");
    }
    if (show !== null && !run.shown && spot(show) >= 0) {
      run.shown = fresh = true;
      if (show !== seen) go(show, -1);
    }
    if (seen !== null) slide(seen);
    if (!drag && !timer) still();
    mark();
    page.querySelectorAll("[data-send]").forEach((node) => (node.disabled = core.busy()));
    now.hidden = !!(run?.lost || trouble);
    write();
  };
  set("open");
  signal.addEventListener("abort", light.rest, { once: true });
  return {
    voice: true, nodes: [box, ball], tools: [el("span", "gap"), keys], draw, spare,
    // 대화를 열면 마이크 허용을 묻고 바로 끈 뒤, 대화를 여는 요청이 끝나면 다시 켜서 듣는다. 글 모드에서 바꿨으면 바로 듣는다.
    enter: (first) => {
      on = true;
      light.play();
      page.classList.toggle("wide", seen === null);
      if (first) allowed = openMic().then(() => { if (!ear && starting !== step) closeMic(); }, () => {}); else if (core.busy()) set(working(core.run)); else hear();
    },
    leave: () => { on = false; light.rest(); hush(); quiet(); set("rest"); page.classList.remove("wide"); },
    hide: () => {
      if (phase === "speak") core.run.mute = true;
      if (sent()) return closeMic();
      hush();
      quiet();
      set("rest");
    },
    begin: (run) => { if (run.kind === "open") fresh = false; hush(); set(run.kind === "open" ? "open" : working(run)); },
    sound: async (run, sounds) => {
      const mine = step;
      if (run.kind === "open") await allowed;
      if (mine !== step || run.mute || document.hidden) return;
      mouth ||= speak(() => { if (mine === step) set("speak"); });
      sounds.forEach(mouth.add);
    },
    end: async (run) => {
      if (!on || run.mute) return;
      const mine = step;
      if (run.kind === "open") await allowed;
      if (mine !== step) return;
      if (mouth) {
        mouth.finish();
        await mouth.ended;
        if (mine !== step) return;
        mouth = null;
      }
      if (!run.lost && !document.hidden && (run.kind === "open" || run.state.asks)) hear(); else set("rest");
    },
  };
}

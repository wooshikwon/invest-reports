// @ts-nocheck
import "./chat-view.css";
import { conversation } from "./chat-core";
import { jobsPanel } from "./chat-jobs";
import { sidebar } from "./chat-side";
import { textMode } from "./chat-text";
import { voiceMode } from "./chat-voice";
import { homeFeed } from "../shared/homefeed";
import { keep } from "../shared/keep";
import { beat } from "../shared/live";
import { query, reveal } from "../shared/route";
import { feelPress } from "../shared/telegram";
import { MODE, wake } from "../shared/voice";
// 대화 조각. 대화 화면의 글씨는 모두 이 조각에 있고, 공개 화면(`chat.ts`)은 본인을 확인한 뒤에만 이 파일을 `import()`로 불러온다.
// 두 모드는 같은 대화(`chat-core.ts`)와 같은 A2UI 화면(`chat-screen.ts`)을 쓴다. 화면 아래 줄(`.chat-row`)의 왼쪽 끝에는 뒤로가기 단추를, 가운데와 오른쪽에는 모드마다의 단추(`tools`)를 둔다.
// 왼쪽으로 밀거나 제목 띠의 목록 단추를 누르면 대화의 목록이 있는 사이드바(`chat-side.ts`)를 연다. 오른쪽으로 밀면 뒤로 간다.
// 자판이 올라오면 화면을 자판 위에 남은 높이에 맞춘다(`typing`).
export function chatPage(page, { signal, mode, id, state, talk, deny }) {
  const feed = homeFeed(signal, () => {}, () => {}), row = Object.assign(document.createElement("div"), { className: "chat-row" }), bar = document.getElementById("issue-bar");
  const back = document.querySelector("button.back");
  let view = null;
  const core = conversation({ signal, feed, view: () => seen, deny: () => { view.leave(); deny(); } });
  const enter = (name, fresh) => {
    view?.leave();
    view = modes[name];
    page.dataset.mode = name;
    row.replaceChildren(back, ...view.tools);
    page.replaceChildren(...view.nodes, row);
    view.enter(fresh);
    view.draw();
  };
  const turn = (name) => {
    feelPress();
    if (name === "voice") wake();
    keep(MODE, name);
    enter(name, false);
  };
  const modes = { voice: voiceMode(core, page, signal, () => turn("text")), text: textMode(core, signal, () => turn("voice")) };
  const jobs = jobsPanel(page, bar, { ask: core.ask, open: core.open, signal }), side = sidebar(page, bar, core, signal, () => view, back, jobs);
  // 바꾼 것을 볼 화면을 연다. 뒤로 가면 보던 대화로 돌아오도록 그 번호를 주소에 적는다.
  core.go = (to) => {
    if ("job" in to) return jobs(to.job);
    query.set("talk", core.talk);
    history.replaceState(history.state, "", `?${query}`);
    reveal(to);
  };
  // 대화가 부르는 화면. 모드의 화면을 그릴 때 목록 단추의 점도 함께 그린다.
  const seen = { get voice() { return view.voice; }, begin: (run) => view.begin(run), sound: (...given) => view.sound(...given), end: (run) => view.end(run), draw: () => { view.draw(); side.draw(); } };
  // 홈 화면에 둔 앱에서는 자판이 올라오면 `innerHeight`도 함께 줄므로, 같은 폭에서 가장 컸던 높이와 견준다.
  let wide = 0, tall = 0;
  const room = () => {
    const { offsetTop, height } = visualViewport;
    if (wide !== innerWidth) [wide, tall] = [innerWidth, 0];
    tall = Math.max(tall, innerHeight, height);
    Object.assign(page.style, { top: `${offsetTop}px`, height: `${height}px` });
    bar.style.top = `${offsetTop}px`;
    page.classList.toggle("typing", tall - height > 120);
  };
  ["resize", "scroll"].forEach((type) => visualViewport.addEventListener(type, room, { signal }));
  signal.addEventListener("abort", () => { bar.style.top = ""; view.leave(); }, { once: true });
  document.addEventListener("visibilitychange", () => (document.hidden ? view.hide() : core.renew()), { signal });
  beat(1, core.renew, () => true, signal)();
  room();
  enter(mode, true);
  core.talk = talk;
  const { ask } = history.state || {};
  core.send({ kind: "open" }, { id, state }).then(() => {
    if (!ask || signal.aborted || core.busy()) return;
    history.replaceState({ ...history.state, ask: undefined }, "");
    core.send({ kind: "say", text: ask }, { text: ask });
  });
}

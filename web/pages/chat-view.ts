// @ts-nocheck
import "./chat-view.css";
import { conversation } from "./chat-core";
import { ring } from "./home-view";
import { jobsPanel } from "./chat-jobs";
import { sidebar } from "./chat-side";
import { textMode } from "./chat-text";
import { voiceMode } from "./chat-voice";
import { assetSaved } from "../shared/account";
import { mark, ownIcons } from "../shared/chrome";
import { join, lead, point, swap } from "../shared/dock";
import { homeCut, homeFeed, homeHeld } from "../shared/homefeed";
import { beat } from "../shared/live";
import { query, reveal, taken } from "../shared/route";
import { feelPress } from "../shared/telegram";
import { wake } from "../shared/voice";
// 대화 조각. 대화 화면의 글씨는 모두 이 조각에 있고, 공개 화면(`chat.ts`)은 본인을 확인한 뒤에만 이 파일을 `import()`로 불러온다.
// 두 모드는 같은 대화(`chat-core.ts`)와 같은 A2UI 화면(`chat-screen.ts`)을 쓴다. 글 모드는 화면 아래에 늘 있는 입력 칸(`dock.ts`)으로 적고, 음성 모드는 그 자리에 자기 단추(`tools`)를 둔다.
// 제목 띠는 리포트 화면의 머리 상자와 같은 자리에 대화의 제목과 연결, 알림, 대화 목록 단추를 둔다. 뒤로가기 단추는 입력 칸 안의 사진 단추 왼쪽에 두고, 음성 모드에서는 아래 줄의 왼쪽 끝에 둔다. 맡긴 일 화면(`chat-jobs.ts`)은 다른 세부 화면처럼 제목 띠의 왼쪽 끝에 둔다.
// 왼쪽으로 밀거나 대화 목록 단추를 누르면 대화의 목록이 있는 사이드바(`chat-side.ts`)를 연다. 오른쪽으로 밀면 뒤로 간다.
// 자판이 올라오면 화면을 자판 위에 남은 높이에 맞춘다. 입력 칸은 스스로 자판에 붙는다.
export function chatPage(page, { signal, mode, id, state, talk, deny }) {
  const lights = () => { mark("link-button", !!homeCut()); if (homeHeld()) ring(homeHeld(), assetSaved() ?? undefined); side.draw(); };
  const feed = homeFeed(signal, lights, lights), bar = document.getElementById("issue-bar");
  const back = document.querySelector("button.back");
  let view = null;
  const core = conversation({ signal, feed, view: () => seen, page: history.state?.place, deny: () => { view.leave(); deny(); } });
  const enter = (name, fresh) => {
    view?.leave();
    view = modes[name];
    page.dataset.mode = name;
    place();
    page.replaceChildren(...view.nodes);
    view.enter(fresh);
    view.draw();
  };
  const turn = (name) => {
    feelPress();
    if (name === "voice") wake();
    history.replaceState({ ...history.state, voice: name === "voice" }, "");
    enter(name, false);
  };
  // 제목을 아직 받지 못했으면 비워 두고, 새 대화이거나 제목을 짓는 중이면 "새 대화"로 쓴다. 맡긴 일 화면이 열려 있으면 그 화면의 제목을 둔다.
  const entitle = () => {
    if (document.querySelector(".chat-jobs")) return;
    bar.firstChild.textContent = core.title === null ? (core.run?.lost ? "대화" : "") : core.title || "새 대화";
    document.title = core.title || "대화";
  };
  const place = () => {
    const over = !!document.querySelector(".chat-jobs");
    swap(view.voice ? [...(over ? [] : [back]), ...view.tools] : null);
    if (over) document.body.append(back); else if (!view.voice) lead(back);
    room();
  };
  const modes = { voice: voiceMode(core, page, signal, () => turn("text")), text: textMode(core, signal) };
  const jobs = jobsPanel(page, bar, back, { ask: core.ask, open: core.open, entitle, place, signal }), side = sidebar(page, core, jobs, signal, { view: () => view, back });
  // 대화를 떠났다가 뒤로 오면 보던 대화로 돌아오도록 그 번호를 주소에 적는다.
  const leave = () => {
    query.set("talk", core.talk);
    history.replaceState(history.state, "", `?${query}`);
  };
  bar.append(ownIcons(side.open, leave));
  // 바꾼 것을 볼 화면을 연다.
  core.go = (to) => {
    if ("job" in to) return jobs(to.job);
    leave();
    reveal(to);
  };
  // 대화가 부르는 화면. 모드의 화면을 그릴 때 목록 단추의 점도 함께 그린다.
  const seen = { get voice() { return view.voice; }, begin: (run) => view.begin(run), sound: (...given) => view.sound(...given), end: (run) => view.end(run), draw: () => { view.draw(); side.draw(); entitle(); } };
  const room = () => {
    const { offsetTop, height } = visualViewport;
    Object.assign(page.style, { top: `${offsetTop}px`, height: `${height}px` });
    bar.style.top = `${offsetTop}px`;
    back.style.marginTop = back.parentNode === document.body ? `${offsetTop}px` : "";
  };
  ["resize", "scroll"].forEach((type) => visualViewport.addEventListener(type, room, { signal }));
  signal.addEventListener("abort", () => { bar.style.top = ""; view.leave(); join(null); }, { once: true });
  document.addEventListener("visibilitychange", () => (document.hidden ? view.hide() : core.renew()), { signal });
  beat(1, core.renew, () => true, signal)();
  join({ busy: core.busy, working: core.working, stop: core.stop, send: (text, photos) => view.send(text, photos), voice: () => turn("voice"), focus: () => jobs.close() });
  point(taken("about"));
  room();
  enter(mode, true);
  lights();
  if (!homeHeld()) feed.load();
  // 대화 밖의 사이드바에서 맡긴 일을 눌렀으면 그 화면부터 열고, 뒤로가기는 누른 화면으로 돌아간다.
  if (taken("jobs")) jobs(0, true);
  [core.talk, core.title] = [talk, talk === 0 ? "" : null];
  const { ask, photos = [] } = history.state || {};
  core.send({ kind: "open" }, { id, state }).then(() => {
    if (!ask || signal.aborted || core.busy()) return;
    history.replaceState({ ...history.state, ask: undefined, photos: undefined }, "");
    core.send({ kind: "say", text: ask, photos }, { text: ask, photos });
  });
}

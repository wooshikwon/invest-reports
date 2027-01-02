// @ts-nocheck
import "./links-view.css";
import { assetText } from "./asset-view";
import { confirming, rows, since } from "./home-view";
import { why } from "../shared/homefeed";
import { feelPress } from "../shared/telegram";
// 맡긴 일 화면. 사이드바의 "맡긴 일"을 누르면 대화 위에 열리고, 작업의 목록에서 하나를 누르면 그 작업의 상태와 실행 기록을 보인다.
// 작업은 대화에서 부탁해 만들고 고친다. 이 화면에서는 승인하고, 바로 실행하고, 멈추고, 다시 시작하고, 지운다. 뒤로가기 단추나 오른쪽으로 밀기로 한 단계씩 돌아가고, 입력 칸을 누르면 대화로 돌아간다.
// 화면을 보는 동안 `EVERY`마다 새로 받는다. 받은 값은 기기에 남기지 않는다.
const EVERY = 5000;
const STATE = { wait: ["orange", "승인 대기"], on: ["green", "켜짐"], off: ["", "멈춤"], done: ["", "끝남"] };
const RUN = { running: ["green", "하고 있어요"], told: ["green", "알림"], booked: ["green", "예약"], none: ["", "변화 없음"], failed: ["red", "실패"] };
const lamp = ([color, text]) => `<span class="state"><i class="lamp ${color}"></i>${text}</span>`;
const running = ({ state, next, runs }) => runs[0]?.state === "running" || state === "on" && Date.parse(next) <= Date.now();
const nowOf = (job) => lamp(running(job) ? RUN.running : job.now && job.runs[0]?.state === "failed" ? RUN.failed : STATE[job.state]);
const ALLOW = "승인하면 이 조건 안에서 자리를 찾아 한 번 예약하고 알려 드려요. 식당이 예약금을 받으면 요청하지 않고 먼저 여쭤봐요.";
const button = (name, text, kind = "") => `<button type="button" class="${kind}" data-do="${name}">${text}</button>`;

const item = (job) => `<button type="button" class="asset-item" data-job="${job.id}"><div><strong>${assetText(job.title)}</strong><small>${assetText(job.when)}</small></div>`
  + `<div>${nowOf(job)}${job.next && !running(job) ? `<small>다음 ${since({ at: job.next })}</small>` : ""}</div></button>`;
const line = (label, value) => `<div class="asset-item"><div>${label}</div><div>${assetText(value)}</div></div>`;
const past = (run) => `<div class="run"><div><time>${since(run)}</time>${lamp(RUN[run.state])}</div>${run.text ? `<p>${assetText(run.text)}</p>` : ""}</div>`;
const detail = (job) => `<h2>${assetText(job.title)}</h2><div class="job-state">${nowOf(job)}${job.next && !running(job) ? `<span>다음 ${since({ at: job.next })}</span>` : ""}</div><p class="job-task">${assetText(job.task)}</p>`
  + rows([line("때", job.when), job.until && line("기한", `${job.until.slice(5).replace("-", "/")}까지`)].filter(Boolean))
  + (job.booking.length ? `<mark>${job.state === "wait" ? "승인할 예약" : "승인한 예약"}</mark>${rows(job.booking.map(({ label, value }) => line(label, value)))}` : "")
  + (job.state === "wait" ? `<p class="job-note">${ALLOW}</p>` : "")
  + `<div class="job-does">${[job.state === "wait" && button("allow", "승인하고 시작", "main"), job.state === "on" && !job.now && button("run", "지금 실행"), job.state === "on" && button("pause", "멈추기"),
    (job.state === "off" || job.state === "done" && !job.booking.length) && button("resume", job.now ? "이어서 하기" : "다시 시작"), job.talk && button("talk", "대화 열기"), button("remove", "지우기")].filter(Boolean).join("")}</div>`
  + `<mark>실행 기록</mark>${job.runs.length ? job.runs.map(past).join("") : '<p class="job-note">아직 실행하지 않았어요.</p>'}`;

// `ask(body)`는 서버에 보내고 답을 받는다. `open(talk)`은 그 대화를 연다. 화면을 열고 닫을 때 `place()`로 뒤로가기 단추의 자리를 바꾸고, 닫을 때 `entitle()`로 대화의 제목을 다시 쓴다. 화면을 여는 함수를 돌려주고, 작업의 번호를 주면 그 작업부터 보인다.
export function jobsPanel(page, bar, back, { ask, open, entitle, place, signal }) {
  const panel = Object.assign(document.createElement("section"), { className: "chat-jobs links-page home" }), body = document.createElement("div");
  panel.append(body);
  let jobs = null, shown = 0, first = false, said = "", timer = 0, busy = false, swipe = null, quit = null;
  const title = (text) => { bar.firstChild.textContent = text; bar.classList.toggle("alone", panel.isConnected); place(); };
  const draw = () => {
    const job = jobs?.find(({ id }) => id === shown), y = panel.scrollTop;
    if (shown && jobs && !job) shown = 0;
    const text = said ? `<p class="job-note" role="status">${assetText(said)}</p>` : "";
    body.innerHTML = text + (!jobs ? (said ? "" : '<p class="status">맡긴 일을 불러오고 있어요.</p>') : job ? detail(job) : jobs.length ? rows(jobs.map(item))
      : '<p class="job-note">아직 맡긴 일이 없어요. 대화에서 "이사할 동네를 찾아 줘"나 "매일 아침 그 식당 예약이 열렸는지 확인해 줘"처럼 부탁하면 여기에 생겨요.</p>');
    body.querySelectorAll(".job-does button").forEach((one) => { one.disabled = busy; });
    panel.scrollTop = y;
  };
  const get = (request) => ask(request).then((value) => { if (value) [jobs, said] = [value.jobs, ""]; }, (error) => { said = error.said || why(error); }).then(() => { if (!signal.aborted && panel.isConnected) draw(); });
  const load = () => busy || document.hidden || get({ kind: "jobs" });
  const close = () => {
    if (!panel.isConnected) return;
    clearInterval(timer);
    quit?.();
    panel.remove();
    page.inert = false;
    bar.classList.remove("alone");
    entitle();
    place();
  };
  const step = () => {
    if (!shown) return close();
    [shown, said] = [0, ""];
    draw();
    panel.scrollTop = 0;
  };
  const send = (what, job) => {
    busy = true;
    draw();
    get({ kind: "job", job: job.id, do: what, mark: job.mark }).then(() => { busy = false; if (!signal.aborted) draw(); });
  };
  // 화면을 연 동안에는 대화의 뒤로가기 단추가 이 화면의 한 단계를 돌아간다. 대화보다 먼저 연 화면(`first`)의 목록에서는 대화를 연 화면으로 돌아간다.
  back.addEventListener("click", (event) => { if (!panel.isConnected || first && !shown) return; event.stopImmediatePropagation(); feelPress(); step(); }, { capture: true, signal });
  body.addEventListener("click", ({ target }) => {
    const row = target.closest("[data-job]"), what = target.closest("[data-do]")?.dataset.do;
    if (!row && !what) return;
    feelPress();
    if (row) {
      [shown, said] = [Number(row.dataset.job), ""];
      draw();
      panel.scrollTop = 0;
      return;
    }
    const job = jobs.find(({ id }) => id === shown);
    if (what === "talk") { close(); open(job.talk); }
    else if (what === "remove") quit = confirming("이 일을 지울까요?", "<p>하고 있으면 멈추고 실행 기록도 보이지 않아요.</p>", () => send("remove", job));
    else send(what, job);
  });
  panel.addEventListener("touchstart", ({ touches }) => { swipe = touches.length === 1 ? { x: touches[0].clientX, y: touches[0].clientY } : null; }, { passive: true });
  panel.addEventListener("touchend", ({ changedTouches: [touch] }) => {
    const dx = swipe && touch.clientX - swipe.x, dy = swipe && touch.clientY - swipe.y;
    swipe = null;
    if (dx > 60 && dx > 1.5 * Math.abs(dy)) back.click();
  }, { passive: true });
  signal.addEventListener("abort", () => { clearInterval(timer); quit?.(); panel.remove(); bar.classList.remove("alone"); }, { once: true });
  const show = (job = 0, alone = false) => {
    [shown, first, said, page.inert] = [job, alone, "", true];
    document.body.append(panel);
    title("맡긴 일");
    draw();
    panel.scrollTop = 0;
    load();
    clearInterval(timer);
    timer = setInterval(load, EVERY);
  };
  return Object.assign(show, { close });
}

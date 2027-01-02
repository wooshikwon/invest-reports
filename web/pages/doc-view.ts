// @ts-nocheck
import "./doc-view.css";
import { askSheet } from "./ask-sheet";
import { assetText } from "./asset-view";
import { holding } from "./holding";
import { sender } from "./home-view";
import { partView, planOf } from "./parts";
import { homeAsk } from "../shared/account";
import { regard } from "../shared/dock";
import { toast } from "../shared/motion";
import { scroller } from "../shared/scroller";
import { feelPress } from "../shared/telegram";
// 문서 조각. 목표 하나의 문서를 이름 탭으로 옮겨 가며 본다. 글씨는 모두 이 조각과 부품(`parts.ts`)에 있고, 공개 화면(`doc.ts`)은 Worker가 홈 값을 건넨 뒤에만 이 파일을 불러온다.
// 문서의 내용은 홈 값의 목표(`goals`)에 있는 `pages`, `spots`, `slots`이고, 지도에 그릴 길만 따로 받는다. 글은 대화가 고치며, 이 화면은 고른 장소와 준비물의 체크, 컴포넌트에서 고른 값만 바꾼다.
const COUNTED = ["days", "spots", "budget"], AGAIN = 6000, TIMES = 10;
const noted = ({ about, checked }) => [about, checked && `${+checked.slice(5, 7)}월 ${+checked.slice(8)}일 확인`].filter(Boolean).join(" · ");
export function docPage(page, feed, first, signal) {
  const send = sender(feed.act), bar = document.getElementById("issue-bar");
  page.innerHTML = `<div class="name-tabs" role="tablist"></div><div class="doc-body"></div>`;
  const tabs = page.querySelector(".name-tabs"), body = page.querySelector(".doc-body");
  // `id`는 보고 있는 문서, `spot`은 열자마자 펼칠 장소, `ways`는 받은 길이다.
  let id = +first, spot = history.state?.spot ?? null, goal = null, views = [], shape = "", named = "", ways = {}, asked = "", tries = 0, timer = 0;
  const here = () => goal?.pages.find((one) => one.id === id);
  const given = (n) => ({ spots: goal.spots, slots: goal.slots, tasks: goal.tasks, plan: planOf(goal), ways, meta: n ? "" : noted(here()) });
  const acts = (n) => ({
    pick: (slot, one) => send({ action: "page", do: "pick", slot, spot: one }).then((heard) => { if (heard === true) toast(`바꿨어요: ${goal.spots[one]?.name ?? ""}`); }),
    tick: (item, name, done) => send({ action: "page", do: "tick", page: id, part: n, item, name, done }),
    keep: (name, kept) => send({ action: "page", do: "keep", page: id, part: n, name, kept }),
    say: (text) => askSheet({ title: "이렇게 부탁할까요?", value: text, quote: here().name, placeholder: "부탁할 말을 적어 주세요", hints: [], told: (said) => `${goal.name} ${here().name} 문서에서: ${said}` }),
  });
  const close = holding(body, (part) => ({ label: `${here().name} › ${part}`, words: `${goal.name} ${here().name} 문서의 ${part}` }), signal);
  const clear = () => { views.forEach((view) => view.stop()); views = []; };
  // 길은 좌표를 가진 장소가 바뀌었을 때만 받는다. 서버가 아직 받지 못한 길이 있으면(`more`) 잠시 뒤 다시 받고, 그동안은 두 곳을 곧게 잇는다.
  const road = () => {
    const now = JSON.stringify([goal.id, Object.entries(goal.spots).map(([key, { at }]) => [key, at]), goal.pages.map(({ parts }) => parts.filter(({ kind }) => kind === "days"))]);
    if (now === asked || !here()?.parts.some(({ kind }) => kind === "days")) return;
    asked = now;
    tries = 0;
    const load = () => homeAsk("/act", { action: "page", do: "ways", goal: goal.id }).then((found) => {
      if (signal.aborted || asked !== now || !found?.ways) return;
      ways = found.ways;
      draw();
      if (found.more && ++tries < TIMES) timer = setTimeout(load, AGAIN);
    }, () => {});
    clearTimeout(timer);
    load();
  };
  // 부품의 종류와 순서가 그대로면 값만 바꿔, 펼친 곳과 지도를 그대로 둔다.
  const draw = () => {
    const doc = here(), names = JSON.stringify(goal?.pages.map((one) => [one.id, one.name]));
    if (!doc) {
      clear();
      shape = named = "";
      tabs.replaceChildren();
      close();
      regard(null);
      body.innerHTML = '<p class="status">지운 문서예요.</p>';
      return;
    }
    regard({ label: `${goal.name} › ${doc.name}`, words: `${goal.name} ${doc.name} 문서를 보면서` });
    bar.textContent = goal.name;
    if (names !== named) {
      named = names;
      tabs.innerHTML = goal.pages.map((one) => `<button type="button" role="tab" data-doc="${one.id}">${assetText(one.name)}</button>`).join("");
    }
    [...tabs.children].forEach((tab) => { const on = +tab.dataset.doc === id; tab.classList.toggle("on", on); tab.setAttribute("aria-selected", on); });
    const now = JSON.stringify([id, doc.parts.map(({ kind }) => kind), !!doc.lead]), head = body.querySelector(".doc-head");
    const words = doc.lead || !COUNTED.includes(doc.parts[0]?.kind), lines = `${doc.lead ? `<p class="lead" data-block="결론">${assetText(doc.lead)}</p>` : ""}${words && !COUNTED.includes(doc.parts[0]?.kind) && noted(doc) ? `<p class="meta">${assetText(noted(doc))}</p>` : ""}`;
    if (now === shape) {
      if (head.innerHTML !== lines) head.innerHTML = lines;
      return views.forEach((view, n) => view.fill(doc.parts[n], given(n)));
    }
    shape = now;
    clear();
    body.innerHTML = '<div class="doc-head part"></div>';
    body.firstChild.innerHTML = lines;
    views = doc.parts.map((part, n) => partView(body, part, given(n), acts(n)));
    const on = tabs.querySelector(".on");
    tabs.scrollLeft = on.offsetLeft - (tabs.clientWidth - on.offsetWidth) / 2;
  };
  const show = () => {
    if (spot == null || !here()) return;
    const row = views.reduce((found, view) => found || view.focus(spot), null);
    // 한 번 펼친 장소는 기록에서 지워, 다른 화면에 다녀오면 보던 자리로 돌아오게 한다.
    spot = null;
    history.replaceState({ ...history.state, spot }, "");
    // 지도와 제목 띠에 가리지 않게 화면 가운데에 보인다.
    row?.scrollIntoView({ block: "center" });
  };
  tabs.addEventListener("click", ({ target }) => {
    const tab = target.closest("[data-doc]");
    if (!tab || +tab.dataset.doc === id) return;
    feelPress();
    close();
    id = +tab.dataset.doc;
    const query = new URLSearchParams(location.search);
    query.set("doc", id);
    history.replaceState({ ...history.state, spot: null }, "", `?${query}`);
    draw();
    road();
    scroller.scrollTo(0, 0);
  });
  signal.addEventListener("abort", () => { clearTimeout(timer); clear(); }, { once: true });
  return ({ data }) => {
    goal = data.goals?.find((one) => one.pages?.some((doc) => doc.id === id)) ?? data.goals?.find((one) => one.id === goal?.id) ?? null;
    draw();
    if (!goal) return;
    show();
    road();
  };
}

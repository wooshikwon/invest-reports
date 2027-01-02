// @ts-nocheck
import { homeAsk } from "../shared/account";
import { homeHeld, why } from "../shared/homefeed";
import { taken } from "../shared/route";
import { feelPress } from "../shared/telegram";
import { quiet } from "../shared/voice";
// 대화 화면(`?chat=1`)은 화면 아래에 늘 있는 입력 칸(`dock.ts`)이 여는 화면이다. 입력 칸을 누르면 글 모드로, 마이크 단추를 누르면 음성 모드로 연다.
// 말과 화면은 invest-home Worker(`POST /chat`)가 본인을 확인한 뒤에만 건네고, 기기에는 아무것도 적지 않는다. 화면을 그리는 글씨는 대화 조각(`chat-view.ts`)에 있고, 본인을 확인한 뒤에야 조각을 불러온다.
// 알림에서 열었으면 주소의 `talk`에 적힌 대화를, 사이드바에서 골랐으면 기록의 `talk`에 적힌 대화를 연다. 0이면 새 대화다. 둘 다 없으면 대화를 연 화면(`place`)에서 하던 대화를 서버가 고른다. 홈 값을 받아 둔 문서는 본인을 이미 확인했으므로 조각을 바로 불러오고, 대화를 여는 요청(`open`)은 조각이 보낸다.
export function mount(root, { signal, talk: linked }) {
  const talk = taken("talk") ?? linked, name = document.createElement("span");
  document.title = "대화";
  document.getElementById("issue-bar").replaceChildren(name);
  const page = Object.assign(document.createElement("div"), { className: "chat-page" });
  root.replaceChildren(page);
  // 다른 화면이 보낼 말을 기록에 적어 열었으면(`ask`) 조각이 그 말을 한 번 보낸다.
  const mode = history.state?.voice ? "voice" : "text", id = crypto.randomUUID(), status = (text, more = "") => { page.innerHTML = `<p class="status">${text}</p>${more}`; };
  const failed = (text) => { name.textContent = "대화"; status(text, '<div class="news-box"><button type="button" class="more" data-retry>다시 시도</button></div>'); };
  // 조각을 받지 못했으면 문서를 다시 연다. 새 판을 게시한 뒤에는 앞 문서가 아는 조각의 파일이 없다.
  let retry = () => load();
  const draw = (state = null) => import("./chat-view").then((chunk) => signal.aborted || chunk.chatPage(page, { signal, mode, id, state, talk, deny }), () => {
    if (signal.aborted) return;
    retry = () => location.reload();
    failed("대화 화면을 불러오지 못했어요.");
  });
  const deny = () => { name.textContent = "대화"; status("본인 계정에서만 볼 수 있어요."); };
  const load = () => {
    status("대화를 불러오고 있어요.");
    homeAsk("/chat", { kind: "open", id, rev: 0, voice: mode === "voice", talk, page: history.state?.place }).then((state) => { if (!signal.aborted) state ? draw(state) : deny(); },
      (error) => signal.aborted || failed(why(error)));
  };
  page.addEventListener("click", (event) => {
    if (!event.target.closest("[data-retry]")) return;
    feelPress();
    retry();
  });
  if (homeHeld()) draw(); else load();
}
export const unmount = quiet;

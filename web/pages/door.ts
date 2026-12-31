// @ts-nocheck
import { enter, join, joined, prepare } from "../shared/device";
import { feelPress } from "../shared/telegram";
// 홈 화면 앱의 로그인 상자. 홈 페이지(`home.ts`)와, 알림처럼 본인만 보는 화면(`route.ts`)의 자리에 둔다.
// 등록한 앱은 상자를 띄우며 바로 Face ID를 묻고, 띄우지 못하면 단추로 연다. 등록하지 않은 앱은 텔레그램에서 연 미니 앱의 알림 설정에서 만든 숫자 8개의 코드를 받는다.
// 로그인하면 문서를 다시 열어 보던 화면을 그린다.
const FAIL = "Face ID 확인을 마치지 못했어요. 다시 눌러 주세요.";
export function doorway(box, signal) {
  const draw = (known) => {
    box.innerHTML = known
      ? '<div class="door"><p class="lead">Face ID로 확인하면 열려요.</p><button type="button" class="go">Face ID로 열기</button><button type="button" class="turn">등록 코드로 열기</button><p class="note" role="alert"></p></div>'
      : `<div class="door"><p class="lead">텔레그램에서 연 미니 앱의 알림 화면, 설정 탭에서 등록 코드를 만들어 적어 주세요. 한 번 등록하면 다음부터 Face ID로 열려요.</p>
          <input type="text" inputmode="numeric" autocomplete="off" maxlength="9" placeholder="숫자 8개" aria-label="등록 코드"><button type="button" class="go" disabled>등록하기</button>
          <button type="button" class="turn">이미 등록했어요</button><p class="note" role="alert"></p></div>`;
    const go = box.querySelector(".go"), note = box.querySelector(".note"), field = box.querySelector("input");
    const code = () => field.value.replace(/\D/g, "");
    const pass = async (work, quiet) => {
      go.disabled = true;
      note.textContent = "";
      try {
        await work();
        if (!signal.aborted) location.reload();
      } catch (error) {
        if (signal.aborted) return;
        go.disabled = false;
        if (!quiet) note.textContent = error.said || (error instanceof DOMException ? FAIL : "서버에 연결하지 못했어요. 잠시 뒤 다시 눌러 주세요.");
        prepare().catch(() => {});
      }
    };
    field?.addEventListener("input", () => { go.disabled = code().length !== 8; });
    go.addEventListener("click", () => { feelPress(); pass(known ? enter : () => join(code())); });
    box.querySelector(".turn").addEventListener("click", () => { feelPress(); draw(!known); });
    prepare().catch(() => {});
    return pass;
  };
  const pass = draw(joined());
  if (joined()) pass(enter, true);
}
export function mount(root, { signal, title }) {
  document.title = document.getElementById("issue-bar").textContent = title;
  root.replaceChildren(document.createElement("div"));
  doorway(root.firstElementChild, signal);
}
export function unmount() {}

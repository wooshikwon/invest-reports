// @ts-nocheck
import { HOME_APP } from "./device";
// 홈 화면에 둔 앱에서 iOS는 자판이 한 번 올라왔다 내려간 뒤 화면 높이를 상태 표시줄의 높이만큼 짧게 재고, 아래에 붙인 것을 모두 그만큼 띄운다.
// 본문을 그리지 않았다가 바로 다시 그리면 높이를 새로 잰다. 그사이에 화면을 칠하지 않으므로 깜빡이지 않는다. 안에서 민 상자의 자리는 되돌린다.
// 자판은 적는 칸이 보이게 문서를 밀어 올리기도 하므로, 자판이 내려가면 문서를 제자리에 둔다.
const SLACK = 4, SETTLED = 400;
const typing = () => document.activeElement?.matches("input, textarea, [contenteditable]");
const remeasure = () => {
  const full = innerWidth > innerHeight ? Math.min(screen.width, screen.height) : Math.max(screen.width, screen.height);
  if (typing() || document.hidden) return;
  scrollTo(0, 0);
  if (full - innerHeight <= SLACK) return;
  const moved = [...document.body.querySelectorAll("*")].filter((node) => node.scrollTop || node.scrollLeft).map((node) => [node, node.scrollTop, node.scrollLeft]);
  document.body.style.display = "none";
  void document.body.offsetHeight;
  document.body.style.display = "";
  moved.forEach(([node, top, left]) => Object.assign(node, { scrollTop: top, scrollLeft: left }));
  visualViewport.dispatchEvent(new Event("resize"));
};
export function initViewport() {
  if (!HOME_APP) return;
  addEventListener("focusout", () => setTimeout(remeasure, SETTLED));
  document.addEventListener("visibilitychange", () => setTimeout(remeasure, SETTLED));
}

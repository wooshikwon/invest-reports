// @ts-nocheck
// 본문을 스크롤하는 상자. 문서는 화면 크기로 두고 스크롤하지 않으며, 본문은 이 상자 안에서만 지나간다(`styles.css`).
export const scroller = document.getElementById("scroller");
// 뒤로 가기로 돌아온 화면을 떠나기 전 위치(`y`)로 옮긴다. 2초 안에 늦게 그린 내용이 본문(`box`)의 높이를 바꾸면 다시 옮긴다.
// 사용자가 화면을 움직였거나, 화면을 바꿨거나(`signal`), 떠나기 전 위치에 닿았으면 더 옮기지 않는다.
export const reach = (y, box, signal) => {
  if (signal.aborted || scroller.scrollTop !== 0 || !y) return;
  let placed = 0;
  const place = () => {
    if (signal.aborted || scroller.scrollTop !== placed || placed === y) return watch.disconnect();
    scroller.scrollTo(0, y);
    placed = scroller.scrollTop;
  };
  const watch = new ResizeObserver(place);
  place();
  watch.observe(box);
  setTimeout(() => watch.disconnect(), 2000);
};

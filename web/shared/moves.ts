// @ts-nocheck
// 종목 뉴스 회차의 급등락 사유를 보일지 정한다. 종목 상세의 급등락 분석 블록(`pages/stock.ts`)과 한 눈에 보기 지도의 테두리(`pages/market.ts`)가 같은 판정을 쓴다.
// 급등락 사유를 보이는 기간.
const MOVE_HOURS = 24;
// `value`는 사유의 종목 값 {등락(`change`), 구간 첫 체결가(`first`), 방향(`direction`), 기준(`basis`)}이고, `time`은 회차 시작 시각, `price`는 지금 체결가(모르면 null)다.
// 회차 시작 뒤 `MOVE_HOURS`시간이 지났거나, 기준이 `close`인 사유에서 구간 첫 체결가 대비 지금 체결가의 등락을 사유 방향으로 잰 값이 사유 등락 절댓값의 절반보다 작으면 거짓이다.
// 기준이 `peak`인 사유는 장중에 움직였다가 돌아온 일을 설명하므로 되돌림으로 가리지 않는다.
export const moveShown = (value, time, price) => {
  if (Date.now() - Date.parse(time) >= MOVE_HOURS * 36e5) return false;
  if (value.basis !== "close" || price == null) return true;
  return (value.direction === "up" ? 1 : -1) * (price / value.first - 1) * 100 >= Math.abs(value.change) / 2;
};

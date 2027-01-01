// @ts-nocheck
// 사용자가 단추로 고른 화면 상태는 기기(`localStorage`)에 남기고, 다음에 열 때도 남긴 값으로 보인다. 값을 바꾸면 바꾼 값을 다시 남긴다.
// 남기는 상태는 내 투자 절과 내 자산 절의 금액 단위·카드 사용액 빼기 단추, 자리마다의 평가 금액 가리기와 판단 보기 단추(`asset-view`), 거래 내역의 출처 필터와 조회 기간(`asset-view`),
// 주가 카드의 예측 단추(`aim`), 선·봉 단추(`chart-kind`), 머리 상자의 지수 단추(`index`), 시장 페이지에서 고른 상단 탭의 이름(`market-view`)이다. 읽은 알림의 번호(`READ`), 접은 요약 카드와 그 글을 쓴 때(`brief`), 목표 페이지가 있는지(`goals`)도 남긴다. 상태마다 이름 하나에 값을 JSON으로 적는다.
export const kept = (name) => { try { return JSON.parse(localStorage.getItem(name)); } catch { return null; } };
export const READ = "alerts-read";
export const keep = (name, value) => { try { localStorage.setItem(name, JSON.stringify(value)); } catch {} };

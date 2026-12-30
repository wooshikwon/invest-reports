// @ts-nocheck
import { homeAsk } from "./account";
// 홈 값의 요청과 보관. 홈 페이지(`pages/home.ts`)와 월별 내역 화면(`pages/ledger.ts`)이 함께 쓴다.
// 은행·카드 내역과 일정은 기기에 적지 않고, 받은 값(`held`)은 문서가 열려 있는 동안만 기억해 그 자리에서 다시 그린 화면이 쓴다.
let held = null;
export const homeHeld = () => held;
// 홈 값을 받지 못한 이유.
const WHY = { 504: "홈 서버의 답이 늦어요.", stale: "미니 앱을 연 지 하루가 지났어요. 미니 앱을 다시 열면 새로 받아요." };
// 받은 홈 값은 `heard(data)`로, 받지 못한 이유와 오류는 `lost(why, error)`로 넘긴다. 본인이 아니라고 답하면(403) `data`는 `null`이고 받아 둔 값을 지운다.
export function homeFeed(signal, heard, lost) {
  let acts = 0;
  const take = (data) => { held = data; heard(data); };
  const load = () => {
    const begun = acts;
    return homeAsk().then((data) => { if (!signal.aborted && begun === acts) take(data); },
      (error) => { if (!signal.aborted && begun === acts) lost(WHY[error.message] || "홈 서버에 연결하지 못했어요.", error); });
  };
  // 정기 항목 결정이나 분류를 보내고 바뀐 홈 값을 받는다. 그사이 먼저 떠난 요청이 가져온 옛 값은 버린다(`acts`).
  // 답을 받지 못했어도 서버가 처리했을 수 있으므로 홈 값을 다시 받아 서버에 적힌 상태를 그린다. 서버가 처리했으면 `true`를, 아니면 응답 상태나 오류 문구를 돌려준다.
  const act = (body) => {
    acts += 1;
    return homeAsk("/act", body).then((data) => { acts += 1; if (!signal.aborted) take(data); return true; }, (error) => { acts += 1; return load().then(() => error.message); });
  };
  return { load, act };
}

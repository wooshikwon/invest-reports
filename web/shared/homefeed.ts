// @ts-nocheck
import { homeAsk } from "./account";
// 홈 값의 요청과 보관. 홈 페이지(`pages/home.ts`), 투자 페이지(`pages/asset.ts`), 자산 상세 내역 화면(`pages/ledger.ts`)이 함께 쓴다.
// 은행·카드 내역과 일정은 기기에 적지 않고, 받은 값(`held`)은 문서가 열려 있는 동안만 기억해 그 자리에서 다시 그린 화면이 쓴다.
// 서버가 메모를 읽는 동안에는 `WAIT`마다 새로 받아 처리 결과를 보인다.
const WAIT = 3000;
let held = null, acts = 0, asking = null, waiting = 0, last = Promise.resolve(), again = 0;
export const homeHeld = () => held;
// 홈 값을 받지 못한 이유.
const WHY = { 504: "홈 서버의 답이 늦어요.", stale: "미니 앱을 연 지 하루가 지났어요. 미니 앱을 다시 열면 새로 받아요." };
// 홈 값을 듣는 화면들. 어느 화면이 부른 요청이든 받은 값은 모두에게 알린다.
const ears = new Set();
const take = (data) => {
  held = data;
  ears.forEach((ear) => ear.heard(data));
  clearTimeout(again);
  if (ears.size && data?.memos.some((memo) => memo.state === "reading")) again = setTimeout(load, WAIT);
};
// 여러 화면이 함께 부르면 한 번만 받는다. 먼저 떠난 요청이 결정을 보낸 뒤에 가져온 옛 값과, 답을 기다리는 결정(`waiting`)이 있는 동안 가져온 값은 버린다(`acts`).
const load = () => {
  if (asking) return asking;
  const begun = acts, sent = homeAsk().then((data) => { if (begun === acts && !waiting) take(data); },
    (error) => { if (begun === acts && !waiting) ears.forEach((ear) => ear.lost(WHY[error.message] || "홈 서버에 연결하지 못했어요.", error)); }).finally(() => { if (asking === sent) asking = null; });
  return (asking = sent);
};
// 제안의 결정, 분류, 메모, 체크를 보내고 바뀐 홈 값을 받는다.
// 답을 받지 못했어도 서버가 처리했을 수 있으므로 홈 값을 다시 받아 서버에 적힌 상태를 그린다. 서버가 처리했으면 `true`를, 아니면 응답 상태나 오류 문구를 돌려준다.
// 이어 보낸 결정은 앞 결정의 답을 받은 뒤 차례로 보낸다. 마지막 답에 앞 결정이 모두 있으므로 마지막 답만 그리고, 결과는 그린 뒤에 돌려준다.
const act = (body) => {
  const turn = (step) => { acts += 1; asking = null; waiting += step; };
  turn(1);
  const sent = last.then(() => homeAsk("/act", body));
  last = sent.catch(() => {});
  return sent.then((data) => { turn(-1); return waiting ? last.then(() => true) : (take(data), true); },
    (error) => { turn(-1); return (waiting ? last : load()).then(() => error.message); });
};
// 받은 홈 값은 `heard(data)`로, 받지 못한 이유와 오류는 `lost(why, error)`로 넘긴다. 본인이 아니라고 답하면(403) `data`는 `null`이고 받아 둔 값을 지운다.
export function homeFeed(signal, heard, lost) {
  const ear = { heard, lost };
  ears.add(ear);
  signal.addEventListener("abort", () => ears.delete(ear), { once: true });
  return { load, act };
}

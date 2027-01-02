// @ts-nocheck
import { aged, locked, pass } from "./device";
// 홈, 목표, 라이프, 자산 페이지는 본인 텔레그램 계정으로 연 리포트 화면의 맨 앞 네 페이지다. 자산 페이지의 계좌 요약은 invest-account Worker가, 홈과 목표, 라이프 페이지가 쓰는 홈 값(은행·카드 내역, 일정, 목표, 정기 항목 제안, 건강과 식사, 사람 기록)은 invest-home Worker가
// 텔레그램 서명과 사용자 ID를 검증한 뒤에만 건넨다. 텔레그램 앱 안에서 연 화면과 로그인한 홈 화면 앱은 서명(`device.ts` `pass`)을 두 Worker에 보내고, 본인 계정인지는 Worker만 판정한다. Worker가 403을 답하면
// `sessionStorage`에 Worker마다 거절 표시(`ASSET_DENIED`, `HOME_DENIED`)를 적어 같은 세션에서는 그 Worker에 다시 묻지 않는다.
// Worker는 서명한 지 하루가 지난 서명을 거절하므로, 하루 넘게 열어 둔 화면은 요청하지 않고 받아 둔 값을 그대로 둔다.
export const ASSET = "자산", ASSET_FLAG = "asset", ASSET_DENIED = "asset-denied";
export const ASSET_URL = "https://invest-account.wonwooshik.workers.dev";
export const HOME = "홈", GOAL = "목표", LIFE = "라이프", HOME_DENIED = "home-denied";
export const HOME_URL = "https://invest-home.wonwooshik.workers.dev";
export const refused = (mark) => { try { return !!sessionStorage.getItem(mark); } catch { return false; } };
// 본인 확인이 필요한 요청 하나. 본인 계정이 아니면 `null`을 돌려주고, 받지 못하면 응답 상태를 문구로 쓰고 서버가 적은 이유를 `said`에 담은 오류를, 하루 넘게 열어 둔 화면이면 "stale" 오류를 던진다.
// 두 Worker 모두 CORS에서 추가 헤더를 허용하지 않으므로 본문만 보낸다.
const signed = async (url, body, mark) => {
  if (!new URLSearchParams(pass()).has("user") || refused(mark)) return null;
  if (aged(pass())) throw new Error("stale");
  const response = await fetch(url, { method: "POST", body, cache: "no-store" });
  if (response.status === 403) {
    try { sessionStorage.setItem(mark, "1"); } catch {}
    return null;
  }
  if (!response.ok) throw Object.assign(new Error(response.status), { said: await response.json().then(({ error }) => error, () => "") });
  return response.json();
};
// 홈과 자산 페이지가 함께 계좌 요약을 부르면 한 번만 받는다.
let asking = null;
export const account = () => (asking ||= signed(ASSET_URL, pass(), ASSET_DENIED).finally(() => { asking = null; }));
export const assetSaved = () => { try { return JSON.parse(sessionStorage.getItem(ASSET_FLAG)); } catch { return null; } };
// 자산 페이지를 한 번이라도 연 본인 기기인지. 로그인하지 않은 홈 화면 앱은 거짓이다.
export const assetFlagged = () => { try { return !locked() && localStorage.getItem(ASSET_FLAG) === "1"; } catch { return false; } };
// 홈 값(`/`)이나 연결 상태(`/links`)를 받거나 결정, 분류, 메모, 식사, 사람(`/act`)이나 대화의 말(`/chat`)을 보낸다. `/act`도 바뀐 홈 값 전체를 돌려주고, 사진을 달라는 요청에만 사진을 돌려준다.
export const homeAsk = (path = "/", body = {}) => signed(`${HOME_URL}${path}`, JSON.stringify({ initData: pass(), ...body }), HOME_DENIED);

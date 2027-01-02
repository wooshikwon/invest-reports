// @ts-nocheck
import { tg } from "./telegram";
// 본인 확인에 쓰는 서명(`pass`). 텔레그램 안에서 연 화면은 텔레그램이 준 initData를, 아이폰의 홈 화면에 추가한 앱은 passkey(Face ID)로 로그인해 받은 같은 형식의 서명을 쓴다.
// 홈 화면 앱은 invest-account Worker의 `POST /device`에 등록하고 로그인한다. 기기에는 서명(`PASS`)과 등록 여부(`JOINED`)만 남긴다.
const PASS = "pass", JOINED = "joined", DAY = 86000;
const URL_DEVICE = "https://invest-account.wonwooshik.workers.dev/device";
export const HOME_APP = !tg?.initData && (navigator.standalone === true || matchMedia("(display-mode: standalone)").matches);
const read = (name) => { try { return localStorage.getItem(name); } catch { return null; } };
export const pass = () => tg?.initData || (HOME_APP && read(PASS)) || "";
// Worker는 서명한 지 하루가 지난 서명을 거절한다.
export const aged = (given) => Date.now() / 1000 - (Number(new URLSearchParams(given).get("auth_date")) || 0) > DAY;
// 홈 화면 앱에서 로그인이 필요한지. 필요하면 본인 화면 자리에 로그인 상자(`pages/door.ts`)를 둔다.
export const locked = () => HOME_APP && (!pass() || aged(pass()));
export const joined = () => !!read(JOINED);

const encode64 = (buffer) => btoa(String.fromCharCode(...new Uint8Array(buffer))).replaceAll("+", "-").replaceAll("/", "_").replaceAll("=", "");
export const decode64 = (text) => Uint8Array.from(atob(text.replaceAll("-", "+").replaceAll("_", "/")), (char) => char.charCodeAt(0));
// 기기 요청 하나. Worker가 거절하면 이유를 `said`에 담은 오류를 낸다.
export const deviceAsk = async (body) => {
  const response = await fetch(URL_DEVICE, { method: "POST", cache: "no-store", body: JSON.stringify(body) });
  const answer = await response.json().catch(() => null);
  if (!response.ok || !answer) throw Object.assign(new Error(response.status), { said: answer?.error || "" });
  return answer;
};
// 확인 값(challenge)은 한 번만 쓸 수 있고 5분이 지나면 버린다. 아이폰은 단추를 누른 직후에만 Face ID를 띄우므로, 로그인 상자를 그릴 때 미리 받아 둔다.
let ticket = null;
export const prepare = () => {
  if (ticket && Date.now() - ticket.at < 240e3) return ticket.asked;
  const mine = (ticket = { at: Date.now(), asked: deviceAsk({ do: "challenge" }).then(({ challenge }) => decode64(challenge)) });
  mine.asked.catch(() => { if (ticket === mine) ticket = null; });
  return mine.asked;
};
const spend = async () => {
  const challenge = await prepare();
  ticket = null;
  return challenge;
};
const signIn = async (body) => {
  const { initData } = await deviceAsk(body);
  localStorage.setItem(PASS, initData);
  localStorage.setItem(JOINED, "1");
  ["asset-denied", "home-denied"].forEach((mark) => sessionStorage.removeItem(mark));
};
// 등록 코드로 이 앱을 등록하고 로그인한다. passkey는 하나만 두므로 `user.id`는 늘 같은 값이고, 카드 열쇠(`cardKey`)를 낼 수 있게 만든다.
export async function join(code) {
  const { rawId, response } = await navigator.credentials.create({ publicKey: {
    challenge: await spend(), rp: { id: location.hostname, name: "북극성" }, user: { id: new TextEncoder().encode("owner"), name: "본인", displayName: "본인" },
    pubKeyCredParams: [{ type: "public-key", alg: -7 }], authenticatorSelection: { residentKey: "required", requireResidentKey: true, userVerification: "required" }, extensions: { prf: {} } } });
  return signIn({ do: "join", code, id: encode64(rawId), key: encode64(response.getPublicKey()), client: encode64(response.clientDataJSON), data: encode64(response.getAuthenticatorData()) });
}
// 등록한 passkey로 로그인한다.
export async function enter() {
  const { rawId, response } = await navigator.credentials.get({ publicKey: { challenge: await spend(), rpId: location.hostname, userVerification: "required" } });
  return signIn({ do: "enter", id: encode64(rawId), client: encode64(response.clientDataJSON), data: encode64(response.authenticatorData), sign: encode64(response.signature) });
}
// 등록한 passkey가 Face ID를 마칠 때마다 내는 카드 열쇠(PRF, 32바이트). 이 기기 안에서만 쓰고 보내거나 남기지 않는다. 열쇠를 내지 못하는 기기에서는 `null`이다.
export async function cardKey() {
  const first = new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode("polaris card 1")));
  const found = await navigator.credentials.get({ publicKey: { challenge: crypto.getRandomValues(new Uint8Array(32)), rpId: location.hostname, userVerification: "required", extensions: { prf: { eval: { first } } } } });
  const key = found.getClientExtensionResults().prf?.results?.first;
  return key ? new Uint8Array(key) : null;
}
// 하루 넘게 열어 둔 홈 화면 앱으로 돌아오면 문서를 다시 열어 로그인 상자를 띄운다.
export function initDevice() {
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible" && locked() && !document.querySelector(".door")) location.reload();
  });
}

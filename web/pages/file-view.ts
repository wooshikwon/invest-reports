// @ts-nocheck
import "./doc-view.css";
import "./file-view.css";
import { assetText } from "./asset-view";
import { homeAsk } from "../shared/account";
import { toast } from "../shared/motion";
import { feelPress } from "../shared/telegram";
import { viewer } from "../shared/viewer";
// 파일 조각. claude-svr의 home-agent(`files.py`)가 만든 쪽 그림을 위에서부터 잇는다. 앱 안 화면은 PDF를 직접 그리지 못하는 곳이 있어 그림으로 보이고, 원본은 공유 단추로 건넨다.
// 내용은 본인 확인을 거친 요청으로만 받고 기기에 적지 않는다. 그림의 주소(`blob:`)와 원본은 화면을 떠나면 버린다.
const SHARE = '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V4m0 0L8 8m4-4 4 4M6 12H5v8h14v-8h-1"/></svg>';
const bytes = (data) => Uint8Array.from(atob(data), (char) => char.charCodeAt(0));
const ENDS = { "application/pdf": "pdf", "image/jpeg": "jpg", "image/png": "png", "image/webp": "webp" };
export function filePage(page, feed, id, signal) {
  const bar = document.getElementById("issue-bar"), ask = (what, n) => homeAsk("/act", { action: "file", do: what, id, n }), urls = [];
  // `name`은 이 파일을 붙인 줄의 이름, `whole`은 받고 있는 원본이다.
  let name = "파일", whole = null, sharing = false;
  page.innerHTML = '<div class="file-pages"></div><button type="button" class="file-share" hidden>' + SHARE + "원본 보내기</button>";
  const list = page.querySelector(".file-pages"), share = page.querySelector(".file-share");
  const put = (box, n) => ask("page", n).then((found) => {
    if (signal.aborted || !found) return null;
    const url = URL.createObjectURL(new Blob([bytes(found.data)], { type: "image/webp" })), img = Object.assign(new Image(), { src: url, alt: `${n}쪽` });
    urls.push(url);
    return img.decode().then(() => { if (!signal.aborted) { box.className = "sheet"; box.replaceChildren(img); } return found; });
  }).catch((error) => {
    if (signal.aborted) return null;
    box.className = "sheet lost";
    box.innerHTML = `<p>${error.message === "404" ? "서버에 없는 파일이에요." : `${n}쪽을 불러오지 못했어요.`}</p>${error.message === "404" ? "" : `<button type="button" data-again="${n}">다시 시도</button>`}`;
    return null;
  });
  const sheet = () => list.appendChild(Object.assign(document.createElement("div"), { className: "sheet wait" }));
  // 첫 쪽을 먼저 보이고 나머지는 차례로 받는다.
  const load = async (box) => {
    box.innerHTML = "<p>파일을 불러오고 있어요.</p>";
    const first = await put(box, 1);
    if (!first) return;
    share.hidden = false;
    const rest = Array.from({ length: first.pages - 1 }, sheet);
    for (const [n, one] of rest.entries()) { if (signal.aborted) return; await put(one, n + 2); }
    original().catch(() => {});
  };
  // 아이폰은 단추를 누른 직후에만 공유 창을 띄우므로, 쪽을 모두 받은 뒤 원본을 미리 받아 둔다.
  const original = () => (whole ||= (async () => {
    const first = await ask("original", 1), parts = [first];
    for (let n = 2; n <= first.parts; n++) parts.push(await ask("original", n));
    return new File(parts.map(({ data }) => bytes(data)), `${name}.${ENDS[first.type]}`, { type: first.type });
  })().catch((error) => { whole = null; throw error; }));
  const give = async () => {
    const file = await original();
    if (signal.aborted) return;
    if (navigator.canShare?.({ files: [file] })) return navigator.share({ files: [file] });
    const url = URL.createObjectURL(file), link = Object.assign(document.createElement("a"), { href: url, download: file.name });
    urls.push(url);
    link.click();
  };
  page.addEventListener("click", ({ target }) => {
    const again = target.closest("[data-again]"), img = target.closest(".sheet img");
    if (img) return viewer(img);
    if (again) {
      feelPress();
      const n = +again.dataset.again, box = again.closest(".sheet");
      box.className = "sheet wait";
      return n === 1 ? load(box) : put(box, n);
    }
    if (!target.closest(".file-share") || sharing) return;
    feelPress();
    sharing = share.disabled = true;
    give().catch((error) => { if (error.name !== "AbortError" && !signal.aborted) toast(error.name === "NotAllowedError" ? "준비했어요. 한 번 더 눌러 주세요" : "원본을 보내지 못했어요"); }).finally(() => { sharing = share.disabled = false; });
  });
  signal.addEventListener("abort", () => { urls.forEach((url) => URL.revokeObjectURL(url)); whole = null; }, { once: true });
  load(sheet());
  return ({ data }) => {
    const row = data.goals?.flatMap(({ pages = [] }) => pages).flatMap(({ parts }) => parts).flatMap(({ kind, title, items }) => (kind === "rows" ? items.map((one) => ({ ...one, title })) : [])).find(({ file }) => file === id);
    if (!row) return;
    name = [row.title, row.name].filter(Boolean).join(" ");
    bar.innerHTML = assetText(name);
    document.title = name;
  };
}

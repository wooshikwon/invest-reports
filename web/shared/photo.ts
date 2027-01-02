// @ts-nocheck
import { homeAsk } from "./account";
// 서버에서 받은 사진의 번호와 data 주소. 사진을 보던 화면을 떠나면 비운다.
const held = new Map();
const photo = (id) => {
  if (!held.has(id)) held.set(id, homeAsk("/act", { action: "note", do: "photo", photo: id }).then(({ data }) => `data:image/jpeg;base64,${data}`).catch((error) => { held.delete(id); throw error; }));
  return held.get(id);
};
// 기기에서 보낸 사진은 다시 받지 않는다.
export const hold = (id, src) => { held.set(id, Promise.resolve(src)); };
export const forget = () => held.clear();
// 사진 칸(`data-photo`가 있는 요소)에 사진을 받아 넣는다. 받지 못한 칸(`lost`)은 누르면 다시 받는다.
export const develop = (box) => photo(box.dataset.photo).then((src) => { box.classList.remove("lost"); box.querySelector("img").src = src; }, () => box.classList.add("lost"));
// 기기에서 고른 사진(`file`)을 긴 변 `SIDE`px 이하의 JPEG로 다시 그려 data 주소로 돌려준다. 화소만 옮기므로 촬영한 곳과 시각은 빠진다.
// 세로로 찍은 사진의 방향과 HEIC는 브라우저가 풀고, 브라우저가 열지 못하는 파일이면 오류를 던진다.
const SIDE = 1600, QUALITY = .85;
export const shrink = async (file) => {
  const image = new Image();
  image.src = URL.createObjectURL(file);
  try {
    await image.decode();
    const { naturalWidth, naturalHeight } = image, share = Math.min(1, SIDE / Math.max(naturalWidth, naturalHeight));
    const canvas = Object.assign(document.createElement("canvas"), { width: Math.round(naturalWidth * share) || 1, height: Math.round(naturalHeight * share) || 1 }), paper = canvas.getContext("2d");
    // JPEG에는 투명한 곳이 없으므로 흰 바탕 위에 그린다.
    paper.fillStyle = "#fff";
    paper.fillRect(0, 0, canvas.width, canvas.height);
    paper.imageSmoothingQuality = "high";
    paper.drawImage(image, 0, 0, canvas.width, canvas.height);
    return canvas.toDataURL("image/jpeg", QUALITY);
  } finally {
    URL.revokeObjectURL(image.src);
  }
};

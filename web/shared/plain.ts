// @ts-nocheck
// 글을 적는 칸에 붙이는 속성. iOS는 이 속성이 있는 칸의 자판 위에 단어 추천 줄을 두지 않고, 적은 글을 고치지 않는다.
// HTML로 쓰는 칸에는 `PLAIN`을 넣고, 마디로 만드는 칸은 `plain(마디)`로 감싼다. 숫자 자판을 쓰는 칸에는 추천 줄이 없어 붙이지 않는다.
const TRAITS = { autocomplete: "off", autocorrect: "off", autocapitalize: "off", spellcheck: "false" };
export const PLAIN = Object.entries(TRAITS).map(([name, value]) => `${name}="${value}"`).join(" ");
export const plain = (node) => {
  Object.entries(TRAITS).forEach(([name, value]) => node.setAttribute(name, value));
  return node;
};

// @ts-nocheck
import { motion } from "../shared/motion";
// 음성 모드의 원. `--index`와 `--index-to`의 그라데이션으로 칠한 원 하나를 두고, 상태마다 다른 것을 덧그린다(`chat-view.css`).
// 마이크가 켜진 동안(`mic`)에는 밝은 원에 마이크를 그리고, 둘레의 띠 두 개가 말소리의 크기만큼 넓어진다. 글로 옮기는 동안(`hear`)에는 띠와 마이크 없이 원만 둔다. 작업하는 동안(`think`)에는 원이 작아지고 둘레를 선이 돈다. 말하는 동안(`speak`)에는 원 안의 막대 다섯 개가 소리에 맞춰 오르내린다. 쉬는 동안(`rest`)에는 어두운 원에 마이크를 그리고, 준비하는 동안(`open`)에는 어두운 원만 둔다.
const BARS = [.5, .8, 1, .72, .44];
const DRAW = `<svg viewBox="-100 -100 200 200" aria-hidden="true">
<defs><linearGradient id="orb-fill" x1="0" y1="0" x2="1" y2="1"><stop offset=".08" stop-color="var(--index)"/><stop offset=".92" stop-color="var(--index-to)"/></linearGradient></defs>
<circle class="band far" r="78"/><circle class="band" r="78"/>
<circle class="turn" r="82" pathLength="100"/>
<circle class="core" r="78"/>
<g class="bars">${BARS.map((_, i) => `<path d="M${i * 17 - 34} -4v8"/>`).join("")}</g>
<path class="mic" d="M-10 -20a10 10 0 0 1 20 0v14a10 10 0 0 1-20 0zM-20 -8v2a20 20 0 0 0 40 0v-2M0 14v12"/>
</svg>`;

// `loud`는 지금 소리의 크기(0에서 1)를 준다. `play`는 소리를 따라 그리기 시작하고 `rest`는 멈춘다. 움직임을 줄인 기기에서는 소리를 따라 움직이지 않는다.
export function orb(loud) {
  const node = Object.assign(document.createElement("button"), { type: "button", className: "chat-orb", innerHTML: DRAW }), bars = [...node.querySelectorAll(".bars path")];
  let frame = 0, last = 0, level = 0;
  const step = (at) => {
    const span = Math.min(.05, (at - last) / 1000), heard = loud(), { phase, mic } = node.dataset;
    last = at;
    level += (heard - level) * (1 - Math.exp(-span * (heard > level ? 18 : 6)));
    if (mic) node.style.setProperty("--loud", (.14 + Math.sin(at / 520) * .05 + level * .86).toFixed(3));
    if (phase === "speak") bars.forEach((bar, i) => {
      const half = 4 + level * BARS[i] * (20 + 12 * Math.sin(at / 95 + i * 1.9));
      bar.setAttribute("d", `M${i * 17 - 34} ${-half.toFixed(1)}V${half.toFixed(1)}`);
    });
    frame = requestAnimationFrame(step);
  };
  return {
    node,
    play: () => {
      if (frame || motion.matches) return;
      last = performance.now();
      frame = requestAnimationFrame(step);
    },
    rest: () => { cancelAnimationFrame(frame); frame = 0; },
    set: (phase, mic) => Object.assign(node.dataset, { phase, mic }),
  };
}

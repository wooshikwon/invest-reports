// @ts-nocheck
import { motion } from "../shared/motion";
// 음성 모드의 빛 덩어리. 단추 안의 캔버스에 `--index`와 `--index-to`의 그라데이션이 흐르는 원을 WebGL로 그린다. WebGL을 쓸 수 없으면 CSS의 그라데이션 원(`.plain`)을 둔다.
// 상태마다 흐르는 빠르기(`speed`), 가운데가 휘도는 정도(`twist`), 크기(`size`), 밝기(`light`), 소리에 따라 움직이는 폭(`sway`)이 다르고, 상태가 바뀌면 값을 천천히 옮긴다.
const PHASES = {
  rest: { speed: .22, twist: .3, size: .56, light: .5, sway: 0 },
  hear: { speed: .5, twist: .5, size: .6, light: .92, sway: 1 },
  think: { speed: 1.15, twist: 2.6, size: .5, light: .85, sway: 0 },
  speak: { speed: .75, twist: .8, size: .62, light: 1, sway: 1 },
};
// 캔버스의 화소 수. 큰 원과 아래 줄의 작은 원(`SMALL`)에 하나씩 쓴다.
const BIG = 480, SMALL = 168;
const PLACE = "attribute vec2 at; varying vec2 p; void main() { p = at; gl_Position = vec4(at, 0., 1.); }";
const PAINT = `precision highp float;
varying vec2 p;
uniform vec3 one, two;
uniform float time, twist, size, light, level;
void main() {
  float r = length(p), at = atan(p.y, p.x);
  float wave = sin(at * 2. + time * 1.7) * .5 + sin(at * 3. - time * 2.3) * .32 + sin(at * 5. + time * 3.1) * .18;
  float edge = size + level * .08 + wave * (.012 + level * .07);
  float turn = twist * (1. - r) + time * .4;
  vec2 q = mat2(cos(turn), sin(turn), -sin(turn), cos(turn)) * p / edge * 1.25;
  for (float i = 1.; i < 4.; i++) {
    q.x += .52 / i * sin(i * 1.5 * q.y + time * 1.1 + i * 1.7);
    q.y += .52 / i * cos(i * 1.4 * q.x - time * .9 + i * 2.3);
  }
  float flow = .5 + .5 * sin(q.x * 1.6 + time * .5), warp = .5 + .5 * sin(q.y * 1.5 - time * .4 + 1.), vein = .5 + .5 * sin((q.x + q.y) * 1.3 + 2.4);
  vec3 deep = one * two * vec3(.72, .78, 1.02);
  vec3 ink = mix(deep, one, smoothstep(.05, .8, flow));
  ink = mix(ink, two, smoothstep(.15, 1., warp) * .8);
  ink = mix(ink, vec3(1.), smoothstep(.45, 1., vein) * (.68 + level * .24));
  float inside = clamp(r / edge, 0., 1.);
  ink = mix(ink, mix(one, two, .5 + .5 * p.x / max(r, .001)), pow(inside, 4.) * .5);
  float body = 1. - smoothstep(edge - .1, edge + .03, r);
  float halo = exp(-max(r - edge + .06, 0.) * 6.) * (.32 + level * .4) * (1. - smoothstep(.7, 1., r));
  float cover = body + (1. - body) * halo;
  vec3 color = (ink * body + mix(one, two, .5 + .5 * p.y) * (1. - body) * halo) * light;
  float grain = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - .5;
  gl_FragColor = vec4(min(color, 1.) + grain / 255., cover * light);
}`;

const rgb = (color) => {
  const pen = Object.assign(document.createElement("canvas"), { width: 1, height: 1 }).getContext("2d");
  pen.fillStyle = color;
  pen.fillRect(0, 0, 1, 1);
  return [...pen.getImageData(0, 0, 1, 1).data].slice(0, 3).map((v) => v / 255);
};
const painter = (canvas) => {
  const gl = canvas.getContext("webgl", { premultipliedAlpha: true, antialias: false, depth: false, powerPreference: "low-power" });
  if (!gl) return null;
  const program = gl.createProgram(), seat = {};
  [[gl.VERTEX_SHADER, PLACE], [gl.FRAGMENT_SHADER, PAINT]].forEach(([kind, code]) => {
    const shader = gl.createShader(kind);
    gl.shaderSource(shader, code);
    gl.compileShader(shader);
    gl.attachShader(program, shader);
  });
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return null;
  gl.useProgram(program);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);
  gl.vertexAttribPointer(gl.getAttribLocation(program, "at"), 2, gl.FLOAT, false, 0, 0);
  ["one", "two", "time", "twist", "size", "light", "level"].forEach((name) => (seat[name] = gl.getUniformLocation(program, name)));
  const style = getComputedStyle(canvas);
  gl.uniform3fv(seat.one, rgb(style.getPropertyValue("--index")));
  gl.uniform3fv(seat.two, rgb(style.getPropertyValue("--index-to")));
  return (values) => {
    gl.viewport(0, 0, canvas.width, canvas.height);
    Object.entries(values).forEach(([name, value]) => gl.uniform1f(seat[name], value));
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  };
};

// `loud`는 지금 소리의 크기(0에서 1)를 준다. `play`는 움직이기 시작하고 `rest`는 멈춘다. `free`는 화면을 떠날 때 그림 메모리를 돌려준다. 움직임을 줄인 기기에서는 상태마다 멈춘 그림 하나를 그린다.
export function orb(loud) {
  const node = Object.assign(document.createElement("button"), { type: "button", className: "chat-orb" }), canvas = node.appendChild(document.createElement("canvas"));
  const now = { ...PHASES.rest };
  let paint = null, frame = 0, last = 0, time = 4, level = 0;
  const show = () => {
    const wide = canvas.clientWidth > 160 ? BIG : SMALL;
    if (canvas.width !== wide) canvas.width = canvas.height = wide;
    paint?.({ time, twist: now.twist, size: now.size, light: now.light, level: level * now.sway });
  };
  const step = (at) => {
    const span = Math.min(.05, (at - last) / 1000), want = PHASES[node.dataset.phase], heard = loud();
    last = at;
    Object.keys(now).forEach((name) => (now[name] += (want[name] - now[name]) * (1 - Math.exp(-span * 5))));
    level += (heard - level) * (1 - Math.exp(-span * (heard > level ? 18 : 6)));
    time += span * now.speed;
    show();
    frame = requestAnimationFrame(step);
  };
  const ready = () => { paint = painter(canvas); node.classList.toggle("plain", !paint); };
  const rest = () => { cancelAnimationFrame(frame); frame = 0; };
  const play = () => {
    if (!paint) ready();
    if (!paint || frame) return;
    if (motion.matches) return void requestAnimationFrame(show);
    last = performance.now();
    frame = requestAnimationFrame(step);
  };
  // 휴대폰이 그림 메모리를 거둬 가면 돌려받을 때 다시 만든다.
  canvas.addEventListener("webglcontextlost", (event) => { event.preventDefault(); rest(); paint = null; });
  canvas.addEventListener("webglcontextrestored", play);
  return {
    node, play, rest,
    free: () => { rest(); if (paint) canvas.getContext("webgl").getExtension("WEBGL_lose_context")?.loseContext(); },
    set: (name) => {
      node.dataset.phase = name;
      if (!motion.matches) return;
      Object.assign(now, PHASES[name]);
      if (paint) show();
    },
  };
}

// @ts-nocheck
import { homeHeld } from "./homefeed";
import { kept } from "./keep";
// 대화 화면의 마이크와 소리. 녹음과 소리는 메모리에만 두고, 화면을 떠나거나 가리면 `quiet`로 둘 다 끈다.
// iOS는 사용자의 손길 안에서 켠 `AudioContext`만 소리를 내므로 하나를 만들어 계속 쓴다. 마이크를 켠 동안에는 iOS가 소리를 작게 내므로, 답을 재생하기 전에 마이크를 끄고 다시 들을 때 켠다.

// 마지막에 고른 모드(`MODE`)로 열고, 고른 적이 없거나 답하지 않은 물음이나 읽지 않은 제안이 있으면 글 모드로 연다.
export const MODE = "chat-mode";
export const chatMode = () => (kept(MODE) === "voice" && !homeHeld()?.asks ? "voice" : "text");

let context = null, stream = null, opening = null, meter = null;
// 소리의 쓰임. "playback"이면 무음 스위치를 켜 둔 iPhone에서도 소리가 난다.
const session = (type) => { if (navigator.audioSession) navigator.audioSession.type = type; };
const pause = (ms) => new Promise((done) => setTimeout(done, ms));
// 단추를 누른 손길 안에서 부른다.
export const wake = () => {
  context ||= new AudioContext();
  if (!stream) session("playback");
  context.resume().catch(() => {});
  const blank = context.createBufferSource();
  blank.buffer = context.createBuffer(1, 1, context.sampleRate);
  blank.connect(context.destination);
  blank.start();
};
// 손길 없이 연 화면에서는 켜지지 않을 수 있으므로 1초만 기다린다.
const running = async () => {
  context ||= new AudioContext();
  await Promise.race([context.resume().catch(() => {}), pause(1000)]);
  return context.state === "running";
};
// 지금 듣거나 내는 소리의 크기. 0에서 1까지다.
const wave = new Float32Array(1024);
const loudness = (node) => {
  node.getFloatTimeDomainData(wave);
  return Math.sqrt(wave.reduce((sum, v) => sum + v * v, 0) / wave.length);
};
export const level = () => (meter ? Math.min(1, loudness(meter) * 5) ** .6 : 0);
const ear = () => Object.assign(context.createAnalyser(), { fftSize: 1024 });

const silence = (found) => found.getTracks().forEach((track) => track.stop());
export const closeMic = () => {
  opening = null;
  if (stream) silence(stream);
  stream = null;
};
export const openMic = () => {
  if (stream) return Promise.resolve(stream);
  if (opening) return opening;
  if (!navigator.mediaDevices) return Promise.reject(new DOMException("", "NotSupportedError"));
  session("play-and-record");
  const asked = navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true } }).then((found) => {
    if (opening !== asked) {
      silence(found);
      throw new DOMException("", "AbortError");
    }
    opening = null;
    return (stream = found);
  }, (error) => { if (opening === asked) opening = null; throw error; });
  return (opening = asked);
};

const TYPES = ["audio/mp4", "audio/webm;codecs=opus", "audio/webm"];
// 말이 끝나고 `HUSH`만큼 조용하면 녹음을 끝낸다. `WAIT` 동안 아무 말이 없으면 녹음을 버린다. 서버는 2분까지 받는다. 단위는 밀리초다.
const HUSH = 1300, WAIT = 7000, SPOKEN = 180, LONGEST = 115000;
// 녹음을 시작한다. 말소리를 처음 알아채면 `heard`를 부른다. `ended`는 녹음(`Blob`)이나, 말이 없었거나 버렸으면(`drop`) `null`을 준다. `send`는 바로 끝내고 보낸다.
// 주위 소리의 크기(`floor`)를 따라가며 그보다 뚜렷이 큰 소리를 말로 본다.
export const listen = async (heard) => {
  const mic = await openMic();
  await running();
  if (stream !== mic) throw new DOMException("", "AbortError");
  const source = context.createMediaStreamSource(mic), node = ear(), chunks = [];
  source.connect(node);
  meter = node;
  const type = TYPES.find((one) => MediaRecorder.isTypeSupported(one)), recorder = new MediaRecorder(mic, { ...(type ? { mimeType: type } : {}), audioBitsPerSecond: 64000 });
  let keep = false, over = false, frame = 0, floor = .008, spoken = 0, last = performance.now(), begun = last, before = last;
  const end = (whole) => {
    if (over) return;
    over = true;
    keep = whole;
    if (recorder.state !== "inactive") recorder.stop();
  };
  const ended = new Promise((done) => {
    recorder.ondataavailable = ({ data }) => { if (data.size) chunks.push(data); };
    recorder.onstop = () => {
      // 전화처럼 밖에서 마이크를 가져가 멈춘 녹음은 말이 있었을 때만 보낸다.
      if (!over) [over, keep] = [true, spoken > SPOKEN];
      cancelAnimationFrame(frame);
      source.disconnect();
      if (meter === node) meter = null;
      if (stream === mic) closeMic(); else silence(mic);
      done(keep && chunks.length ? new Blob(chunks, { type: recorder.mimeType }) : null);
    };
  });
  const watch = () => {
    const now = performance.now(), size = loudness(node), loud = size > Math.max(.012, floor * 2.5), span = Math.min(100, now - before);
    before = now;
    floor += (size - floor) * Math.min(1, span * (size < floor ? .012 : loud ? .00004 : .0006));
    if (loud) {
      if (spoken < SPOKEN && spoken + span >= SPOKEN) heard();
      spoken += span;
      last = now;
    } else if (spoken < SPOKEN && now - last > 400) spoken = 0;
    if (spoken >= SPOKEN ? now - last > HUSH || now - begun > LONGEST : now - begun > WAIT) return end(spoken >= SPOKEN);
    frame = requestAnimationFrame(watch);
  };
  recorder.start();
  frame = requestAnimationFrame(watch);
  return { ended, send: () => end(true), drop: () => end(false) };
};

// 문장마다 온 소리를 받은 순서대로 이어 재생한다. 첫 소리가 나기 시작하면 `begun`을 부른다. `finish`를 부른 뒤 모두 재생하면 `ended`가 끝난다.
// 소리를 켤 수 없거나 읽을 수 없는 소리는 건너뛴다.
export const speak = (begun) => {
  closeMic();
  session("playback");
  let at = 0, stopped = false, over, node = null;
  const nodes = new Set(), ended = new Promise((done) => (over = done));
  let queue = running().then((on) => {
    if (!on || stopped) return;
    node = ear();
    node.connect(context.destination);
    meter = node;
  });
  const wait = () => {
    if (stopped) return;
    const left = (at - context.currentTime) * 1000;
    if (node && left > 0 && context.state === "running") return setTimeout(wait, left + 20);
    if (meter === node) meter = null;
    over();
  };
  return {
    ended,
    add: ({ data }) => {
      queue = queue.then(async () => {
        if (!node || stopped) return;
        const buffer = await context.decodeAudioData(Uint8Array.from(atob(data), (c) => c.charCodeAt(0)).buffer).catch(() => null);
        if (!buffer || stopped) return;
        const source = context.createBufferSource();
        source.buffer = buffer;
        source.connect(node);
        at = Math.max(at, context.currentTime + .03);
        source.start(at);
        if (!nodes.size) begun();
        nodes.add(source);
        at += buffer.duration;
      });
    },
    finish: () => { queue = queue.then(wait); },
    stop: () => {
      stopped = true;
      nodes.forEach((source) => source.stop());
      if (meter === node) meter = null;
    },
  };
};

export const quiet = () => {
  closeMic();
  meter = null;
  context?.suspend().catch(() => {});
  session("auto");
};

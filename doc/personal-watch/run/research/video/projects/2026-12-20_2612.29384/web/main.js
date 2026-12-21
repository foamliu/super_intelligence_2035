'use strict';
/* 主入口：setTime(t) 纯函数式渲染（逐帧录制用） */

const SCENE_IDS = ['s1', 's2', 's3', 's4', 's5'];

/* 场景切换边界：相邻两场景的中间点；首尾各是 0 与总时长 */
const BOUND = (() => {
  const ids = SCENE_IDS;
  const b = [0];
  for (let i = 1; i < ids.length; i++) {
    b.push((SC[ids[i - 1]].end + SC[ids[i]].start) / 2);
  }
  b.push(T.total);
  return b;
})();

function currentScene(t) {
  let k = 0;
  for (let i = 0; i < SCENE_IDS.length; i++) if (t >= BOUND[i]) k = i;
  return k;
}

function drawScene(t) {
  const k = currentScene(t);
  const id = SCENE_IDS[k];
  const fn = window['scene_' + id];
  if (fn) {
    ctx.save();
    fn(t);
    ctx.restore();
  }
  // 场景边缘：淡入 / 淡出（用背景色盖一层）
  const bIn = BOUND[k], bOut = BOUND[k + 1];
  const fi = k === 0 ? 1 : ease(prog(t, bIn, bIn + 0.26));
  const fo = 1 - ease(prog(t, bOut - 0.26, bOut));
  const a = clamp(Math.min(fi, fo));
  if (a < 0.999) {
    ctx.save();
    ctx.globalAlpha = 1 - a;
    ctx.fillStyle = C.bg;
    ctx.fillRect(0, 0, W, H);
    ctx.restore();
  }
}

window.totalSeconds = T.total;
window.setTime = (t) => {
  ctx.clearRect(0, 0, W, H);
  drawBackground();
  drawScene(t);
  drawHeader(t);
};
window.ready = true;
window.setTime(0);

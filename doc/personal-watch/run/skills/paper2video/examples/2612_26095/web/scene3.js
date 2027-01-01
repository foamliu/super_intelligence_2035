'use strict';
/* 场景 3 · 模型翻车了：把屏幕时间当世界时间 + TwoclockBench + 9 模型 + 同步对照（36.79 → 68.86） */

function scene_s3(t) {
  const s = SC.s3;
  const l1 = L('l3_1');   // 37.24–45.28
  const l2 = L('l3_2');   // 45.66–51.23
  const l3 = L('l3_3');   // 51.61–59.63
  const l4 = L('l3_4');   // 60.01–68.31

  const aA = win(t, s.start + 0.05, s.start + 0.55, l2.start - 0.3, l2.start + 0.2);
  if (aA > 0.001) drawModelMistake(t, aA, l1);

  const aB = win(t, l2.start - 0.2, l2.start + 0.35, l3.start - 0.3, l3.start + 0.15);
  if (aB > 0.001) drawBenchStats(t, aB, l2);

  const aC = win(t, l3.start - 0.2, l3.start + 0.3, l4.start - 0.35, l4.start + 0.1);
  if (aC > 0.001) drawNineModels(t, aC, l3);

  const aD = ease(prog(t, l4.start - 0.2, l4.start + 0.4));
  if (aD > 0.001) drawSyncCompare(t, aD, l4);
}

/* ---------- Phase A：模型把屏幕时间当成世界时间 ---------- */
function drawModelMistake(t, a, l1) {
  // 左卡：被重播的视频片段
  panel(140, 240, 620, 420, { r: 22, alpha: a, fill: '#0f141f' });
  text('被重播的视频片段', 172, 284, { size: 24, color: C.muted, alpha: a });
  miniClockMap(180, 720, 372, 514, [
    { t0: 0.06, t1: 0.42, w0: 0.18, w1: 0.62, color: C.blue },
    { t0: 0.56, t1: 0.92, w0: 0.18, w1: 0.62, color: C.orange },
  ], { alpha: a });
  text('屏幕时间：2 次', 200, 594, { size: 26, color: C.blue, alpha: a, weight: 600 });
  text('世界时间：1 次', 200, 634, { size: 26, color: C.green, alpha: a, weight: 600 });

  // 中间：模型
  panel(830, 350, 250, 200, { r: 20, alpha: a, fill: '#141c2c', stroke: hexA(C.blue, 0.45) });
  ctx.save();
  ctx.globalAlpha = a;
  rr(880, 372, 150, 86, 22);
  ctx.fillStyle = '#1c2940'; ctx.fill();
  ctx.strokeStyle = hexA(C.blue, 0.7); ctx.lineWidth = 3; ctx.stroke();
  ctx.fillStyle = C.blue;
  ctx.beginPath(); ctx.arc(925, 412, 10, 0, 6.283); ctx.fill();
  ctx.beginPath(); ctx.arc(985, 412, 10, 0, 6.283); ctx.fill();
  ctx.beginPath(); ctx.moveTo(955, 372); ctx.lineTo(955, 352);
  ctx.strokeStyle = hexA(C.blue, 0.7); ctx.lineWidth = 3; ctx.stroke();
  ctx.restore();
  dot(955, 348, 6, C.blue, { alpha: a, glow: 14 });
  text('视频模型', 955, 500, { size: 26, color: C.ink, align: 'center', alpha: a, weight: 600 });

  // 箭头
  arrow(762, 460, 830, 460, { color: C.muted, lw: 3, head: 14, alpha: a });
  arrow(1082, 460, 1150, 460, { color: C.muted, lw: 3, head: 14, alpha: a });

  // 右卡：模型的回答
  panel(1150, 240, 630, 420, { r: 22, alpha: a, fill: '#0f141f' });
  text('问：选手冲线了几次？', 1182, 290, { size: 28, color: C.ink, alpha: a });

  const aAns = ease(prog(t, l1.start + 4.7, l1.start + 5.3));
  text('答：', 1182, 392, { size: 30, color: C.muted, alpha: a * aAns });
  text('2 次', 1252, 388, { size: 70, color: C.blue, weight: 800, alpha: a * aAns });
  chip('屏幕时间那一版', 1396, 362, C.blue, { size: 24, alpha: a * aAns });

  const aCap = ease(prog(t, l1.start + 5.6, l1.start + 6.3));
  mathLine([
    { s: '模型把 ', color: C.ink },
    { s: 't', math: true, color: C.blue, size: 34 },
    { s: 'screen', math: true, color: C.blue, size: 21, dy: 10 },
    { s: ' 当成了 ', color: C.ink },
    { s: 't', math: true, color: C.green, size: 34 },
    { s: 'world', math: true, color: C.green, size: 21, dy: 10 },
  ], 1465, 588, { size: 28, alpha: a * aCap });

  const aCor = ease(prog(t, l1.start + 6.4, l1.start + 7.0));
  check(1208, 500, 30, C.green, { alpha: a * aCor, lw: 5 });
  text('世界时间：只冲线 1 次', 1238, 500, { size: 30, color: C.green, weight: 600, alpha: a * aCor });
}

/* ---------- Phase B：TwoclockBench 三个数字 ---------- */
function drawBenchStats(t, a, l2) {
  text('TwoclockBench', 960, 208, { size: 66, weight: 700, align: 'center', alpha: a });
  text('时间失同步的视频理解基准', 960, 276, { size: 28, color: C.muted, align: 'center', alpha: a });

  const tiles = [
    { x: 250, num: 2867, label: '段视频', sub: 'videos', ts: l2.start + 1.35, color: C.blue },
    { x: 740, num: 17724, label: '道题', sub: 'clock-sensitive questions', ts: l2.start + 2.9, color: C.yellow },
    { x: 1230, num: 5, label: '个领域', sub: 'domains', ts: l2.start + 4.3, color: C.green },
  ];
  tiles.forEach((tl) => {
    const ta = ease(prog(t, tl.ts, tl.ts + 0.5));
    panel(tl.x, 350, 440, 270, { r: 24, alpha: a * ta, fill: '#101724', stroke: hexA(tl.color, 0.35) });
    const k = easeOut(prog(t, tl.ts + 0.05, tl.ts + 1.05));
    const val = Math.round(tl.num * k);
    text(val.toLocaleString('en-US'), tl.x + 220, 452, { size: 88, color: tl.color, weight: 800, align: 'center', alpha: a * ta });
    text(tl.label, tl.x + 220, 544, { size: 34, color: C.ink, align: 'center', alpha: a * ta, weight: 600 });
    text(tl.sub, tl.x + 220, 590, { size: 20, color: C.dim, align: 'center', alpha: a * ta });
  });
}

/* ---------- Phase C：9 个开源模型 ≤ 57.9% ---------- */
function drawNineModels(t, a, l3) {
  text('9 个近期开源模型 · clock-sensitive 题', 960, 178, { size: 36, weight: 600, align: 'center', alpha: a });

  const x0 = 300, x1 = 1620, ay = 560;
  const X = (p) => lerp(x0, x1, p);
  axis(x0, x1, ay, 'rgba(255,255,255,0.75)', { alpha: a, lw: 3, ticks: 0 });
  for (let p = 0; p <= 100; p += 25) {
    const xx = X(p / 100);
    seg(xx, ay - 20, xx, ay + 12, { color: 'rgba(255,255,255,0.4)', lw: 2, alpha: a });
    text(p + '%', xx, ay + 46, { size: 24, color: C.muted, align: 'center', alpha: a });
  }

  const xMax = X(0.579);
  const aBand = ease(prog(t, l3.start + 0.35, l3.start + 0.95));
  ctx.save();
  ctx.globalAlpha = a * aBand;
  rr(x0, ay - 70, xMax - x0, 108, 14);
  ctx.fillStyle = hexA(C.blue, 0.08); ctx.fill();
  ctx.strokeStyle = hexA(C.blue, 0.3); ctx.lineWidth = 2; ctx.setLineDash([8, 8]); ctx.stroke();
  ctx.restore();
  text('全部 ≤ 57.9%', x0 + 4, ay - 96, { size: 26, color: C.blue, alpha: a * aBand, weight: 600 });

  for (let i = 0; i < 9; i++) {
    const q = 0.28 + (0.579 - 0.28) * (i / 8);
    const td = l3.start + 0.6 + i * 0.32;
    const da = ease(prog(t, td, td + 0.35));
    const isMax = (i === 8);
    dot(X(q), ay - 16, isMax ? 15 : 10, isMax ? C.yellow : hexA(C.blue, 0.9),
        { alpha: a * da, glow: isMax ? 26 : 12 });
  }

  const aMx = ease(prog(t, l3.start + 3.6, l3.start + 4.2));
  seg(xMax, ay - 38, xMax, ay - 126, { color: C.yellow, lw: 2.5, alpha: a * aMx, dash: [6, 6] });
  text('最高 57.9%', xMax, ay - 152, { size: 38, color: C.yellow, align: 'center', weight: 700, alpha: a * aMx });

  const aCh = ease(prog(t, l3.start + 5.7, l3.start + 6.3));
  chip('多数回答 → 屏幕时间那一版', 610, 690, C.blue, { size: 28, alpha: a * aCh });
  chip('少数 → 世界时间', 1050, 690, C.green, { size: 28, alpha: a * aCh * 0.9 });
}

/* ---------- Phase D：同步片段对照 ---------- */
function drawSyncCompare(t, aD, l4) {
  const leftA = ease(prog(t, l4.start + 0.2, l4.start + 0.8));
  const rightA = ease(prog(t, l4.start + 2.9, l4.start + 3.5));
  const conclA = ease(prog(t, l4.start + 5.4, l4.start + 6.0));

  text('同一批题 · 两种片段', 960, 148, { size: 32, color: C.muted, align: 'center', alpha: aD * leftA, weight: 600 });

  // 左：失同步
  panel(170, 210, 760, 440, { r: 24, alpha: aD * leftA, fill: '#101724' });
  text('失同步片段（有重播）', 202, 258, { size: 30, color: C.ink, weight: 600, alpha: aD * leftA });
  miniClockMap(230, 880, 360, 480, [
    { t0: 0.06, t1: 0.42, w0: 0.18, w1: 0.62, color: C.blue },
    { t0: 0.56, t1: 0.92, w0: 0.18, w1: 0.62, color: C.orange },
  ], { alpha: aD * leftA });

  for (let i = 0; i < 5; i++) {
    const tx = 389 + i * 68;
    const ma = ease(prog(t, l4.start + 1.1 + i * 0.18, l4.start + 1.4 + i * 0.18));
    const aa = aD * leftA * ma;
    ctx.save();
    ctx.globalAlpha = aa;
    rr(tx, 540, 50, 50, 12);
    ctx.fillStyle = 'rgba(255,255,255,0.05)'; ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,0.16)'; ctx.lineWidth = 2; ctx.stroke();
    ctx.restore();
    if (i < 4) cross(tx + 25, 565, 26, C.red, { alpha: aa, lw: 5 });
    else check(tx + 25, 565, 26, C.green, { alpha: aa, lw: 5 });
  }
  const aL = ease(prog(t, l4.start + 2.0, l4.start + 2.5));
  text('多数答错', 550, 622, { size: 26, color: C.red, align: 'center', alpha: aD * leftA * aL, weight: 600 });

  // 右：同步
  panel(990, 210, 760, 440, { r: 24, alpha: aD * rightA, fill: '#101724' });
  text('同步片段（正常播放）', 1022, 258, { size: 30, color: C.ink, weight: 600, alpha: aD * rightA });
  miniClockMap(1050, 1700, 360, 480, [
    { t0: 0.06, t1: 0.34, w0: 0.06, w1: 0.34, color: C.green },
    { t0: 0.40, t1: 0.66, w0: 0.40, w1: 0.66, color: C.green },
    { t0: 0.72, t1: 0.94, w0: 0.72, w1: 0.94, color: C.green },
  ], { alpha: aD * rightA });

  for (let i = 0; i < 5; i++) {
    const tx = 1209 + i * 68;
    const ma = ease(prog(t, l4.start + 3.4 + i * 0.16, l4.start + 3.7 + i * 0.16));
    const aa = aD * rightA * ma;
    ctx.save();
    ctx.globalAlpha = aa;
    rr(tx, 540, 50, 50, 12);
    ctx.fillStyle = 'rgba(255,255,255,0.05)'; ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,0.16)'; ctx.lineWidth = 2; ctx.stroke();
    ctx.restore();
    check(tx + 25, 565, 26, C.green, { alpha: aa, lw: 5 });
  }
  const aR = ease(prog(t, l4.start + 4.4, l4.start + 4.9));
  text('错误消失', 1370, 622, { size: 26, color: C.green, align: 'center', alpha: aD * rightA * aR, weight: 600 });

  // 结论
  text('问题 = 时钟错位本身', 960, 744, { size: 52, color: C.yellow, weight: 700, align: 'center', alpha: aD * conclA });
}

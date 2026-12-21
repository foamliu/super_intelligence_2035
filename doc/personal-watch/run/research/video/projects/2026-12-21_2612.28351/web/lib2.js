'use strict';
/* 背景 / 页眉 / 可复用小部件 */

function drawBackground() {
  ctx.fillStyle = C.bg;
  ctx.fillRect(0, 0, W, H);
  const g = ctx.createRadialGradient(W / 2, H * 0.42, 60, W / 2, H * 0.42, 1150);
  g.addColorStop(0, 'rgba(40,58,92,0.36)');
  g.addColorStop(0.55, 'rgba(22,32,52,0.14)');
  g.addColorStop(1, 'rgba(11,14,20,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);
  ctx.save();
  ctx.fillStyle = 'rgba(255,255,255,0.055)';
  for (let y = 60; y < H; y += 60) {
    for (let x = 60; x < W; x += 60) {
      ctx.beginPath(); ctx.arc(x, y, 1.3, 0, 6.2832); ctx.fill();
    }
  }
  ctx.restore();
  const v = ctx.createRadialGradient(W / 2, H / 2, H * 0.42, W / 2, H / 2, H * 1.05);
  v.addColorStop(0, 'rgba(0,0,0,0)');
  v.addColorStop(1, 'rgba(0,0,0,0.5)');
  ctx.fillStyle = v;
  ctx.fillRect(0, 0, W, H);
}

function drawHeader(t) {
  const k = currentScene(t);
  const id = SCENE_IDS[k];
  const bIn = BOUND[k], bOut = BOUND[k + 1];
  const a = clamp(Math.min(ease(prog(t, bIn + 0.05, bIn + 0.45)),
                           1 - ease(prog(t, bOut - 0.35, bOut - 0.02))));
  if (a <= 0.001) return;
  dot(88, 74, 5, C.blue, { alpha: a, glow: 12 });
  text(SC[id].label, 108, 74, { size: 24, color: C.muted, alpha: a, ls: 2, weight: 600 });
  text('论文解读 · ' + ((T.paper && T.paper.arxiv) ? T.paper.arxiv : ''), 1836, 74, { size: 22, color: C.dim, align: 'right', alpha: a });
}

/* ---- 可复用小部件 ---- */

/* 迷你时钟映射图：在 (x0..x1) 上画上=屏幕时间、下=世界时间两条轴 + 若干映射带
   segs: [{t0,t1,w0,w1,color,alpha}]  (0..1 的相对区间) */
function miniClockMap(x0, x1, yT, yB, segs, o = {}) {
  const { alpha = 1, axisColorT = C.blue, axisColorB = C.green, tick = 4 } = o;
  if (alpha <= 0.001) return;
  axis(x0, x1, yT, axisColorT, { alpha: alpha * 0.9, lw: 3, ticks: 0 });
  axis(x0, x1, yB, axisColorB, { alpha: alpha * 0.9, lw: 3, ticks: 0 });
  const X = (q) => lerp(x0, x1, q);
  for (const s of segs) {
    ribbon(X(s.t0), X(s.t1), yT, X(s.w0), X(s.w1), yB, s.color || C.blue,
           { alpha: alpha * (s.alpha ?? 1), fillA: 0.2, strokeA: 0.85, lw: 2 });
  }
  // 小标签
  tLabel(x0, yT - 26, 'screen', axisColorT, { size: 20, alpha: alpha * 0.9 });
  tLabel(x0, yB + 30, 'world', axisColorB, { size: 20, alpha: alpha * 0.9 });
}

/* 事件表（场景 4 / 场景 5 复用）。返回每行 y 中心 */
function eventTable(x, y, w, o = {}) {
  const { alpha = 1, headA = 1, rows = [], rowAlpha = [], headSize = 27 } = o;
  const colW = [0.34, 0.33, 0.33];
  const c0 = x, c1 = x + w * colW[0], c2 = x + w * (colW[0] + colW[1]);
  const rowH = 66, headH = 62;
  if (alpha <= 0.001) return;

  ctx.save();
  ctx.globalAlpha *= alpha;

  // 表头
  ctx.save();
  ctx.globalAlpha *= headA;
  rr(x, y, w, headH, 14);
  ctx.fillStyle = 'rgba(255,255,255,0.07)';
  ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.12)';
  ctx.lineWidth = 2; ctx.stroke();
  ctx.restore();
  text('事件', c0 + 26, y + headH / 2, { size: headSize, color: C.ink, alpha: headA, weight: 600 });
  text('屏幕时间', c1 + 26, y + headH / 2, { size: headSize, color: C.blue, alpha: headA, weight: 600 });
  const wB = ctx.measureText('世界时间').width;
  text('世界时间', c2 + 26, y + headH / 2, { size: headSize, color: C.green, alpha: headA, weight: 600 });

  // 分隔竖线
  seg(c1, y + 8, c1, y + headH - 8, { color: 'rgba(255,255,255,0.14)', lw: 2, alpha: headA });
  seg(c2, y + 8, c2, y + headH - 8, { color: 'rgba(255,255,255,0.14)', lw: 2, alpha: headA });

  // 行
  rows.forEach((row, i) => {
    const a = rowAlpha[i] ?? 1;
    if (a <= 0.001) return;
    const ry = y + headH + i * rowH;
    ctx.save();
    ctx.globalAlpha *= a;
    // 行底色
    rr(x, ry + 4, w, rowH - 8, 10);
    ctx.fillStyle = 'rgba(255,255,255,0.035)';
    ctx.fill();
    text(row[0], c0 + 26, ry + rowH / 2, { size: 28, color: C.ink });
    text(row[1], c1 + 26, ry + rowH / 2, { size: 28, color: C.blue, weight: 600 });
    text(row[2], c2 + 26, ry + rowH / 2, { size: 28, color: C.green, weight: 600 });
    ctx.restore();
  });
  ctx.restore();
  return { c0, c1, c2, rowH, headH, rowY: (i) => y + headH + i * rowH + rowH / 2 };
}

/* 小对勾徽章 */
function checkBadge(cx, cy, r, color, o = {}) {
  const { alpha = 1, lw = 5 } = o;
  if (alpha <= 0.001) return;
  ctx.save();
  ctx.globalAlpha *= alpha;
  ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2);
  ctx.fillStyle = hexA(color, 0.16); ctx.fill();
  ctx.strokeStyle = hexA(color, 0.8); ctx.lineWidth = lw; ctx.stroke();
  ctx.restore();
  check(cx, cy + 1, r * 0.95, color, { alpha, lw });
}

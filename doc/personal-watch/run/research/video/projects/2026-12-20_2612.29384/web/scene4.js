'use strict';
/* 场景 4 · 调速器与结果 */

function scene_s4(t) {
  const s = SC.s4;
  const l1 = L('l4_1').start;
  const l2 = L('l4_2').start;
  const l3 = L('l4_3').start;
  const l4 = L('l4_4').start;
  const l5 = L('l4_5').start;
  const l6 = L('l4_6').start;
  const l7 = L('l4_7').start;

  const aA = win(t, s.start + 0.05, s.start + 0.55, l3 - 0.3, l3 + 0.05);
  if (aA > 0.001) drawGovernor(t, aA, l1, l2);

  const aB = win(t, l3 - 0.15, l3 + 0.35, l5 - 0.3, l5 + 0.05);
  if (aB > 0.001) drawResults(t, aB, l3, l4);

  const aC = win(t, l5 - 0.15, l5 + 0.35, l6 - 0.3, l6 + 0.05);
  if (aC > 0.001) drawThreshold(t, aC, l5);

  const aD = win(t, l6 - 0.15, l6 + 0.35, l7 - 0.3, l7 + 0.05);
  if (aD > 0.001) drawIssues(t, aD, l6);

  const aE = ease(prog(t, l7 - 0.15, l7 + 0.35));
  if (aE > 0.001) drawChanges(t, aE, l7);
}

/* ---------- A：调速器（governor）与「进展」的定义 ---------- */
function drawGovernor(t, a, l1, l2) {
  text('调速器（governor）：只在「反复压缩 + 没有进展」时停下', 960, 160, { size: 36, weight: 600, align: 'center', alpha: a });

  // 左：两个条件 → STOP
  panel(160, 232, 760, 480, { r: 24, alpha: a, fill: '#0f1420' });
  const c1 = ease(prog(t, l1 + 0.9, l1 + 1.5));
  const c2 = ease(prog(t, l1 + 2.4, l1 + 3.0));
  check(206, 304, 24, C.green, { alpha: a * c1, lw: 5 });
  text('反复压缩', 250, 304, { size: 30, color: C.ink, alpha: a * c1, weight: 600 });
  chip('可见的反复压缩', 480, 280, C.blue, { size: 24, alpha: a * c1 });

  check(206, 404, 24, C.green, { alpha: a * c2, lw: 5 });
  text('没有可见进展', 250, 404, { size: 30, color: C.ink, alpha: a * c2, weight: 600 });
  chip('无新信息', 520, 380, C.orange, { size: 24, alpha: a * c2 });

  const aStop = ease(prog(t, l1 + 3.6, l1 + 4.3));
  arrow(540, 500, 540, 566, { color: C.red, lw: 5, head: 18, alpha: a * aStop });
  panel(380, 574, 320, 96, { r: 20, alpha: a * aStop, fill: '#1c1214', stroke: hexA(C.red, 0.6), lw: 3 });
  text('STOP', 540, 622, { size: 48, color: C.red, align: 'center', weight: 800, alpha: a * aStop });

  // 右：什么算进展
  const aP = ease(prog(t, l2 + 0.2, l2 + 0.8));
  panel(990, 232, 770, 480, { r: 24, alpha: a, fill: '#0f1420', stroke: hexA(C.green, 0.3) });
  text('什么算「进展」？', 1030, 300, { size: 34, weight: 700, alpha: a * aP, color: C.green });

  const aP1 = ease(prog(t, l2 + 1.2, l2 + 1.8));
  check(1050, 392, 24, C.green, { alpha: a * aP1, lw: 5 });
  text('以前没见过的新文本', 1094, 392, { size: 30, color: C.ink, alpha: a * aP1, weight: 600 });
  text('（来自没见过的工具调用）', 1094, 434, { size: 22, color: C.muted, alpha: a * aP1 });

  const aP2 = ease(prog(t, l2 + 3.0, l2 + 3.6));
  check(1050, 516, 24, C.green, { alpha: a * aP2, lw: 5 });
  text('全新的「工具 + 参数」组合', 1094, 516, { size: 30, color: C.ink, alpha: a * aP2, weight: 600 });
  text('（写入动作）', 1094, 558, { size: 22, color: C.muted, alpha: a * aP2 });

  const aP3 = ease(prog(t, l2 + 4.6, l2 + 5.2));
  text('只有这些，才把结果算作新进展', 1375, 660, { size: 26, color: C.muted, align: 'center', alpha: a * aP3 });
}

/* ---------- B：48/48 与 86.8–99.8% ---------- */
function drawResults(t, a, l3, l4) {
  text('留出设置（held-out）', 960, 164, { size: 32, color: C.muted, align: 'center', alpha: a, weight: 600 });

  const a1 = ease(prog(t, l3 + 0.5, l3 + 1.1));
  panel(230, 220, 700, 300, { r: 24, alpha: a * a1, fill: '#0f1a12', stroke: hexA(C.green, 0.5), lw: 3 });
  checkBadge(320, 300, 34, C.green, { alpha: a * a1, lw: 5 });
  text('48 / 48', 900, 330, { size: 84, color: C.green, weight: 800, align: 'right', alpha: a * a1 });
  text('脚本循环全被叫停', 620, 444, { size: 34, color: C.ink, align: 'center', alpha: a * a1, weight: 600 });

  const a2 = ease(prog(t, l3 + 2.4, l3 + 3.0));
  panel(990, 220, 700, 300, { r: 24, alpha: a * a2, fill: '#0f1420', stroke: hexA(C.blue, 0.5), lw: 3 });
  checkBadge(1080, 300, 34, C.blue, { alpha: a * a2, lw: 5 });
  text('48 / 48', 1660, 330, { size: 84, color: C.blue, weight: 800, align: 'right', alpha: a * a2 });
  text('正常对照全部放行', 1380, 444, { size: 34, color: C.ink, align: 'center', alpha: a * a2, weight: 600 });

  // 少转发 token
  const aT = ease(prog(t, l4 + 0.2, l4 + 0.9));
  text('循环上少转发的 token', 960, 594, { size: 34, weight: 600, align: 'center', alpha: a * aT });
  const x0 = 420, x1 = 1500, y = 692;
  seg(x0, y, x1, y, { color: 'rgba(255,255,255,0.18)', lw: 18, alpha: a * aT });
  const p0 = 0.868, p1 = 0.998;
  ctx.save();
  ctx.globalAlpha = a * aT;
  ctx.shadowColor = C.green; ctx.shadowBlur = 18;
  rr(lerp(x0, x1, p0), y - 9, lerp(x0, x1, p1) - lerp(x0, x1, p0), 18, 9);
  ctx.fillStyle = hexA(C.green, 0.9); ctx.fill();
  ctx.restore();
  dot(lerp(x0, x1, p0), y, 8, C.green, { alpha: a * aT });
  dot(lerp(x0, x1, p1), y, 8, C.green, { alpha: a * aT });
  text('86.8%', lerp(x0, x1, p0), y - 44, { size: 30, color: C.green, align: 'center', alpha: a * aT, weight: 700 });
  text('99.8%', lerp(x0, x1, p1), y - 44, { size: 30, color: C.green, align: 'center', alpha: a * aT, weight: 700 });
  text('比无护栏运行少转发 86.8% – 99.8%', 960, 764, { size: 26, color: C.muted, align: 'center', alpha: a * aT });
}

/* ---------- C：阈值上下各 40 次 ---------- */
function drawThreshold(t, a, l5) {
  text('把 pi 的压缩阈值上下调一调', 960, 160, { size: 38, weight: 600, align: 'center', alpha: a });
  text('参考值 = 脚本最后一次读取后 pi 的大小估计 · 模型 GPT-5-mini', 960, 214, { size: 24, color: C.muted, align: 'center', alpha: a });

  drawDots(260, 280, C.red, 11, '阈值低于参考值', '11 / 40 循环直到被停止', a * ease(prog(t, l5 + 0.3, l5 + 0.9)), t, l5 + 0.6);
  drawDots(1020, 280, C.green, 0, '阈值高于参考值', '0 / 40 循环', a * ease(prog(t, l5 + 3.2, l5 + 3.8)), t, l5 + 3.5);
}

function drawDots(x, y, color, nLoop, title, caption, a, t, ts) {
  if (a <= 0.001) return;
  panel(x, y, 640, 460, { r: 24, alpha: a, fill: '#0f1420', stroke: hexA(color, 0.4), lw: 3 });
  text(title, x + 320, y + 58, { size: 30, color: C.ink, align: 'center', alpha: a, weight: 700 });
  for (let i = 0; i < 40; i++) {
    const col = i % 8, row = Math.floor(i / 8);
    const gx = x + 112 + col * 60, gy = y + 126 + row * 54;
    const da = a * ease(prog(t, ts + i * 0.03, ts + 0.35 + i * 0.03));
    const isLoop = i < nLoop;
    dot(gx, gy, 15, isLoop ? C.red : (nLoop === 0 ? hexA(C.green, 0.85) : hexA('#ffffff', 0.22)),
        { alpha: da, glow: isLoop ? 14 : 0 });
  }
  const ca = a * ease(prog(t, ts + 1.6, ts + 2.2));
  text(caption, x + 320, y + 404, { size: 34, color: color, align: 'center', alpha: ca, weight: 700 });
}

/* ---------- D：2,452 / 6,011 议题 ---------- */
function drawIssues(t, a, l6) {
  text('20 个工具框架的公开议题（issues）', 960, 160, { size: 36, weight: 600, align: 'center', alpha: a });

  // 左：2,452 / 6,011
  const a1 = ease(prog(t, l6 + 0.3, l6 + 0.9));
  panel(180, 216, 700, 300, { r: 24, alpha: a * a1, fill: '#0f1420', stroke: hexA(C.yellow, 0.4) });
  const k = easeOut(prog(t, l6 + 0.6, l6 + 1.8));
  text(Math.round(2452 * k).toLocaleString('en-US'), 530, 340, { size: 92, color: C.yellow, weight: 800, align: 'center', alpha: a * a1 });
  text('/ 6,011 份被判定与循环相关', 530, 438, { size: 30, color: C.ink, align: 'center', alpha: a * a1, weight: 600 });

  // 右：占比翻倍（示意）
  const a2 = ease(prog(t, l6 + 2.0, l6 + 2.6));
  panel(1020, 216, 720, 300, { r: 24, alpha: a * a2, fill: '#0f1420', stroke: hexA(C.orange, 0.4) });
  text('占全部议题的比例（示意）', 1380, 252, { size: 22, color: C.muted, align: 'center', alpha: a * a2 });
  const bx = 1140, by = 470;
  const h1 = 52, h2 = 122;
  ctx.save();
  ctx.globalAlpha = a * a2;
  rr(bx, by - h1, 120, h1, 10); ctx.fillStyle = hexA(C.blue, 0.7); ctx.fill();
  rr(bx + 260, by - h2, 120, h2, 10); ctx.fillStyle = hexA(C.orange, 0.85); ctx.fill();
  ctx.restore();
  text('2025 Q1', bx + 60, by + 32, { size: 22, color: C.muted, align: 'center', alpha: a * a2 });
  text('2026 Q3', bx + 320, by + 32, { size: 22, color: C.muted, align: 'center', alpha: a * a2 });
  arrow(bx + 150, by - 96, bx + 246, by - 140, { color: C.orange, lw: 4, head: 16, alpha: a * a2 });
  text('翻了一倍多', bx + 350, by - 166, { size: 26, color: C.orange, align: 'center', alpha: a * a2, weight: 700 });
}

/* ---------- E：46 项改动 ---------- */
function drawChanges(t, a, l7) {
  text('46 项循环限制改动 · 每项至少 3 周随访', 960, 156, { size: 36, weight: 600, align: 'center', alpha: a });

  const aGrid = ease(prog(t, l7 + 0.3, l7 + 0.9));
  panel(260, 220, 1400, 320, { r: 24, alpha: a * aGrid, fill: '#0f1420' });
  for (let i = 0; i < 46; i++) {
    const col = i % 23, row = Math.floor(i / 23);
    const gx = 320 + col * 56, gy = 300 + row * 110;
    const si = a * aGrid * ease(prog(t, l7 + 0.5 + i * 0.04, l7 + 0.85 + i * 0.04));
    panel(gx, gy, 38, 78, { r: 8, alpha: si, fill: '#141c2e', stroke: C.panelEdge });
    dot(gx + 19, gy + 26, 7, C.red, { alpha: si, glow: 10 });
    seg(gx + 19, gy + 40, gx + 19, gy + 66, { color: hexA(C.red, 0.5), lw: 3, alpha: si });
  }

  const aT = ease(prog(t, l7 + 3.4, l7 + 4.1));
  text('每一项改动之后，都出现了新的针对性循环报告', 960, 636, { size: 40, color: C.yellow, align: 'center', alpha: a * aT, weight: 700 });
  text('局部补丁打不完：循环会换一种姿势回来', 960, 712, { size: 28, color: C.muted, align: 'center', alpha: a * aT });
}

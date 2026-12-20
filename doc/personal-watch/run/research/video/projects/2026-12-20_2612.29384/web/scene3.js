'use strict';
/* 场景 3 · 三个文件装不下：pi 的数字 → 丢文件循环 → 计数 → 预测与复现 */

function scene_s3(t) {
  const s = SC.s3;
  const l1 = L('l3_1').start;
  const l2 = L('l3_2').start;
  const l3 = L('l3_3').start;
  const l4 = L('l3_4').start;
  const l5 = L('l3_5').start;
  const l6 = L('l3_6').start;
  const l7 = L('l3_7').start;
  const l8 = L('l3_8').start;
  const l9 = L('l3_9').start;

  const aA = win(t, s.start + 0.05, s.start + 0.55, l4 - 0.3, l4 + 0.05);
  if (aA > 0.001) drawWindowNumbers(t, aA, l1, l2, l3);

  const aB = win(t, l4 - 0.15, l4 + 0.35, l7 - 0.3, l7 + 0.05);
  if (aB > 0.001) drawEviction(t, aB, l4, l5, l6);

  const aC = win(t, l7 - 0.15, l7 + 0.35, l8 - 0.3, l8 + 0.05);
  if (aC > 0.001) drawCounters(t, aC, l7);

  const aD = win(t, l8 - 0.15, l8 + 0.35, l9 - 0.3, l9 + 0.05);
  if (aD > 0.001) drawPrediction(t, aD, l8);

  const aE = ease(prog(t, l9 - 0.15, l9 + 0.35));
  if (aE > 0.001) drawReproduce(t, aE, l9);
}

/* ---------- A：40k 窗口、25,322 请求、23,616 阈值 ---------- */
function drawWindowNumbers(t, a, l1, l2, l3) {
  text('例：工具框架 pi · 脚本要同时看到 3 个文件', 960, 162, { size: 38, weight: 600, align: 'center', alpha: a });

  // 三个文件卡
  for (let i = 0; i < 3; i++) {
    const fa = a * ease(prog(t, l1 + 0.4 + i * 0.45, l1 + 0.85 + i * 0.45));
    const x = 690 + i * 210;
    panel(x, 216, 180, 72, { r: 14, alpha: fa, fill: '#121a2a', stroke: hexA(C.green, 0.35) });
    text('文件 F' + (i + 1), x + 90, 252, { size: 24, color: C.ink, align: 'center', alpha: fa, weight: 600 });
  }

  const x0 = 260, x1 = 1660, y = 470;
  const X = (v) => lerp(x0, x1, v / 40000);

  // 窗口底线
  panel(x0, y - 90, x1 - x0, 180, { r: 18, alpha: a, fill: '#0f1420' });
  text('上下文窗口 40,000 token', x0, 400, { size: 28, color: C.muted, alpha: a, weight: 600 });

  // l3_2：完整请求 25,322
  const aReq = ease(prog(t, l2 + 0.1, l2 + 1.4));
  const reqX = X(25322 * easeOut(prog(t, l2 + 0.1, l2 + 2.4)));
  if (aReq > 0.001) {
    panel(x0, y - 26, Math.max(12, reqX - x0), 52, { r: 12, alpha: a * aReq, fill: hexA(C.blue, 0.28), stroke: hexA(C.blue, 0.8), lw: 2 });
  }
  const aReqN = a * ease(prog(t, l2 + 1.8, l2 + 2.4));
  seg(X(25322), y - 74, X(25322), y + 74, { color: C.blue, lw: 3, alpha: a * aReqN, dash: [7, 7] });
  text('完整请求 25,322 ✓ 看着够用', X(25322), 356, { size: 26, color: C.blue, align: 'center', alpha: a * aReqN, weight: 700 });

  // l3_3：预留 16,384 → 阈值 23,616
  const aRes = ease(prog(t, l3 + 0.1, l3 + 0.9));
  if (aRes > 0.001) {
    const rx0 = X(23616), rx1 = X(40000);
    ctx.save();
    ctx.globalAlpha = a * aRes;
    rr(rx0, y - 26, rx1 - rx0, 52, 12);
    ctx.fillStyle = hexA(C.orange, 0.22); ctx.fill();
    ctx.strokeStyle = hexA(C.orange, 0.8); ctx.lineWidth = 2; ctx.setLineDash([7, 6]); ctx.stroke();
    ctx.restore();
    text('为回复预留 16,384', (rx0 + rx1) / 2, 404, { size: 24, color: C.orange, align: 'center', alpha: a * aRes, weight: 600 });

    seg(X(23616), y - 130, X(23616), y + 120, { color: C.yellow, lw: 4, alpha: a * aRes });
    text('压缩触发阈值 = 23,616', X(23616) + 16, 604, { size: 28, color: C.yellow, align: 'center', alpha: a * aRes, weight: 700 });
    mathLine([
      { s: '40,000 − 16,384 = ', color: C.ink },
      { s: '23,616', color: C.yellow, weight: 700 },
    ], 760, 660, { size: 30, alpha: a * aRes });
  }

  // l3_3 末：请求越线
  const aOver = ease(prog(t, l3 + 4.2, l3 + 4.9));
  if (aOver > 0.001) {
    arrow(X(23616) + 110, 548, X(25322) - 4, 500, { color: C.red, lw: 4, head: 16, alpha: a * aOver });
    text('25,322 > 23,616 · 其实已经越线', 1370, 700, { size: 28, color: C.red, align: 'center', alpha: a * aOver, weight: 700 });
  }
}

/* ---------- B：压缩 → 丢 F1 → 重读 → 又挤掉 F2 ---------- */
function drawEviction(t, a, l4, l5, l6) {
  text('第三次读取后：估计 25,303 > 阈值 23,616 → 压缩', 960, 158, { size: 34, weight: 600, align: 'center', alpha: a * ease(prog(t, l4 + 0.1, l4 + 0.7)) });

  const files = [
    { x: 380, name: '文件 F1', color: C.orange },
    { x: 810, name: '文件 F2', color: C.green },
    { x: 1240, name: '文件 F3', color: C.green },
  ];

  const aTail = ease(prog(t, l4 + 1.6, l4 + 2.2));
  files.forEach((f, i) => {
    const fa = a * ease(prog(t, l4 + 0.2 + i * 0.2, l4 + 0.65 + i * 0.2));
    const isF1 = i === 0, isF2 = i === 1;
    const lost = (isF1 && t > l5 - 0.1) || (isF2 && t > l6 + 0.1);
    panel(f.x, 250, 300, 170, {
      r: 20, alpha: fa, fill: lost ? '#1c1214' : (i === 0 ? '#1b1a12' : '#0f1a12'),
      stroke: lost ? hexA(C.red, 0.55) : hexA(f.color, 0.45), lw: lost ? 3 : 2,
    });
    text(f.name, f.x + 150, 312, { size: 32, color: lost ? C.red : f.color, align: 'center', alpha: fa, weight: 700 });
    text(lost ? '被压缩挤掉' : (i === 0 ? '第一个文件' : '在尾部里'), f.x + 150, 372, {
      size: 24, color: lost ? C.red : C.muted, align: 'center', alpha: fa,
    });
    if (lost) cross(f.x + 252, 280, 24, C.red, { alpha: fa, lw: 5 });
  });

  // 尾部括号：保留最后两个文件
  if (aTail > 0.001) {
    seg(810, 466, 1540, 466, { color: C.green, lw: 4, alpha: a * aTail });
    seg(810, 452, 810, 480, { color: C.green, lw: 4, alpha: a * aTail });
    seg(1540, 452, 1540, 480, { color: C.green, lw: 4, alpha: a * aTail });
    text('尾部 20,000 token：只保留最后两个文件', 1175, 506, { size: 26, color: C.green, align: 'center', alpha: a * aTail, weight: 600 });
  }

  // l3_5：F1 被摘要省略 → 只好重读
  const aR1 = ease(prog(t, l5 + 0.5, l5 + 1.2));
  if (aR1 > 0.001) {
    text('摘要省略了 F1', 530, 560, { size: 28, color: C.red, align: 'center', alpha: a * aR1, weight: 700 });
    arrow(530, 592, 530, 660, { color: C.orange, lw: 4, head: 16, alpha: a * aR1 });
    chip('重读 F1', 400, 676, C.orange, { size: 28, alpha: a * aR1 });
  }

  // l3_6：重读触发压缩 → 又挤掉 F2
  const aR2 = ease(prog(t, l6 + 0.1, l6 + 0.8));
  if (aR2 > 0.001) {
    seg(530, 740, 530, 786, { color: C.orange, lw: 4, alpha: a * aR2 });
    seg(530, 786, 1136, 786, { color: C.orange, lw: 4, alpha: a * aR2 });
    arrow(1136, 786, 1136, 748, { color: C.orange, lw: 4, head: 16, alpha: a * aR2 });
    text('再次读取又触发压缩 → 挤掉另一个文件 F2', 960, 836, { size: 28, color: C.yellow, align: 'center', alpha: a * aR2, weight: 700 });
    text('第二个文件没了，又得重读……（示意）', 960, 588, { size: 22, color: C.dim, align: 'center', alpha: a * aR2 * 0.9 });
  }
}

/* ---------- C：180 秒的计数 ---------- */
function drawCounters(t, a, l7) {
  text('pi · 计时器 180 秒', 960, 180, { size: 44, weight: 700, align: 'center', alpha: a });

  const tiles = [
    { x: 220, num: 2731, label: '次压缩', color: C.blue, ts: l7 + 0.4 },
    { x: 740, num: 2730, label: '次重复读取', color: C.orange, ts: l7 + 1.6 },
    { x: 1260, num: 0, label: '次写入', color: C.red, ts: l7 + 2.8 },
  ];
  tiles.forEach((tl) => {
    const ta = a * ease(prog(t, tl.ts, tl.ts + 0.5));
    panel(tl.x, 300, 440, 330, { r: 24, alpha: ta, fill: '#101724', stroke: hexA(tl.color, 0.4) });
    const k = easeOut(prog(t, tl.ts + 0.1, tl.ts + 1.1));
    const val = Math.round(tl.num * k);
    text(String(val), tl.x + 220, 452, { size: 104, color: tl.color, weight: 800, align: 'center', alpha: ta });
    text(tl.label, tl.x + 220, 566, { size: 34, color: C.ink, align: 'center', alpha: ta, weight: 600 });
  });

  const aF = ease(prog(t, l7 + 4.2, l7 + 4.9));
  text('每一步单独看都成功，却永远写不出结果', 960, 714, { size: 36, color: C.yellow, align: 'center', alpha: a * aF, weight: 600 });
}

/* ---------- D：预注册预测 60 / 62 ---------- */
function drawPrediction(t, a, l8) {
  text('提前登记的预测', 960, 190, { size: 32, color: C.muted, align: 'center', alpha: a, weight: 600 });

  panel(520, 250, 880, 380, { r: 26, alpha: a, fill: '#0f1420', stroke: hexA(C.green, 0.4), lw: 3 });
  const k = easeOut(prog(t, l8 + 0.4, l8 + 1.5));
  text(Math.round(60 * k) + ' / 62', 960, 420, { size: 120, color: C.green, weight: 800, align: 'center', alpha: a });
  text('预测命中', 960, 540, { size: 38, color: C.ink, align: 'center', alpha: a, weight: 600 });
  check(640, 596, 28, C.green, { alpha: a * ease(prog(t, l8 + 1.8, l8 + 2.3)), lw: 5 });
  text('在测试新的文件数量或大小之前就写下', 960, 596, { size: 28, color: C.muted, align: 'center', alpha: a * ease(prog(t, l8 + 1.8, l8 + 2.3)) });
}

/* ---------- E：六个工具框架 + Hermes 1.32 亿 ---------- */
function drawReproduce(t, a, l9) {
  text('在 6 个已发布的开源工具框架上复现', 960, 166, { size: 36, weight: 600, align: 'center', alpha: a });

  const cards = [
    { name: 'pi', sub: '转到计时器', ok: true },
    { name: '框架 2', sub: '转到计时器', ok: true },
    { name: '框架 3', sub: '转到计时器', ok: true },
    { name: '框架 4', sub: '转到计时器', ok: true },
    { name: '框架 5', sub: '触到内部上限', ok: false },
    { name: '框架 6', sub: '触到内部上限', ok: false },
  ];
  cards.forEach((c, i) => {
    const ca = a * ease(prog(t, l9 + 0.2 + i * 0.18, l9 + 0.65 + i * 0.18));
    const x = 236 + i * 246;
    const col = c.ok ? C.green : C.yellow;
    panel(x, 232, 220, 150, { r: 18, alpha: ca, fill: '#0f1420', stroke: hexA(col, 0.4) });
    text(c.name, x + 110, 284, { size: 28, color: C.ink, align: 'center', alpha: ca, weight: 700 });
    text(c.sub, x + 110, 334, { size: 21, color: col, align: 'center', alpha: ca, weight: 600 });
  });
  const aN = ease(prog(t, l9 + 2.0, l9 + 2.6));
  text('4 个一直循环到计时器到期（pi 为 180 秒）· 2 个触到步数或重试上限', 960, 430, {
    size: 24, color: C.muted, align: 'center', alpha: a * aN,
  });

  // Hermes 横幅
  const aH = ease(prog(t, l9 + 3.2, l9 + 3.9));
  panel(300, 500, 1320, 220, { r: 24, alpha: a * aH, fill: '#1c1214', stroke: hexA(C.red, 0.5), lw: 3 });
  text('Hermes 工具框架 · 一次运行', 360, 558, { size: 30, color: C.muted, alpha: a * aH, weight: 600 });
  text('1.32 亿', 820, 640, { size: 88, color: C.red, weight: 800, align: 'center', alpha: a * aH });
  text('input token', 1050, 622, { size: 34, color: C.red, alpha: a * aH, weight: 600 });
  text('却没有任何结果', 1050, 674, { size: 28, color: C.muted, alpha: a * aH });
}

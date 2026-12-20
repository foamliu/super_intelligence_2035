'use strict';
/* 场景 1 · 钩子：1.32 亿词片段 vs 写入 0 */

function scene_s1(t) {
  const s = SC.s1;
  const l1 = L('l1_1').start;
  const l2 = L('l1_2').start;
  const aIn = ease(prog(t, s.start + 0.15, s.start + 0.85));

  /* ---------- 左：编码智能体 ---------- */
  panel(150, 190, 700, 560, { r: 24, alpha: aIn, fill: '#0f1420' });
  text('编码智能体', 190, 244, { size: 30, color: C.muted, weight: 600, alpha: aIn });
  text('harness ↔ 文件', 810, 244, { size: 22, color: C.dim, align: 'right', alpha: aIn });

  // 对话气泡（逐条出现）
  const msgs = [
    ['读文件 A', l1 + 0.4],
    ['读文件 B', l1 + 1.0],
    ['读文件 C', l1 + 1.6],
    ['压缩上下文…', l1 + 2.2],
  ];
  msgs.forEach((m, i) => {
    const a = aIn * ease(prog(t, m[1], m[1] + 0.45));
    const y = 316 + i * 88;
    panel(200, y, 600, 66, { r: 16, alpha: a, fill: i === 3 ? '#1b1a12' : '#141c2e',
                             stroke: i === 3 ? hexA(C.yellow, 0.4) : hexA(C.blue, 0.25) });
    text(m[0], 232, y + 34, { size: 26, color: i === 3 ? C.yellow : C.ink, alpha: a, weight: 600 });
    if (i === 3) cross(746, y + 34, 22, C.red, { alpha: a, lw: 4 });
    else dot(748, y + 34, 5, C.blue, { alpha: a, glow: 10 });
  });

  // 文件卡
  const aF = aIn * ease(prog(t, l1 + 0.8, l1 + 1.4));
  for (let i = 0; i < 3; i++) {
    const fx = 205 + i * 205;
    panel(fx, 668, 170, 60, { r: 12, alpha: aF, fill: '#121a2a', stroke: C.panelEdge });
    text('文件 ' + 'ABC'[i], fx + 85, 698, { size: 22, color: C.muted, align: 'center', alpha: aF, weight: 600 });
  }

  /* ---------- 右：大数字 ---------- */
  const aR = ease(prog(t, s.start + 0.45, s.start + 1.05));
  panel(940, 190, 830, 560, { r: 24, alpha: aR, fill: '#0f1420', stroke: hexA(C.orange, 0.35) });

  const k = easeOut(prog(t, l1 + 0.5, l1 + 4.0));
  const n = Math.round(132000000 * k);
  text(n.toLocaleString('en-US'), 1355, 380, { size: 88, color: C.orange, weight: 800, align: 'center', alpha: aR });
  text('input token（词片段）', 1355, 452, { size: 28, color: C.muted, align: 'center', alpha: aR });

  seg(1040, 500, 1670, 500, { color: 'rgba(255,255,255,0.14)', lw: 2, alpha: aR });

  const aW = ease(prog(t, l1 + 4.3, l1 + 4.9));
  text('写入：', 1120, 570, { size: 38, color: C.muted, alpha: aR * aW });
  text('0', 1262, 566, { size: 74, color: C.red, weight: 800, alpha: aR * aW });
  text('行', 1312, 576, { size: 32, color: C.red, alpha: aR * aW });
  cross(1530, 566, 44, C.red, { alpha: aR * aW, lw: 8 });
  text('什么都没写出来', 1355, 668, { size: 30, color: C.red, align: 'center', alpha: aR * aW, weight: 600 });

  /* ---------- 底部：不是模型太笨 ---------- */
  const aC = ease(prog(t, l2 + 0.2, l2 + 0.8));
  const w1 = chip('不是崩溃', 560, 816, C.muted, { size: 28, alpha: aC });
  chip('不是模型太笨', 560 + w1 + 24, 816, C.muted, { size: 28, alpha: aC });
  const aD = ease(prog(t, l2 + 2.6, l2 + 3.2));
  chip('是工具框架把自己锁进了死循环', 1080, 816, C.yellow, { size: 28, alpha: aD });
}

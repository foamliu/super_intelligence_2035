'use strict';
/* 场景 3 · 数据与 NetlistQA 三视图 */
function scene_s3(t) {
  const s = SC.s3;
  const l1 = L('l3_1').start, l2 = L('l3_2').start, l3 = L('l3_3').start, l4 = L('l3_4').start;
  const aT = win(t, s.start + 0.05, s.start + 0.55, s.end - 0.3, s.end + 0.05);
  if (aT <= 0.001) return;

  text('数据：1,045 个电路记录 → 58k 对比视图 + 8k 文本产物', 960, 156, { size: 38, color: C.ink, align: 'center', alpha: aT, weight: 700 });
  text('Corpus · 按电路划分，派生视图与源电路同属训练或测试', 960, 210, { size: 24, color: C.muted, align: 'center', alpha: aT });

  const a1 = aT * ease(prog(t, l1 - 0.05, l1 + 0.5));
  panel(150, 268, 650, 160, { r: 22, alpha: a1, fill: '#0f1420', stroke: hexA(C.blue, 0.55), lw: 2 });
  text('1,045', 475, 342, { size: 66, color: C.blue, align: 'center', alpha: a1, weight: 800 });
  text('电路记录', 475, 396, { size: 26, color: C.muted, align: 'center', alpha: a1 });

  const a2 = aT * ease(prog(t, l1 + 0.35, l1 + 0.95));
  panel(880, 268, 420, 160, { r: 22, alpha: a2, fill: '#0f1a12', stroke: hexA(C.green, 0.55), lw: 2 });
  text('894', 1090, 334, { size: 54, color: C.green, align: 'center', alpha: a2, weight: 800 });
  text('训练', 1090, 392, { size: 24, color: C.muted, align: 'center', alpha: a2 });
  panel(1360, 268, 420, 160, { r: 22, alpha: a2, fill: '#14110c', stroke: hexA(C.orange, 0.55), lw: 2 });
  text('151', 1570, 334, { size: 54, color: C.orange, align: 'center', alpha: a2, weight: 800 });
  text('测试', 1570, 392, { size: 24, color: C.muted, align: 'center', alpha: a2 });

  const a3 = aT * ease(prog(t, l2 - 0.05, l2 + 0.5));
  panel(150, 474, 760, 160, { r: 22, alpha: a3, fill: '#0f1a22', stroke: hexA(C.blue, 0.55), lw: 2 });
  text('~58k', 530, 544, { size: 58, color: C.blue, align: 'center', alpha: a3, weight: 800 });
  text('对比视图（拓扑保持正样本 + 拓扑破坏硬负样本）', 530, 600, { size: 23, color: C.muted, align: 'center', alpha: a3 });
  panel(960, 474, 810, 160, { r: 22, alpha: a3, fill: '#0f1a16', stroke: hexA(C.green, 0.55), lw: 2 });
  text('~8k', 1365, 544, { size: 58, color: C.green, align: 'center', alpha: a3, weight: 800 });
  text('文本产物：提示 / 解释 / 推导 / 问答', 1365, 600, { size: 23, color: C.muted, align: 'center', alpha: a3 });

  // NetlistQA triplets
  const a4 = aT * ease(prog(t, l3 - 0.05, l3 + 0.5));
  panel(150, 680, 1620, 150, { r: 22, alpha: a4, fill: '#101622', stroke: hexA(C.purple, 0.5), lw: 2 });
  text('NetlistQA：同一问题 × 三个网表视图', 200, 730, { size: 30, color: C.purple, alpha: a4, weight: 700 });
  const views = ['原始网表', '打乱行序', '节点匿名化'];
  views.forEach((v, i) => {
    const a = a4 * ease(prog(t, l3 + 0.2 + i * 0.18, l3 + 0.5 + i * 0.18));
    const x = 760 + i * 320;
    chip(v, x, 712, C.purple, { size: 24, alpha: a });
  });

  const a5 = aT * ease(prog(t, l4 - 0.05, l4 + 0.55));
  if (a5 > 0.001) {
    panel(300, 858, 1320, 88, { r: 20, alpha: a5, fill: '#0f1a12', stroke: hexA(C.green, 0.5), lw: 2 });
    text('三视图全对才算「可靠正确」· 528 题 · 零样本贪心解码', 960, 904, { size: 30, color: C.green, align: 'center', alpha: a5, weight: 700 });
  }
  text('据论文 §IV 数据与 Table II / §V-E 自绘 · 作者自报，未复现', 960, 976, { size: 20, color: C.dim, align: 'center', alpha: aT });
}

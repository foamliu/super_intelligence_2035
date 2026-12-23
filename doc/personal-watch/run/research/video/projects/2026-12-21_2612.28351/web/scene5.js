'use strict';
/* 场景 5 · 结论、边界、片尾卡 */

function scene_s5(t) {
  const s = SC.s5;
  const l1 = L('l5_1').start, l2 = L('l5_2').start, l3 = L('l5_3').start, l4 = L('l5_4').start, l5 = L('l5_5').start;

  const aA = win(t, s.start + 0.05, s.start + 0.55, l2 - 0.25, l2 + 0.05);
  if (aA > 0.001) drawIdea(t, aA, l1);

  const aB = win(t, l2 - 0.15, l2 + 0.35, l5 - 0.25, l5 + 0.05);
  if (aB > 0.001) drawCaveats(t, aB, l2, l3, l4);

  const aC = ease(prog(t, l5 - 0.15, l5 + 0.40));
  if (aC > 0.001) drawEndCard(t, aC, l5);
}

function drawIdea(t, aA, l1) {
  text('结论：省的是“表示的账”', 960, 190, { size: 44, weight: 700, align: 'center', alpha: aA });
  panel(220, 270, 1480, 390, { r: 26, alpha: aA, fill: '#0f1a12', stroke: hexA(C.green, 0.45), lw: 3 });
  const a1 = aA * ease(prog(t, l1 + 0.2, l1 + 0.8));
  text('同一内容，如果编码更紧凑：', 300, 356, { size: 34, color: C.ink, alpha: a1, weight: 600 });
  text('固定 token 预算下 → 能读到更多内容 → 更新步数更少', 300, 442, { size: 36, color: C.green, alpha: a1, weight: 700 });

  const a2 = aA * ease(prog(t, l1 + 1.8, l1 + 2.4));
  const items = [['−22.9%', '更新步数'], ['−23.0%', '训练时间'], ['+1.20', '微平均（pp）']];
  items.forEach((it, i) => {
    const ia = a2 * ease(prog(t, l1 + 2.0 + i * 0.25, l1 + 2.4 + i * 0.25));
    const x = 300 + i * 460;
    text(it[0], x, 536, { size: 54, color: i === 2 ? C.yellow : C.green, alpha: ia, weight: 800 });
    text(it[1], x + 6, 596, { size: 24, color: C.muted, alpha: ia });
  });
  const aN = aA * ease(prog(t, l1 + 3.2, l1 + 3.8));
  text('—— 这是中文 BPE 相对英文 BPE 的结果（752M，配对文档）', 960, 704, { size: 24, color: C.muted, align: 'center', alpha: aN });
}

function drawCaveats(t, aB, l2, l3, l4) {
  text('但有三条边界，不能读过头', 960, 134, { size: 42, weight: 700, align: 'center', alpha: aB });

  const a1 = aB * ease(prog(t, l2 + 0.1, l2 + 0.6));
  panel(220, 190, 1480, 200, { r: 22, alpha: a1, fill: '#1b1a12', stroke: hexA(C.yellow, 0.45), lw: 2.5 });
  chip('边界 1', 260, 218, C.yellow, { size: 24, alpha: a1 });
  text('英文是机器翻译，不是母语原文', 260, 294, { size: 34, color: C.ink, alpha: a1, weight: 700 });
  text('语言效应与翻译效应没有完全分开，论文也明确承认这一点', 260, 350, { size: 25, color: C.muted, alpha: a1 });

  const a2 = aB * ease(prog(t, l3 - 0.1, l3 + 0.4));
  panel(220, 420, 1480, 200, { r: 22, alpha: a2, fill: '#101a2c', stroke: hexA(C.blue, 0.4), lw: 2.5 });
  chip('边界 2', 260, 448, C.blue, { size: 24, alpha: a2 });
  text('准确率增益，主要来自 HellaSwag 与 DREAM 两项任务', 260, 524, { size: 32, color: C.ink, alpha: a2, weight: 700 });
  text('LexDP 的净增益里约 95.7% 来自这两项；其余六项差异很小', 260, 580, { size: 25, color: C.muted, alpha: a2 });

  const a3 = aB * ease(prog(t, l4 - 0.1, l4 + 0.4));
  panel(220, 650, 1480, 200, { r: 22, alpha: a3, fill: '#0f1a12', stroke: hexA(C.green, 0.5), lw: 3 });
  chip('边界 3', 260, 678, C.green, { size: 24, alpha: a3 });
  text('不是「中文更聪明」，而是分词与信息密度的成本账', 260, 754, { size: 32, color: C.green, alpha: a3, weight: 700 });
  text('同一模型换测试语言比较时，优势会随语言匹配反转（+7.83 pp）', 260, 810, { size: 24, color: C.muted, alpha: a3 });
}

function drawEndCard(t, aE, l5) {
  // simple token-cells motif
  const cells = [
    ['冬', 0], ['天', 1], ['，', 2], ['有', 3], ['些', 4], ['鸟', 5],
  ];
  cells.forEach((c, i) => {
    const x = 624 + i * 112, y = 152;
    panel(x, y, 92, 64, { r: 12, alpha: aE * 0.9, fill: hexA(C.green, i < 2 ? 0.30 : 0.14), stroke: hexA(C.green, 0.55), lw: 2 });
    text(c[0], x + 46, y + 34, { size: 30, color: C.ink, align: 'center', alpha: aE * 0.9, weight: 600 });
  });

  const t1 = ease(prog(t, l5 - 0.1, l5 + 0.4));
  text('From Linguistic Information Density', 960, 300, { size: 46, weight: 600, align: 'center', alpha: aE * t1 });
  text('to Pretraining Efficiency', 960, 360, { size: 46, weight: 600, align: 'center', alpha: aE * t1 });
  text('Evidence from Chinese–English Parallel Texts', 960, 418, { size: 26, color: C.muted, align: 'center', alpha: aE * t1 });

  const t2 = ease(prog(t, l5 + 0.2, l5 + 0.7));
  text('Ziliang Wang · School of Artificial Intelligence, Central South University', 960, 482, { size: 28, color: C.ink, align: 'center', alpha: aE * t2 });
  text('arXiv:2612.28351 · cs.CL · 2026-12-17', 960, 536, { size: 30, color: C.blue, align: 'center', alpha: aE * t2 });

  const t3 = ease(prog(t, l5 + 0.6, l5 + 1.1));
  seg(740, 584, 1180, 584, { color: 'rgba(255,255,255,0.22)', lw: 2, alpha: aE * t3 });
  text('论文解读 · 非官方 · 非结论 · 画面均为自绘 · 数字为作者自报', 960, 628, { size: 25, color: C.dim, align: 'center', alpha: aE * t3 });

  const t4 = ease(prog(t, l5 + 0.9, l5 + 1.5));
  text('链接在简介', 960, 690, { size: 34, color: C.yellow, align: 'center', weight: 700, alpha: aE * t4 });
  text('中文译版：xianlun.cn/abs/2612.28351v1', 960, 744, { size: 23, color: C.muted, align: 'center', alpha: aE * t4 });
}

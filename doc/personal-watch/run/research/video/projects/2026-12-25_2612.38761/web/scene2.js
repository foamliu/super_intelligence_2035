'use strict';
/* 场景 2 · AnaGlyph：把拓扑训进语言模型 */
function scene_s2(t) {
  const s = SC.s2;
  const l1 = L('l2_1').start, l2 = L('l2_2').start, l3 = L('l2_3').start, l4 = L('l2_4').start, l5 = L('l2_5').start;
  const aT = win(t, s.start + 0.05, s.start + 0.55, s.end - 0.3, s.end + 0.05);
  if (aT <= 0.001) return;

  text('AnaGlyph：给网表加一个 [TOPO] 记号，把拓扑训进 Qwen3-14B', 960, 156, { size: 38, color: C.ink, align: 'center', alpha: aT, weight: 700 });

  // flow
  const a1 = aT * ease(prog(t, l1 - 0.05, l1 + 0.5));
  panel(120, 250, 340, 130, { r: 20, alpha: a1, fill: '#0f1420', stroke: hexA(C.blue, 0.55), lw: 2 });
  text('SPICE 网表', 290, 296, { size: 30, color: C.blue, align: 'center', alpha: a1, weight: 700 });
  text('原生文本 + [TOPO]', 290, 344, { size: 23, color: C.muted, align: 'center', alpha: a1 });

  const a2 = aT * ease(prog(t, l2 - 0.05, l2 + 0.5));
  panel(560, 250, 470, 130, { r: 20, alpha: a2, fill: '#151022', stroke: hexA(C.purple, 0.6), lw: 2 });
  text('Qwen3-14B + LoRA', 795, 296, { size: 31, color: C.purple, align: 'center', alpha: a2, weight: 700 });
  text('[TOPO] 最终隐藏向量 → 电路级摘要', 795, 344, { size: 23, color: C.muted, align: 'center', alpha: a2 });
  arrow(470, 315, 550, 315, { color: C.dim, lw: 4, head: 14, alpha: a1 * a2 });

  const a3 = aT * ease(prog(t, l2 + 0.35, l2 + 0.95));
  panel(1130, 250, 300, 130, { r: 20, alpha: a3, fill: '#0f1a22', stroke: hexA(C.blue, 0.55), lw: 2 });
  text('拓扑头 z', 1280, 296, { size: 30, color: C.blue, align: 'center', alpha: a3, weight: 700 });
  text('连接关系比较', 1280, 344, { size: 23, color: C.muted, align: 'center', alpha: a3 });
  panel(1490, 250, 300, 130, { r: 20, alpha: a3, fill: '#0f1a16', stroke: hexA(C.green, 0.55), lw: 2 });
  text('对齐头 a', 1640, 296, { size: 30, color: C.green, align: 'center', alpha: a3, weight: 700 });
  text('网表 ↔ 设计文本', 1640, 344, { size: 23, color: C.muted, align: 'center', alpha: a3 });
  arrow(1035, 315, 1120, 315, { color: C.dim, lw: 4, head: 14, alpha: a2 * a3 });

  // three objectives
  const a4 = aT * ease(prog(t, l3 - 0.05, l3 + 0.5));
  const objs = [
    ['① 拓扑对比学习', '拉近拓扑保持视图 · 推远无关电路与拓扑破坏变体', C.blue],
    ['② 网表–文本对齐', '设计意图 / 解释 / 推导 ↔ 同一张网表的拓扑摘要', C.green],
    ['③ 只对回答算损失', '问答 / 纠错 / 网表生成，保留提示驱动的可控性', C.orange],
  ];
  objs.forEach((o, i) => {
    const a = a4 * ease(prog(t, l3 + i * 0.18, l3 + 0.45 + i * 0.18));
    const x = 120 + i * 580;
    panel(x, 440, 540, 128, { r: 20, alpha: a, fill: '#0f1420', stroke: hexA(o[2], 0.55), lw: 2 });
    text(o[0], x + 28, 486, { size: 29, color: o[2], alpha: a, weight: 700 });
    text(o[1], x + 28, 532, { size: 21, color: C.muted, alpha: a });
  });

  // Pos / Hard neg cards
  const a5 = aT * ease(prog(t, l4 - 0.05, l4 + 0.5));
  panel(150, 616, 760, 150, { r: 22, alpha: a5, fill: '#0f1a12', stroke: hexA(C.green, 0.55), lw: 2 });
  checkBadge(220, 690, 28, C.green, { alpha: a5 });
  text('拓扑保持正样本（每锚点 2 个）', 270, 666, { size: 29, color: C.green, alpha: a5, weight: 700 });
  text('改设备名 · 行序打乱 · 格式/方言重排', 270, 714, { size: 24, color: C.ink, alpha: a5 });

  const a6 = aT * ease(prog(t, l4 + 0.35, l4 + 0.95));
  panel(980, 616, 790, 150, { r: 22, alpha: a6, fill: '#1a1010', stroke: hexA(C.red, 0.55), lw: 2 });
  cross(1050, 690, 30, C.red, { alpha: a6 });
  text('困难负样本（每锚点 6 个）', 1100, 666, { size: 29, color: C.red, alpha: a6, weight: 700 });
  text('短接 · 开路 · 引脚反接 · 器件变异 → 文本像、拓扑坏', 1100, 714, { size: 24, color: C.ink, alpha: a6 });

  // hyperparams
  const a7 = aT * ease(prog(t, l5 - 0.05, l5 + 0.5));
  if (a7 > 0.001) {
    panel(150, 806, 1620, 96, { r: 20, alpha: a7, fill: '#101622', stroke: hexA(C.purple, 0.45), lw: 2 });
    text('2×H100 · bfloat16 · 8-bit AdamW · batch 32 · lr 2e-4 · LoRA r=32 α=64 dropout 0.05 · τ=0.07 · 硬负边距 m=0.05', 960, 854, { size: 24, color: C.ink, align: 'center', alpha: a7, weight: 600 });
  }
  text('示意 · 三任务共享同一个解码器骨干（据论文 Fig. 1 / Fig. 3 自绘）', 960, 976, { size: 20, color: C.dim, align: 'center', alpha: aT });
}

'use strict';
/* 场景 5 · 结论与边界 */
function scene_s5(t) {
  const s = SC.s5;
  const l1 = L('l5_1').start, l2 = L('l5_2').start, l3 = L('l5_3').start, l4 = L('l5_4').start;
  const aT = win(t, s.start + 0.05, s.start + 0.55, s.end - 0.3, s.end + 0.05);
  if (aT <= 0.001) return;

  text('结论：拓扑理解属于语言模型本身，不是外挂图编码器', 960, 156, { size: 37, color: C.ink, align: 'center', alpha: aT, weight: 700 });

  const a1 = aT * ease(prog(t, l1 - 0.05, l1 + 0.5));
  panel(150, 250, 1620, 120, { r: 22, alpha: a1, fill: '#0f1a12', stroke: hexA(C.green, 0.55), lw: 2 });
  checkBadge(220, 310, 30, C.green, { alpha: a1 });
  text('一个骨干同时做：拓扑比较 · 意图检索 · NetlistQA · 网表生成', 280, 310, { size: 31, color: C.green, alpha: a1, weight: 700 });

  const a2 = aT * ease(prog(t, l2 - 0.05, l2 + 0.5));
  panel(150, 410, 1620, 170, { r: 22, alpha: a2, fill: '#1a1010', stroke: hexA(C.orange, 0.5), lw: 2 });
  text('边界（作者承认）', 200, 460, { size: 30, color: C.orange, alpha: a2, weight: 700 });
  text('• 只验证 Qwen3-14B（两块 H100）+ 该模拟网表分布', 230, 512, { size: 25, color: C.ink, alpha: a2 });
  text('• 生成评测的 16 类电路均在训练数据中出现；跨方言/私有数据待验', 230, 556, { size: 25, color: C.ink, alpha: a2 });

  const a3 = aT * ease(prog(t, l3 - 0.05, l3 + 0.5));
  panel(150, 620, 1620, 170, { r: 22, alpha: a3, fill: '#0f1420', stroke: hexA(C.blue, 0.55), lw: 2 });
  text('对 BaiZe / ZhuLong 设计流与工具框架的可执行动作', 200, 670, { size: 30, color: C.blue, alpha: a3, weight: 700 });
  text('① 评测成对放「语义保持改写」与「拓扑/连通性破坏」两类样本', 230, 722, { size: 26, color: C.ink, alpha: a3 });
  text('② 问答用三视图可靠正确率（原图 / 打乱 / 匿名化），防名字捷径', 230, 766, { size: 26, color: C.ink, alpha: a3 });

  const a4 = aT * ease(prog(t, l4 - 0.05, l4 + 0.6));
  if (a4 > 0.001) {
    panel(360, 836, 1200, 88, { r: 20, alpha: a4, fill: '#14110c', stroke: hexA(C.yellow, 0.5), lw: 2 });
    text('先看评测是否对齐真实拓扑，再谈模型分数', 960, 882, { size: 31, color: C.yellow, align: 'center', alpha: a4, weight: 700 });
  }
  text('论文解读 · 非官方 · 非结论 · 作者自报数字，未复现 · arXiv:2612.38761v1', 960, 976, { size: 20, color: C.dim, align: 'center', alpha: aT });
}

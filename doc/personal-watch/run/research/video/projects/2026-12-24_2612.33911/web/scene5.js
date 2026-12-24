'use strict';
/* 场景 5 · 证明不是补丁认证 */
function scene_s5(t) {
  const s = SC.s5;
  const l1 = L('l5_1').start, l2 = L('l5_2').start, l3 = L('l5_3').start, l4 = L('l5_4').start;
  const aT = win(t, s.start + 0.05, s.start + 0.55, s.end + 2.0, s.end + 2.5);
  if (aT <= 0.001) return;

  text('结论：形式化契约能补盲区，但不是补丁认证', 960, 158, { size: 40, color: C.ink, align: 'center', alpha: aT, weight: 700 });

  const boxes = [
    ['① 能补盲区', '契约 + 反例回放 → 指出真实实现里该复现什么', C.green],
    ['② 模型 ≠ 补丁', '证明覆盖模型；修复模型与合并 PR 之间仍要人工核对', C.orange],
    ['③ 局限', '单工具框架 · 缺匹配测试基线 · 6 个反例只复现 3 个', C.red],
  ];
  boxes.forEach((b, i) => {
    const a = aT * ease(prog(t, l1 + i * 0.35, l1 + 0.8 + i * 0.35));
    const y = 240 + i * 180;
    panel(260, y, 1400, 140, { r: 22, alpha: a, fill: '#0f1420', stroke: hexA(b[2], 0.5), lw: 2 });
    text(b[0], 330, y + 50, { size: 32, color: b[2], alpha: a, weight: 800 });
    text(b[1], 330, y + 102, { size: 26, color: C.ink, alpha: a });
  });

  const aEnd = aT * ease(prog(t, l4 + 0.1, l4 + 0.7));
  if (aEnd > 0.001) {
    panel(360, 820, 1200, 108, { r: 24, alpha: aEnd, fill: '#0f1a12', stroke: hexA(C.green, 0.55), lw: 3 });
    text('做智能体工具链 → 把「形式化契约 + 反例回放」放进评测清单', 960, 874, { size: 30, color: C.green, align: 'center', alpha: aEnd, weight: 700 });
  }
  text('论文解读 · 非官方 · 非结论 · 作者自报，未复现', 960, 1000, { size: 19, color: C.dim, align: 'center', alpha: aT });
}

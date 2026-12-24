'use strict';
/* 场景 2 · KiroLean 五步流程 */
function scene_s2(t) {
  const s = SC.s2;
  const l1 = L('l2_1').start, l2 = L('l2_2').start, l3 = L('l2_3').start, l4 = L('l2_4').start;
  const aT = win(t, s.start + 0.05, s.start + 0.55, l4 + 2.0, s.end + 0.1);
  if (aT <= 0.001) return;

  text('KiroLean：把关键行为写成可执行的 Lean 模型', 960, 158, { size: 40, color: C.ink, align: 'center', alpha: aT, weight: 700 });

  const steps = [
    ['1', '恢复契约', '文档 / 不变量 / 调用方', C.orange],
    ['2', '建 Lean 模型', '源码映射 + 显式假设', C.purple],
    ['3', '差分检查', '同输入跑模型与 Python', C.blue],
    ['4', '证明 / 反驳', '证明通过 或 找反例', C.green],
    ['5', '反例回放', '未修改实现上复现', C.red],
  ];
  const y = 320, w = 300, h = 200, gap = 70, x0 = 95;
  steps.forEach((st, i) => {
    const a = aT * ease(prog(t, l2 + i * 0.22, l2 + 0.55 + i * 0.22));
    const x = x0 + i * (w + gap);
    panel(x, y, w, h, { r: 20, alpha: a, fill: '#0f1420', stroke: hexA(st[3], 0.55), lw: 3 });
    text(st[0], x + w / 2, y + 52, { size: 40, color: st[3], align: 'center', alpha: a, weight: 800 });
    text(st[1], x + w / 2, y + 112, { size: 30, color: C.ink, align: 'center', alpha: a, weight: 700 });
    text(st[2], x + w / 2, y + 158, { size: 21, color: C.muted, align: 'center', alpha: a });
    if (i < steps.length - 1) {
      const ax = x + w + 10, ay = y + h / 2;
      arrow(ax, ay, ax + gap - 20, ay, { color: C.dim, lw: 4, head: 14, alpha: a });
    }
  });

  const aB = win(t, l3 - 0.1, l3 + 0.4, l4 - 0.1, l4 + 0.35);
  if (aB > 0.001) {
    panel(250, 600, 1420, 130, { r: 22, alpha: aB, fill: '#0f1a22', stroke: hexA(C.blue, 0.5), lw: 2 });
    text('差分检查：同样的输入 → Lean 模型 vs. 真实 Python 实现', 960, 648, { size: 32, color: C.blue, align: 'center', alpha: aB, weight: 700 });
    text('不一致 → 修模型或测试驱动；一致 ≠ 已经证明细化关系', 960, 696, { size: 25, color: C.muted, align: 'center', alpha: aB });
  }
  const aC = win(t, l4 - 0.05, l4 + 0.5, s.end - 0.3, s.end + 0.05);
  if (aC > 0.001) {
    panel(250, 760, 1420, 120, { r: 22, alpha: aC, fill: '#0f1a12', stroke: hexA(C.green, 0.5), lw: 2 });
    text('证明成功 → 给出一类保证；证明失败 → 找反例，再到真实代码里复现', 960, 822, { size: 29, color: C.green, align: 'center', alpha: aC, weight: 700 });
  }
  const aN = aT * ease(prog(t, l1 + 0.6, l1 + 1.2));
  text('模型描述实现 · 模型性质形式化预期契约 · 公理审计只允许 propext / Classical.choice / Quot.sound', 960, 966, { size: 20, color: C.dim, align: 'center', alpha: aN });
}

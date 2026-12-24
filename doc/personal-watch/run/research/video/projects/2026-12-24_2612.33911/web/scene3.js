'use strict';
/* 场景 3 · 39 个目标 / 6 项发现 */
function scene_s3(t) {
  const s = SC.s3;
  const l1 = L('l3_1').start, l2 = L('l3_2').start, l3 = L('l3_3').start, l4 = L('l3_4').start;
  const aT = win(t, s.start + 0.05, s.start + 0.55, s.end - 0.3, s.end + 0.05);
  if (aT <= 0.001) return;

  text('在开源 KiroCrew 上：39 个目标契约，报告 6 项发现', 960, 158, { size: 40, color: C.ink, align: 'center', alpha: aT, weight: 700 });

  // big 39
  const a39 = aT * ease(prog(t, l1 - 0.05, l1 + 0.6));
  panel(130, 240, 520, 300, { r: 24, alpha: a39, fill: '#0f1420', stroke: hexA(C.blue, 0.5), lw: 3 });
  text('39', 390, 395, { size: 150, color: C.blue, align: 'center', alpha: a39, weight: 800 });
  text('目标契约', 390, 490, { size: 32, color: C.muted, align: 'center', alpha: a39, weight: 700 });

  const cores = [
    ['25 核心', '队列 · 许可 · 生命周期 · 只读命令分类', C.orange],
    ['14 补充', '记忆 · 上下文 · 对话历史（有作用域）', C.purple],
  ];
  cores.forEach((c, i) => {
    const a = aT * ease(prog(t, l2 + i * 0.3, l2 + 0.7 + i * 0.3));
    const y = 240 + i * 160;
    panel(720, y, 1050, 135, { r: 22, alpha: a, fill: '#0f1420', stroke: hexA(c[2], 0.45), lw: 2 });
    text(c[0], 770, y + 52, { size: 34, color: c[2], alpha: a, weight: 800 });
    text(c[1], 770, y + 98, { size: 26, color: C.ink, alpha: a });
  });

  // numbers row
  const stats = [
    ['4,500', '序列', C.blue],
    ['20,333', '次调用 · 无不一致', C.green],
    ['6,300', '输出比对', C.purple],
    ['3 / 6', '模型反例在实现中复现', C.yellow],
  ];
  stats.forEach((st, i) => {
    const a = aT * ease(prog(t, l3 + i * 0.28, l3 + 0.65 + i * 0.28));
    const x = 130 + i * 425;
    panel(x, 600, 385, 210, { r: 22, alpha: a, fill: '#0f1420', stroke: hexA(st[2], 0.45), lw: 2 });
    text(st[0], x + 192, 690, { size: 68, color: st[2], align: 'center', alpha: a, weight: 800 });
    text(st[1], x + 192, 764, { size: 23, color: C.muted, align: 'center', alpha: a });
  });

  const aB = aT * ease(prog(t, l4 + 0.1, l4 + 0.65));
  if (aB > 0.001) {
    panel(260, 852, 1400, 82, { r: 18, alpha: aB, fill: '#14110c', stroke: hexA(C.yellow, 0.5), lw: 2 });
    text('6 个模型反例 → 定向回放仅 3 个在未修改实现上复现；其余 3 个各试 5–10 次未复现', 960, 895, { size: 27, color: C.yellow, align: 'center', alpha: aB, weight: 600 });
  }
  text('注：Lean 4.28.0 · Kiro CLI v3 + Claude Opus 5.5 · 19 个模型（发布工件待完成）', 960, 976, { size: 20, color: C.dim, align: 'center', alpha: aT });
}

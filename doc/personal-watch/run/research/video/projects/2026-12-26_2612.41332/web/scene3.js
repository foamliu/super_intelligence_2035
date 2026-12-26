'use strict';
/* 场景 3 · 造题与双轨评分：专家复核 + 细项诊断 */
function scene_s3(t) {
  const s = SC.s3;
  const l1 = L('l3_1').start, l2 = L('l3_2').start, l3 = L('l3_3').start, l4 = L('l3_4').start;
  const aT = win(t, s.start + 0.05, s.start + 0.55, s.end - 0.3, s.end + 0.05);
  if (aT <= 0.001) return;

  text('造题：设计矩阵采样 + 专家防捷径 + 双轨验证', 960, 152, { size: 38, color: C.ink, align: 'center', alpha: aT, weight: 700 });

  const a1 = aT * ease(prog(t, l1 - 0.05, l1 + 0.5));
  panel(120, 228, 520, 180, { r: 22, alpha: a1, fill: '#0f1420', stroke: hexA(C.blue, 0.55), lw: 2 });
  text('设计矩阵采样', 160, 272, { size: 28, color: C.blue, alpha: a1, weight: 700 });
  const dims = ['领域', '语言', '格式', '操作', '输入'];
  dims.forEach((d, i) => {
    const a = a1 * ease(prog(t, l1 + 0.15 + i * 0.1, l1 + 0.4 + i * 0.1));
    chip(d, 160 + i * 92, 302, C.blue, { size: 22, alpha: a, padX: 14, padY: 8 });
  });
  text('避免多样性塌缩', 160, 376, { size: 22, color: C.muted, alpha: a1 });

  const a2 = aT * ease(prog(t, l2 - 0.05, l2 + 0.5));
  panel(700, 228, 520, 180, { r: 22, alpha: a2, fill: '#151022', stroke: hexA(C.purple, 0.55), lw: 2 });
  text('核心设计改动（防捷径）', 740, 272, { size: 28, color: C.purple, alpha: a2, weight: 700 });
  text('上游决策约束下游工作', 740, 320, { size: 23, color: C.ink, alpha: a2 });
  text('专家逐条改写简报，验证跨阶段耦合', 740, 362, { size: 22, color: C.muted, alpha: a2 });

  const a3 = aT * ease(prog(t, l3 - 0.05, l3 + 0.5));
  panel(1280, 228, 520, 180, { r: 22, alpha: a3, fill: '#0f1a12', stroke: hexA(C.green, 0.55), lw: 2 });
  text('10 位 CAD 专家 × 100 件产物', 1320, 272, { size: 27, color: C.green, alpha: a3, weight: 700 });
  text('双轨评分 vs 专家整体判断', 1320, 320, { size: 22, color: C.ink, alpha: a3 });
  text('Pearson r = 0.74', 1320, 370, { size: 34, color: C.green, alpha: a3, weight: 800 });

  // fine-grained pass rate bars
  const a4 = aT * ease(prog(t, l4 - 0.05, l4 + 0.55));
  text('细项诊断：功能单元通过率（%）', 170, 470, { size: 29, color: C.ink, alpha: a4, weight: 700 });
  const bars = [
    ['几何与布局', 80.7, C.green],
    ['装配与连接', 59.7, C.orange],
    ['项目文件与导出', 55.3, C.orange],
    ['制造与维护要求', 50.3, C.red],
  ];
  bars.forEach((b, i) => {
    const a = a4 * ease(prog(t, l4 + 0.15 + i * 0.16, l4 + 0.45 + i * 0.16));
    const y = 520 + i * 86;
    text(b[0], 180, y + 20, { size: 25, color: C.ink, alpha: a, weight: 600 });
    const x0 = 560, maxW = 900;
    panel(x0, y - 4, maxW, 42, { r: 12, alpha: a * 0.5, fill: '#0f1420', stroke: 'rgba(255,255,255,0.08)', lw: 1 });
    const w = maxW * (b[1] / 100) * a;
    panel(x0, y - 4, Math.max(w, 12), 42, { r: 12, alpha: a, fill: hexA(b[2], 0.35), stroke: hexA(b[2], 0.9), lw: 2 });
    text(`${b[1]}%`, x0 + Math.max(w, 12) + 14, y + 18, { size: 26, color: b[2], alpha: a, weight: 800 });
  });

  const a5 = aT * ease(prog(t, l4 + 0.4, l4 + 1.0));
  if (a5 > 0.001) {
    panel(240, 884, 1440, 72, { r: 18, alpha: a5, fill: '#14110c', stroke: hexA(C.yellow, 0.5), lw: 2 });
    text('看起来像样 ≠ 功能约束过关：越到装配 / 项目 / 制造要求，掉分越明显', 960, 920, { size: 27, color: C.yellow, align: 'center', alpha: a5, weight: 700 });
  }
  text('据论文 §4 造题流程与 §5 细项分析自绘 · 作者自报，未复现', 960, 978, { size: 20, color: C.dim, align: 'center', alpha: aT });
}

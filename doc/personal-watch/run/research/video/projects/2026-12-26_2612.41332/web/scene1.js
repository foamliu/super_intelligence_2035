'use strict';
/* 场景 1 · 难题：AI 能交一套能开工的 CAD 设计吗 */
function scene_s1(t) {
  const s = SC.s1;
  const l1 = L('l1_1').start, l2 = L('l1_2').start, l3 = L('l1_3').start, l4 = L('l1_4').start;
  const aT = win(t, s.start + 0.05, s.start + 0.55, s.end - 0.3, s.end + 0.05);
  if (aT <= 0.001) return;

  text('让 AI 交一套能直接开工的工程图纸，最强行不行？', 960, 150, { size: 39, color: C.ink, align: 'center', alpha: aT, weight: 700 });
  text('CADFlow · 130 个专业 CAD 作业 × 5 大领域（arXiv:2612.41332）', 960, 205, { size: 25, color: C.muted, align: 'center', alpha: aT });

  const a1 = aT * ease(prog(t, l1 - 0.05, l1 + 0.55));
  const domains = ['机械与产品', '建筑与室内', '土木基础设施', '电路与 PCB', '厂站与设施布局'];
  let cx = 150;
  domains.forEach((d, i) => {
    const a = a1 * ease(prog(t, l1 + 0.05 + i * 0.12, l1 + 0.35 + i * 0.12));
    const w = chip(d, cx, 252, i === 3 ? C.orange : C.blue, { size: 24, alpha: a, padX: 20 });
    cx += w + 16;
  });

  const a2 = aT * ease(prog(t, l2 - 0.05, l2 + 0.55));
  panel(120, 356, 860, 290, { r: 22, alpha: a2, fill: '#0f1420', stroke: hexA(C.blue, 0.5), lw: 2 });
  text('每题的输入（异构材料）', 160, 404, { size: 29, color: C.blue, alpha: a2, weight: 700 });
  const inputs = ['工程简报（detailed engineering brief）', '图纸 / 规格说明（drawings, specifications）', '现有原生 CAD 项目（FreeCAD / KiCad）', '多阶段：创建 → 编辑 → 装配 → 交付'];
  inputs.forEach((ln, i) => {
    const a = a2 * ease(prog(t, l2 + 0.15 + i * 0.14, l2 + 0.45 + i * 0.14));
    dot(178, 464 + i * 46, 5, C.blue, { alpha: a });
    text(ln, 202, 464 + i * 46, { size: 24, color: C.ink, alpha: a });
  });

  const a3 = aT * ease(prog(t, l3 - 0.05, l3 + 0.55));
  panel(1040, 356, 760, 290, { r: 22, alpha: a3, fill: '#0f1a12', stroke: hexA(C.green, 0.55), lw: 2 });
  text('要交的产物', 1080, 404, { size: 29, color: C.green, alpha: a3, weight: 700 });
  text('原生 CAD 项目 + 导出文件', 1080, 466, { size: 30, color: C.ink, alpha: a3, weight: 700 });
  text('可制造 / 可装配 / 有正确尺寸与约束', 1080, 516, { size: 24, color: C.muted, alpha: a3 });
  text('不是单个孤立零件，而是完整设计交付', 1080, 566, { size: 24, color: C.green, alpha: a3 });

  const a4 = aT * ease(prog(t, l4 - 0.05, l4 + 0.55));
  if (a4 > 0.001) {
    panel(200, 696, 1520, 150, { r: 22, alpha: a4, fill: '#101622', stroke: hexA(C.purple, 0.55), lw: 2 });
    text('专业工作流 ≠ 孤立操作', 260, 748, { size: 32, color: C.purple, alpha: a4, weight: 700 });
    text('要求上游决策约束下游：在真实 CAD 环境里协调多步操作，交付一致的设计。', 260, 800, { size: 27, color: C.ink, alpha: a4 });
  }
  text('据论文摘要/§1 自绘 · 作者自报数字，未复现 · 论文解读（非官方）', 960, 976, { size: 20, color: C.dim, align: 'center', alpha: aT });
}

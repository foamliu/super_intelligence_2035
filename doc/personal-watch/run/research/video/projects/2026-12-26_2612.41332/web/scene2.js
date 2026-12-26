'use strict';
/* 场景 2 · CADFlow：原生工具里的多阶段工作流 */
function scene_s2(t) {
  const s = SC.s2;
  const l1 = L('l2_1').start, l2 = L('l2_2').start, l3 = L('l2_3').start, l4 = L('l2_4').start, l5 = L('l2_5').start;
  const aT = win(t, s.start + 0.05, s.start + 0.55, s.end - 0.3, s.end + 0.05);
  if (aT <= 0.001) return;

  text('评测怎么跑：原生工具 + 多阶段 + 双轨判分', 960, 152, { size: 38, color: C.ink, align: 'center', alpha: aT, weight: 700 });

  const a1 = aT * ease(prog(t, l1 - 0.05, l1 + 0.5));
  panel(120, 232, 400, 132, { r: 20, alpha: a1, fill: '#0f1420', stroke: hexA(C.blue, 0.55), lw: 2 });
  text('工程简报 + 材料', 320, 280, { size: 29, color: C.blue, align: 'center', alpha: a1, weight: 700 });
  text('图纸 / 规格 / 原生项目', 320, 328, { size: 22, color: C.muted, align: 'center', alpha: a1 });

  const a2 = aT * ease(prog(t, l2 - 0.05, l2 + 0.5));
  panel(620, 232, 680, 132, { r: 20, alpha: a2, fill: '#151022', stroke: hexA(C.purple, 0.6), lw: 2 });
  text('FreeCAD / KiCad（原生 CAD 环境）', 960, 278, { size: 30, color: C.purple, align: 'center', alpha: a2, weight: 700 });
  text('MCP 工具调用 + Python 代码执行', 960, 326, { size: 23, color: C.muted, align: 'center', alpha: a2 });
  arrow(530, 298, 610, 298, { color: C.dim, lw: 4, head: 14, alpha: a1 * a2 });

  const a3 = aT * ease(prog(t, l2 + 0.35, l2 + 0.95));
  panel(1400, 232, 400, 132, { r: 20, alpha: a3, fill: '#0f1a12', stroke: hexA(C.green, 0.55), lw: 2 });
  text('交付原生设计', 1600, 280, { size: 29, color: C.green, align: 'center', alpha: a3, weight: 700 });
  text('创建 / 编辑 / 装配', 1600, 326, { size: 22, color: C.muted, align: 'center', alpha: a3 });
  arrow(1310, 298, 1390, 298, { color: C.dim, lw: 4, head: 14, alpha: a2 * a3 });

  const a4 = aT * ease(prog(t, l3 - 0.05, l3 + 0.5));
  panel(120, 422, 1680, 140, { r: 22, alpha: a4, fill: '#101622', stroke: hexA(C.yellow, 0.45), lw: 2 });
  text('双轨评分：程序化检查（明确约束）+ 独立智能体检查（judge agent）', 180, 470, { size: 29, color: C.yellow, alpha: a4, weight: 700 });
  text('每题配专家审核过的检查清单；每项约束可编程验证，其余由独立 judge 按清单打分', 180, 520, { size: 23, color: C.ink, alpha: a4 });

  const a5 = aT * ease(prog(t, l3 + 0.35, l3 + 0.95));
  const cats = [
    ['功能正确 Func.', '功能单元按合取打分', C.blue],
    ['工程质量 Eng.', '0–3 级加权平均', C.green],
    ['视觉质量 Vis.', '0–3 级加权平均', C.orange],
  ];
  cats.forEach((c, i) => {
    const a = a5 * ease(prog(t, l3 + 0.4 + i * 0.16, l3 + 0.7 + i * 0.16));
    const x = 120 + i * 580;
    panel(x, 610, 540, 118, { r: 20, alpha: a, fill: '#0f1420', stroke: hexA(c[2], 0.55), lw: 2 });
    text(c[0], x + 28, 654, { size: 28, color: c[2], alpha: a, weight: 700 });
    text(c[1], x + 28, 698, { size: 22, color: C.muted, alpha: a });
  });

  const a6 = aT * ease(prog(t, l4 - 0.05, l4 + 0.5));
  if (a6 > 0.001) {
    panel(120, 774, 920, 112, { r: 20, alpha: a6, fill: '#1a1010', stroke: hexA(C.red, 0.55), lw: 2 });
    cross(190, 830, 30, C.red, { alpha: a6 });
    text('关键项不通过 ⇒ 该类别分数直接封顶 60', 240, 812, { size: 27, color: C.red, alpha: a6, weight: 700 });
    text('missing a critical constraint caps category score', 240, 854, { size: 21, color: C.muted, alpha: a6 });
  }
  const a7 = aT * ease(prog(t, l5 - 0.05, l5 + 0.5));
  if (a7 > 0.001) {
    panel(1080, 774, 720, 112, { r: 20, alpha: a7, fill: '#0f1a16', stroke: hexA(C.green, 0.55), lw: 2 });
    checkBadge(1140, 830, 28, C.green, { alpha: a7 });
    text('再合成总分（0–100）', 1190, 812, { size: 27, color: C.green, alpha: a7, weight: 700 });
    text('功能完成 × 设计质量，逐题平均', 1190, 854, { size: 21, color: C.muted, alpha: a7 });
  }
  text('示意 · 据论文 §3 方法自绘（非原图）· 作者自报，未复现', 960, 976, { size: 20, color: C.dim, align: 'center', alpha: aT });
}

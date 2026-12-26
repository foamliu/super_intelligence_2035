'use strict';
/* 场景 5 · 结论与边界：长程一致才是瓶颈 */
function scene_s5(t) {
  const s = SC.s5;
  const l1 = L('l5_1').start, l2 = L('l5_2').start, l3 = L('l5_3').start, l4 = L('l5_4').start;
  const aT = win(t, s.start + 0.05, s.start + 0.55, s.end - 0.3, s.end + 0.05);
  if (aT <= 0.001) return;

  text('结论：能画出像样几何，但长程一致 + 功能约束才是瓶颈', 960, 152, { size: 35, color: C.ink, align: 'center', alpha: aT, weight: 700 });

  const a1 = aT * ease(prog(t, l1 - 0.05, l1 + 0.5));
  panel(150, 240, 1620, 120, { r: 22, alpha: a1, fill: '#0f1a12', stroke: hexA(C.green, 0.55), lw: 2 });
  checkBadge(220, 300, 30, C.green, { alpha: a1 });
  text('模型常能构造看起来专业的基本几何体', 280, 300, { size: 30, color: C.green, alpha: a1, weight: 700 });

  const a2 = aT * ease(prog(t, l2 - 0.05, l2 + 0.5));
  panel(150, 388, 1620, 150, { r: 22, alpha: a2, fill: '#1a1010', stroke: hexA(C.orange, 0.5), lw: 2 });
  text('难点：长程工作流中保持连贯，满足装配与制造要求', 200, 434, { size: 29, color: C.orange, alpha: a2, weight: 700 });
  text('• 细项：装配与连接 59.7% · 项目文件与导出 55.3% · 制造与维护 50.3%', 230, 482, { size: 24, color: C.ink, alpha: a2 });
  text('• 给中间原生项目能改善后续完成 → 瓶颈在长程连续性（workflow continuation）', 230, 520, { size: 24, color: C.ink, alpha: a2 });

  const a3 = aT * ease(prog(t, l3 - 0.05, l3 + 0.5));
  panel(150, 566, 1620, 190, { r: 22, alpha: a3, fill: '#0f1420', stroke: hexA(C.blue, 0.55), lw: 2 });
  text('对 BaiZe / ZhuLong 设计流与工具框架的可执行动作', 200, 614, { size: 30, color: C.blue, alpha: a3, weight: 700 });
  text('① 评测跑原生工具（FreeCAD / KiCad），用 MCP + 代码执行而非截图点击', 230, 668, { size: 25, color: C.ink, alpha: a3 });
  text('② 程序化检查 + 独立 judge 双轨，功能/工程/视觉分项报，关键项设 60 分封顶', 230, 712, { size: 25, color: C.ink, alpha: a3 });
  text('③ 轮数 / tokens / 工具调用一起记账，识别「高消耗低得分」的无效长轨迹', 230, 752, { size: 25, color: C.ink, alpha: a3 });

  const a4 = aT * ease(prog(t, l4 - 0.05, l4 + 0.55));
  if (a4 > 0.001) {
    panel(200, 786, 1520, 130, { r: 20, alpha: a4, fill: '#14110c', stroke: hexA(C.yellow, 0.5), lw: 2 });
    text('边界（作者自述 + 我们的观察）', 250, 830, { size: 27, color: C.yellow, alpha: a4, weight: 700 });
    text('作者自报、未复现；GPT-6 Astra 作 judge agent，存在自我偏好风险；预印本（2612.41332v1）。', 250, 876, { size: 23, color: C.ink, alpha: a4 });
  }
  text('论文解读 · 非官方 · 非结论 · 作者自报数字，未复现 · arXiv:2612.41332v1', 960, 976, { size: 20, color: C.dim, align: 'center', alpha: aT });
}

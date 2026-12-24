'use strict';
/* 场景 1 · AI 工具框架也会藏 bug */
function scene_s1(t) {
  const s = SC.s1;
  const l1 = L('l1_1').start, l2 = L('l1_2').start, l3 = L('l1_3').start, l4 = L('l1_4').start;
  const aT = win(t, s.start + 0.05, s.start + 0.55, s.end - 0.3, s.end + 0.05);
  if (aT <= 0.001) return;

  text('一个会写代码的 AI 智能体，背后有一套工具框架', 960, 158, { size: 38, color: C.ink, align: 'center', alpha: aT, weight: 700 });
  text('agent harness · 组装上下文 / 维护记忆 / 协调工具与并发任务', 960, 212, { size: 26, color: C.muted, align: 'center', alpha: aT });

  const cards = [
    ['独占更新', 'conversation updates', C.blue],
    ['拒绝过期写入', 'stale workers', C.orange],
    ['取消后阻止派发', 'cancellation', C.purple],
    ['只读审批健全', 'read-only approval', C.green],
  ];
  cards.forEach((c, i) => {
    const a = aT * ease(prog(t, l2 + i * 0.22, l2 + 0.55 + i * 0.22));
    const x = 170 + (i % 2) * 810, y = 280 + Math.floor(i / 2) * 170;
    panel(x, y, 760, 130, { r: 20, alpha: a, fill: '#0f1420', stroke: hexA(c[2], 0.45), lw: 2 });
    dot(x + 42, y + 65, 11, c[2], { alpha: a, glow: 14 });
    text(c[0], x + 74, y + 46, { size: 32, color: c[2], alpha: a, weight: 700 });
    text(c[1], x + 74, y + 90, { size: 22, color: C.muted, alpha: a });
  });

  const aE = win(t, l3 - 0.05, l3 + 0.45, l4 - 0.25, l4 + 0.05);
  if (aE > 0.001) {
    panel(260, 630, 1400, 150, { r: 22, alpha: aE, fill: '#14110c', stroke: hexA(C.yellow, 0.5), lw: 2 });
    text('事件顺序 × 参数组合 → 权限失效 / 旧任务乱写', 960, 682, { size: 34, color: C.yellow, align: 'center', alpha: aE, weight: 700 });
    text('这类边界情况，普通单元测试经常漏掉', 960, 736, { size: 28, color: C.ink, align: 'center', alpha: aE });
  }
  const aF = ease(prog(t, l4 + 0.2, l4 + 0.7));
  if (aF > 0.001) chip('示意 · 工具框架契约（agent harness contracts）', 630, 826, C.muted, { size: 26, alpha: aF });
}

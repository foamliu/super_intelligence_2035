'use strict';
/* 场景 4 · C2 省略通知低估 */
function scene_s4(t) {
  const s = SC.s4;
  const l1 = L('l4_1').start, l2 = L('l4_2').start, l3 = L('l4_3').start, l4 = L('l4_4').start;
  const aT = win(t, s.start + 0.05, s.start + 0.55, s.end - 0.3, s.end + 0.05);
  if (aT <= 0.001) return;

  text('一个具体发现：省略通知漏算了 231 个字符', 960, 158, { size: 40, color: C.ink, align: 'center', alpha: aT, weight: 700 });

  // input bar
  const a1 = aT * ease(prog(t, l1 - 0.05, l1 + 0.6));
  text('输入', 160, 292, { size: 28, color: C.muted, alpha: a1, weight: 700 });
  panel(260, 262, 1500, 60, { r: 14, alpha: a1, fill: hexA(C.blue, 0.18), stroke: hexA(C.blue, 0.55), lw: 2 });
  text('101,355 字符', 1740, 292, { size: 28, color: C.blue, align: 'right', alpha: a1, weight: 800 });

  const a2 = aT * ease(prog(t, l2 - 0.05, l2 + 0.6));
  text('允许量', 160, 392, { size: 28, color: C.muted, alpha: a2, weight: 700 });
  panel(260, 362, 1426, 60, { r: 14, alpha: a2, fill: hexA(C.orange, 0.16), stroke: hexA(C.orange, 0.55), lw: 2 });
  text('96,410 字符', 1680, 392, { size: 28, color: C.orange, align: 'right', alpha: a2, weight: 800 });

  // kept + notice bar
  const a3 = aT * ease(prog(t, l2 + 0.5, l2 + 1.2));
  text('结果', 160, 492, { size: 28, color: C.muted, alpha: a3, weight: 700 });
  panel(260, 462, 1350, 60, { r: 14, alpha: a3, fill: hexA(C.green, 0.18), stroke: hexA(C.green, 0.55), lw: 2 });
  text('保留 96,179', 940, 492, { size: 27, color: C.green, align: 'center', alpha: a3, weight: 800 });
  panel(1612, 462, 148, 60, { r: 14, alpha: a3, fill: hexA(C.yellow, 0.20), stroke: hexA(C.yellow, 0.6), lw: 2 });
  text('通知 231', 1686, 492, { size: 22, color: C.yellow, align: 'center', alpha: a3, weight: 800 });

  // removed vs reported
  const a4 = aT * ease(prog(t, l3 - 0.05, l3 + 0.6));
  panel(260, 590, 1400, 230, { r: 22, alpha: a4, fill: '#14110c', stroke: hexA(C.yellow, 0.5), lw: 2 });
  text('实际移除', 330, 652, { size: 30, color: C.muted, alpha: a4, weight: 600 });
  text('5,176', 860, 652, { size: 56, color: C.red, alpha: a4, weight: 800 });
  text('只报告', 1050, 652, { size: 30, color: C.muted, alpha: a4, weight: 600 });
  text('4,945', 1450, 652, { size: 56, color: C.green, alpha: a4, weight: 800 });
  text('低估 231 字符 = 通知本身没有被计入被移除文本', 960, 752, { size: 30, color: C.yellow, align: 'center', alpha: a4, weight: 700 });

  const a5 = aT * ease(prog(t, l4 + 0.15, l4 + 0.7));
  if (a5 > 0.001) {
    panel(360, 856, 1200, 86, { r: 20, alpha: a5, fill: '#0f1a22', stroke: hexA(C.blue, 0.5), lw: 2 });
    text('暴露：字符预算记账错误（ContextBuilder · CTX-C2-F1）', 960, 902, { size: 28, color: C.blue, align: 'center', alpha: a5, weight: 700 });
  }
  text('作者自报，未复现 · 修复模型证明不等于生产补丁验证', 960, 978, { size: 20, color: C.dim, align: 'center', alpha: aT });
}

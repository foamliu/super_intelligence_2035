'use strict';
/* 场景 1 · 网表：文本没变，电路已经错了 */
function scene_s1(t) {
  const s = SC.s1;
  const l1 = L('l1_1').start, l2 = L('l1_2').start, l3 = L('l1_3').start, l4 = L('l1_4').start;
  const aT = win(t, s.start + 0.05, s.start + 0.55, s.end - 0.3, s.end + 0.05);
  if (aT <= 0.001) return;

  text('同一张电路：改个名就认不出，改错连线却当成老熟人', 960, 158, { size: 38, color: C.ink, align: 'center', alpha: aT, weight: 700 });
  text('模拟电路网表（SPICE netlist）· 文本 vs 拓扑', 960, 212, { size: 26, color: C.muted, align: 'center', alpha: aT });

  const a1 = aT * ease(prog(t, l1 - 0.05, l1 + 0.55));
  panel(150, 280, 700, 290, { r: 22, alpha: a1, fill: '#0f1420', stroke: hexA(C.blue, 0.5), lw: 2 });
  text('原生网表（文本）', 190, 326, { size: 28, color: C.blue, alpha: a1, weight: 700 });
  const lines = ['M1 d g vdd vdd nmos W=2u L=1u', 'M2 out gnd d gnd nmos W=4u L=1u', 'R1 vdd out 10k', 'C1 out gnd 1p', '.subckt amp in out gnd vdd', '.ends amp'];
  lines.forEach((ln, i) => {
    const a = a1 * ease(prog(t, l1 + 0.15 + i * 0.12, l1 + 0.45 + i * 0.12));
    text(ln, 190, 386 + i * 38, { size: 24, color: i === 2 ? C.orange : C.ink, alpha: a, font: '"DejaVu Sans Mono","Liberation Mono",monospace' });
  });

  const a2 = aT * ease(prog(t, l2 - 0.05, l2 + 0.55));
  panel(920, 280, 850, 130, { r: 22, alpha: a2, fill: '#0f1a12', stroke: hexA(C.green, 0.55), lw: 2 });
  checkBadge(990, 345, 32, C.green, { alpha: a2 });
  text('无害改写：改设备名 / 换行 / 换格式', 1050, 328, { size: 30, color: C.green, alpha: a2, weight: 700 });
  text('文本大变 · 拓扑不变 → 应该判为同一张电路', 1050, 376, { size: 25, color: C.ink, alpha: a2 });

  const a3 = aT * ease(prog(t, l2 + 0.35, l2 + 0.95));
  panel(920, 440, 850, 130, { r: 22, alpha: a3, fill: '#1a1010', stroke: hexA(C.red, 0.55), lw: 2 });
  cross(990, 505, 34, C.red, { alpha: a3 });
  text('局部破坏：短接 / 开路 / 引脚反接 / 器件变异', 1050, 488, { size: 30, color: C.red, alpha: a3, weight: 700 });
  text('文本几乎没变 · 拓扑已破坏 → 功能错误', 1050, 536, { size: 25, color: C.ink, alpha: a3 });

  const a4 = aT * ease(prog(t, l3 - 0.05, l3 + 0.5));
  if (a4 > 0.001) {
    panel(150, 630, 1620, 120, { r: 22, alpha: a4, fill: '#14110c', stroke: hexA(C.yellow, 0.5), lw: 2 });
    text('语言模型的视角：网表首先是一串 token；电路含义 = 连接关系 + 器件角色', 960, 690, { size: 31, color: C.yellow, align: 'center', alpha: a4, weight: 700 });
  }

  const a5 = aT * ease(prog(t, l4 + 0.1, l4 + 0.65));
  if (a5 > 0.001) {
    panel(260, 800, 1400, 100, { r: 20, alpha: a5, fill: '#1a1010', stroke: hexA(C.red, 0.45), lw: 2 });
    text('只看文本相似度 ⇒ 把改名当新电路、把致命改错当相似电路', 960, 852, { size: 32, color: C.red, align: 'center', alpha: a5, weight: 700 });
  }
  text('示意 · 模拟电路 SPICE 网表（非原图）', 960, 976, { size: 20, color: C.dim, align: 'center', alpha: aT });
}

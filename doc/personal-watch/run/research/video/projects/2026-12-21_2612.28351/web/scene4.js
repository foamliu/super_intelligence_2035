'use strict';
/* 场景 4 · 词典分词：72k 词表构成 + 动态规划最短切分 */

function scene_s4(t) {
  const s = SC.s4;
  const l1 = L('l4_1').start, l2 = L('l4_2').start, l3 = L('l4_3').start, l4 = L('l4_4').start, l5 = L('l4_5').start;
  const aA = win(t, s.start + 0.05, s.start + 0.55, l3 - 0.25, l3 + 0.05);
  if (aA > 0.001) drawVocab(t, aA, l1, l2);
  const aB = ease(prog(t, l3 - 0.15, l3 + 0.35));
  if (aB > 0.001) drawDP(t, aB, l3, l4, l5);
}

function drawVocab(t, a, l1, l2) {
  text('ZH-LexDP 的 72,000 词表怎么拼出来？', 960, 146, { size: 38, weight: 700, align: 'center', alpha: a });
  const aSeed = a * ease(prog(t, l1 + 0.2, l1 + 0.8));
  text('① 语言学资源打底：标准汉字表 + 现代汉语常用词表', 960, 206, { size: 26, color: C.green, align: 'center', alpha: aSeed });

  const total = 72000;
  const segs = [
    { n: '58,360', label: '种子词条', sub: '标准汉字 + 常用词', c: C.green, frac: 58360 / total, start: l1 + 0.4 },
    { n: '13,384', label: '高频合并片段', sub: '30,720 篇中文文档学出来', c: C.blue, frac: 13384 / total, start: l2 - 0.1 },
    { n: '256 字节', label: '字节兜底', sub: '任何输入都能编码', c: C.orange, frac: 256 / total, start: l2 + 1.6 },
  ];
  const x0 = 200, wTot = 1520, y0 = 286, h = 92;
  let x = x0;
  segs.forEach((sg, i) => {
    const ia = a * ease(prog(t, sg.start, sg.start + 0.7));
    const ww = Math.max(i === 2 ? 22 : 40, wTot * sg.frac);
    if (ia > 0.001) {
      panel(x, y0, ww, h, { r: 14, alpha: ia, fill: hexA(sg.c, 0.22), stroke: hexA(sg.c, 0.8), lw: 3 });
      if (ww > 120) text(sg.n, x + ww / 2, y0 + h / 2, { size: 34, color: sg.c, align: 'center', alpha: ia, weight: 800 });
    }
    x += ww;
  });

  segs.forEach((sg, i) => {
    const ia = a * ease(prog(t, sg.start + 0.25, sg.start + 0.85));
    if (ia <= 0.001) return;
    const cx = 180 + i * 530;
    panel(cx, 452, 480, 236, { r: 22, alpha: ia, fill: '#0f1420', stroke: hexA(sg.c, 0.45), lw: 2.5 });
    text(sg.n, cx + 40, 530, { size: 48, color: sg.c, alpha: ia, weight: 800 });
    text(sg.label, cx + 40, 600, { size: 30, color: C.ink, alpha: ia, weight: 700 });
    text(sg.sub, cx + 40, 648, { size: 22, color: C.muted, alpha: ia });
  });

  const aSum = a * ease(prog(t, l2 + 2.6, l2 + 3.2));
  panel(460, 748, 1000, 96, { r: 20, alpha: aSum, fill: '#101822', stroke: hexA(C.yellow, 0.45), lw: 2 });
  text('58,360 + 13,384 + 256 = 72,000', 960, 796, { size: 40, color: C.yellow, align: 'center', alpha: aSum, weight: 800 });
  text('词表大小与英文 BPE 完全一致', 960, 878, { size: 24, color: C.muted, align: 'center', alpha: aSum });
}

function drawDP(t, aB, l3, l4, l5) {
  text('不贪心：用动态规划，把整篇切成最少 token', 960, 146, { size: 38, weight: 700, align: 'center', alpha: aB });
  const a1 = aB * ease(prog(t, l3 + 0.3, l3 + 0.9));
  text('例子：「更多元化」（论文 §3.2）', 960, 206, { size: 28, color: C.muted, align: 'center', alpha: a1 });

  /* Row 1: 贪心 */
  const aG = aB * ease(prog(t, l4 - 0.1, l4 + 0.5));
  panel(180, 270, 1560, 190, { r: 24, alpha: aG, fill: '#0f1420', stroke: hexA(C.red, 0.35) });
  text('贪心最长匹配', 230, 344, { size: 30, color: C.red, weight: 700, alpha: aG });
  const gToks = ['更多', '元', '化'];
  gToks.forEach((tk, i) => {
    const ia = aG * ease(prog(t, l4 + 0.1 + i * 0.25, l4 + 0.5 + i * 0.25));
    panel(560 + i * 220, 312, 190, 96, { r: 16, alpha: ia, fill: '#1c1214', stroke: hexA(C.red, 0.6), lw: 2 });
    text(tk, 655 + i * 220, 362, { size: 44, color: C.ink, align: 'center', alpha: ia, weight: 700 });
  });
  const aG3 = aG * ease(prog(t, l4 + 1.1, l4 + 1.6));
  cross(1420, 360, 46, C.red, { alpha: aG3, lw: 7 });
  text('3 个 token', 1500, 362, { size: 30, color: C.red, alpha: aG3, weight: 700 });
  text('更长的「更多」先被拿走，后面只剩单字', 230, 430, { size: 23, color: C.muted, alpha: aG3 });

  /* Row 2: DP */
  const aD = aB * ease(prog(t, l4 + 1.5, l4 + 2.1));
  panel(180, 510, 1560, 190, { r: 24, alpha: aD, fill: '#0f1a12', stroke: hexA(C.green, 0.55), lw: 3 });
  text('动态规划', 230, 584, { size: 30, color: C.green, weight: 700, alpha: aD });
  const dToks = ['更', '多元化'];
  dToks.forEach((tk, i) => {
    const ia = aD * ease(prog(t, l4 + 1.7 + i * 0.3, l4 + 2.1 + i * 0.3));
    panel(560 + i * 320, 552, i === 0 ? 190 : 300, 96, { r: 16, alpha: ia, fill: '#12241a', stroke: hexA(C.green, 0.7), lw: 3 });
    text(tk, 655 + i * 320 + (i === 0 ? 0 : 50), 602, { size: 44, color: C.ink, align: 'center', alpha: ia, weight: 700 });
  });
  const aD2 = aD * ease(prog(t, l4 + 2.5, l4 + 3.0));
  check(1420, 600, 48, C.green, { alpha: aD2, lw: 7 });
  text('2 个 token', 1500, 602, { size: 30, color: C.green, alpha: aD2, weight: 700 });
  text('整句一起看：少 1 个 token', 230, 670, { size: 23, color: C.muted, alpha: aD2 });

  const aSave = aB * ease(prog(t, l5 + 0.1, l5 + 0.6));
  chip('少一块 = 省一步', 800, 742, C.yellow, { size: 32, alpha: aSave });

  const aF = aB * ease(prog(t, l3 + 1.4, l3 + 2.0));
  panel(200, 850, 1520, 92, { r: 18, alpha: aF, fill: '#101622', stroke: C.panelEdge });
  text('D_i = min( 1 + D_j ,  bytes_i + D_{i+1} )', 760, 896, { size: 32, color: C.ink, align: 'center', alpha: aF, font: FMATH, italic: true });
  text('从后往前 DP：每篇文档求全局最少 token', 1280, 896, { size: 24, color: C.muted, align: 'center', alpha: aF });
}

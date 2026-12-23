'use strict';
/* 场景 2 · 配对实验：6.06M 对文档 · 752M 三模型 · 全部固定 */

function scene_s2(t) {
  const s = SC.s2;
  const l1 = L('l2_1').start, l2 = L('l2_2').start, l3 = L('l2_3').start, l4 = L('l2_4').start;
  const aA = win(t, s.start + 0.05, s.start + 0.55, l3 - 0.25, l3 + 0.05);
  if (aA > 0.001) drawPairs(t, aA, l1, l2);
  const aB = win(t, l3 - 0.15, l3 + 0.30, l4 - 0.25, l4 + 0.05);
  if (aB > 0.001) drawModels(t, aB, l3);
  const aC = ease(prog(t, l4 - 0.10, l4 + 0.45));
  if (aC > 0.001) drawFixed(t, aC, l4);
}

function drawPairs(t, a, l1, l2) {
  text('配对语料：同一批文档，两种语言', 960, 146, { size: 36, weight: 700, align: 'center', alpha: a });
  const aSrc = a * ease(prog(t, l1 + 0.2, l1 + 0.8));
  text('FineTranslations · 30 shards · 6,084,834 对 → 剔除 22,608 对不完整翻译', 960, 198, { size: 24, color: C.muted, align: 'center', alpha: aSrc });

  /* 左：中文原文 */
  const aL = a * ease(prog(t, l1 + 0.35, l1 + 0.9));
  panel(150, 250, 720, 390, { r: 24, alpha: aL, fill: '#0f1a12', stroke: hexA(C.green, 0.4), lw: 3 });
  text('中文原文', 190, 302, { size: 32, color: C.green, weight: 700, alpha: aL });
  text('FineWeb2 中文网页 · 同序配对', 190, 346, { size: 24, color: C.muted, alpha: aL });
  const kT = easeOut(prog(t, l2 - 0.10, l2 + 2.0));
  text(Math.round(6056210 * kT).toLocaleString('en-US'), 190, 470, { size: 64, color: C.ink, weight: 800, alpha: aL });
  text('训练文档对', 190, 522, { size: 26, color: C.muted, alpha: aL });
  text('6,016', 190, 586, { size: 44, color: C.green, weight: 700, alpha: aL });
  text('验证文档对', 320, 590, { size: 26, color: C.muted, alpha: aL });

  /* 右：英文机器翻译 */
  const aR = a * ease(prog(t, l1 + 0.55, l1 + 1.1));
  panel(1050, 250, 720, 390, { r: 24, alpha: aR, fill: '#101a2c', stroke: hexA(C.blue, 0.4), lw: 3 });
  text('英文机器翻译', 1090, 302, { size: 32, color: C.blue, weight: 700, alpha: aR });
  text('与中文原文按 ID 配对', 1090, 346, { size: 24, color: C.muted, alpha: aR });
  text(Math.round(6056210 * kT).toLocaleString('en-US'), 1090, 470, { size: 64, color: C.ink, weight: 800, alpha: aR });
  text('训练文档对', 1090, 522, { size: 26, color: C.muted, alpha: aR });
  text('6,016', 1090, 586, { size: 44, color: C.blue, weight: 700, alpha: aR });
  text('验证文档对', 1220, 590, { size: 26, color: C.muted, alpha: aR });

  const aMid = a * ease(prog(t, l1 + 0.9, l1 + 1.4));
  arrow(880, 430, 1040, 430, { color: C.yellow, lw: 4, head: 16, alpha: aMid });
  text('配对', 960, 404, { size: 26, color: C.yellow, align: 'center', alpha: aMid, weight: 700 });

  const aWarn = a * ease(prog(t, l1 + 2.6, l1 + 3.2));
  panel(480, 706, 960, 88, { r: 18, alpha: aWarn, fill: '#1b1a12', stroke: hexA(C.yellow, 0.55), lw: 2 });
  text('注意：英文是机器翻译 → 语言与翻译效应未完全分开', 960, 750, { size: 28, color: C.yellow, align: 'center', alpha: aWarn, weight: 600 });
}

function drawModels(t, a, l3) {
  text('三个模型 · 都是 752.33M 参数 · 从零训练', 960, 146, { size: 38, weight: 700, align: 'center', alpha: a });
  text('同一 Qwen3.5-0.8B-Base 解码器：24 层 · hidden 1,024 · 4 张 GPU', 960, 198, { size: 24, color: C.muted, align: 'center', alpha: a });

  const cards = [
    { name: 'EN-BPE', desc: '英文 BPE 分词器', sub: '72k 词表', color: C.blue, note: '读英文机器翻译' },
    { name: 'ZH-BPE', desc: '中文 BPE 分词器', sub: '72k 词表', color: C.green, note: '读中文原文' },
    { name: 'ZH-LexDP', desc: '中文词典 + 动态规划', sub: '72k 词表', color: C.yellow, note: '切成最少 token' },
  ];
  cards.forEach((c, i) => {
    const ia = a * ease(prog(t, l3 + 0.1 + i * 0.55, l3 + 0.6 + i * 0.55));
    const x = 190 + i * 530;
    panel(x, 260, 480, 310, { r: 24, alpha: ia, fill: '#0f1420', stroke: hexA(c.color, 0.5), lw: 3 });
    chip(c.name, x + 34, 294, c.color, { size: 30, alpha: ia });
    text(c.desc, x + 34, 414, { size: 30, color: C.ink, weight: 600, alpha: ia });
    text(c.sub, x + 34, 470, { size: 26, color: C.muted, alpha: ia });
    text(c.note, x + 34, 528, { size: 24, color: c.color, alpha: ia });
    dot(x + 40, 640, 6, c.color, { alpha: ia, glow: 10 });
    text(i === 0 ? '基线' : i === 1 ? '对照：换语言' : '对照：换分词', x + 62, 640, { size: 26, color: C.muted, alpha: ia });
  });

  const aN = a * ease(prog(t, l3 + 3.2, l3 + 3.8));
  panel(360, 720, 1200, 74, { r: 18, alpha: aN, fill: '#101622', stroke: C.panelEdge });
  text('每个模型各用一套词表；词表大小、参数量的差异都被锁死', 960, 758, { size: 26, color: C.ink, align: 'center', alpha: aN });
}

function drawFixed(t, aC, l4) {
  text('全部固定，只变两件事', 960, 180, { size: 42, weight: 700, align: 'center', alpha: aC });
  const knobs = [
    ['架构', '24 层 / 1,024'],
    ['硬件', '4× RTX PRO 5000'],
    ['每次更新', '524,288 tokens'],
    ['每步耗时', '≈ 10.2 秒'],
    ['训练轮数', '一遍语料'],
    ['词表大小', '72k'],
  ];
  knobs.forEach((k, i) => {
    const ia = aC * ease(prog(t, l4 + 0.15 + i * 0.18, l4 + 0.55 + i * 0.18));
    const col = i % 3, row = Math.floor(i / 3);
    const x = 300 + col * 450, y = 300 + row * 220;
    panel(x, y, 380, 150, { r: 18, alpha: ia, fill: '#0f1420', stroke: C.panelEdge });
    text(k[0], x + 30, y + 52, { size: 24, color: C.muted, alpha: ia });
    text(k[1], x + 30, y + 104, { size: 32, color: C.ink, alpha: ia, weight: 700 });
  });
  const aVar = aC * ease(prog(t, l4 + 1.6, l4 + 2.2));
  chip('只变：语言（中/英）+ 分词方式', 600, 776, C.yellow, { size: 30, alpha: aVar });
}

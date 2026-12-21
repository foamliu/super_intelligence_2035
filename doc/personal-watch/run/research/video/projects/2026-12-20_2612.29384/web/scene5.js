'use strict';
/* 场景 5 · 意义 + 片尾卡 */

function scene_s5(t) {
  const s = SC.s5;
  const l1 = L('l5_1').start;
  const l2 = L('l5_2').start;
  const l3 = L('l5_3').start;

  const aA = win(t, s.start + 0.05, s.start + 0.55, l2 - 0.3, l2 + 0.05);
  if (aA > 0.001) drawStructure(t, aA, l1);

  const aB = win(t, l2 - 0.15, l2 + 0.35, l3 - 0.3, l3 + 0.05);
  if (aB > 0.001) drawTakeaways(t, aB, l2);

  const aE = ease(prog(t, l3 - 0.25, l3 + 0.45));
  if (aE > 0.001) drawEndCard(t, aE);
}

/* ---------- A：每一步都对，合起来转圈 ---------- */
function drawStructure(t, a, l1) {
  text('每一步都对，合起来却转圈', 960, 160, { size: 44, weight: 700, align: 'center', alpha: a });

  // 左：四个成功步骤
  panel(170, 220, 740, 520, { r: 24, alpha: a, fill: '#0f1420' });
  const steps = ['读文件', '被摘要替换', '再读一次', '再被摘要替换'];
  steps.forEach((st, i) => {
    const sa = a * ease(prog(t, l1 + 0.4 + i * 0.5, l1 + 0.85 + i * 0.5));
    check(214, 310 + i * 98, 26, C.green, { alpha: sa, lw: 5 });
    text(st, 258, 310 + i * 98, { size: 30, color: C.ink, alpha: sa, weight: 600 });
    text('成功', 826, 310 + i * 98, { size: 24, color: C.green, align: 'right', alpha: sa, weight: 600 });
  });

  // 右：净进展 0
  panel(980, 220, 770, 520, { r: 24, alpha: a, fill: '#0f1420', stroke: hexA(C.red, 0.35) });
  const cx = 1365, cy = 438, r = 112;
  const aC = ease(prog(t, l1 + 2.4, l1 + 3.0));
  for (let i = 0; i < 2; i++) {
    ctx.save();
    ctx.globalAlpha = a * aC;
    ctx.strokeStyle = i === 0 ? hexA(C.blue, 0.5) : hexA(C.orange, 0.5);
    ctx.lineWidth = 6;
    ctx.beginPath();
    ctx.arc(cx, cy, r - i * 40, i === 0 ? -1.2 : 1.9, i === 0 ? 1.9 : 5.05);
    ctx.stroke();
    ctx.restore();
  }
  arrow(cx + 64, cy + 86, cx + 96, cy + 52, { color: C.orange, lw: 5, head: 18, alpha: a * aC });
  arrow(cx - 96, cy - 52, cx - 64, cy - 86, { color: C.blue, lw: 5, head: 18, alpha: a * aC });
  text('净进展', cx, cy - 18, { size: 28, color: C.muted, align: 'center', alpha: a * aC });
  text('0', cx, cy + 36, { size: 64, color: C.red, align: 'center', weight: 800, alpha: a * aC });

  const aT = ease(prog(t, l1 + 4.4, l1 + 5.0));
  text('局部看都对，全局却在空转', 1365, 676, { size: 28, color: C.yellow, align: 'center', alpha: a * aT, weight: 600 });
}

/* ---------- B：两条可落地的话 ---------- */
function drawTakeaways(t, a, l2) {
  const a1 = ease(prog(t, l2 + 0.2, l2 + 0.8));
  panel(180, 250, 740, 440, { r: 24, alpha: a * a1, fill: '#101a2c', stroke: hexA(C.blue, 0.5), lw: 3 });
  text('① 先算清工作集', 220, 320, { size: 36, color: C.blue, weight: 700, alpha: a * a1 });
  text('所有要用的文件', 220, 410, { size: 30, color: C.ink, alpha: a * a1 });
  text('真的能同时放下吗？', 220, 464, { size: 30, color: C.ink, alpha: a * a1 });
  text('窗口够，不等于压缩后也够', 220, 578, { size: 26, color: C.muted, alpha: a * a1 });

  const a2 = ease(prog(t, l2 + 2.4, l2 + 3.0));
  panel(1000, 250, 740, 440, { r: 24, alpha: a * a2, fill: '#0f1a12', stroke: hexA(C.green, 0.5), lw: 3 });
  text('② 用进展当护栏', 1040, 320, { size: 36, color: C.green, weight: 700, alpha: a * a2 });
  text('没见过的文本、新的工具参数', 1040, 410, { size: 30, color: C.ink, alpha: a * a2 });
  text('才算真的往前走了一步', 1040, 464, { size: 30, color: C.ink, alpha: a * a2 });
  chip('反复压缩 + 无进展 → 停', 1040, 558, C.yellow, { size: 26, alpha: a * a2 });
}

/* ---------- C：片尾卡 ---------- */
function drawEndCard(t, aE) {
  const l3 = L('l5_3').start;
  // 顶部小循环图标
  const cx = 960, cy = 206, r = 44;
  ctx.save();
  ctx.globalAlpha = aE;
  ctx.strokeStyle = hexA(C.yellow, 0.75);
  ctx.lineWidth = 5;
  ctx.beginPath();
  ctx.arc(cx, cy, r, -1.1, 1.9);
  ctx.stroke();
  ctx.restore();
  arrow(cx + 32, cy + 34, cx + 48, cy + 16, { color: C.yellow, lw: 4, head: 14, alpha: aE });

  const t1 = ease(prog(t, l3 - 0.10, l3 + 0.45));
  text('Self-Induced Livelock in', 960, 330, { size: 52, weight: 600, align: 'center', alpha: aE * t1 });
  text('LLM Agent Harnesses', 960, 398, { size: 52, weight: 600, align: 'center', alpha: aE * t1 });

  const t2 = ease(prog(t, l3 + 0.20, l3 + 0.75));
  text('Xin Xu, Yuxiang Liu, Yang Liu, Jiayu Lu', 960, 478, { size: 28, color: C.muted, align: 'center', alpha: aE * t2 });

  const t3 = ease(prog(t, l3 + 0.50, l3 + 1.05));
  text('arXiv:2612.29384 · cs.SE · 2026-12-17', 960, 530, { size: 30, color: C.blue, align: 'center', alpha: aE * t3 });

  const t4 = ease(prog(t, l3 + 0.755, l3 + 1.25));
  seg(760, 576, 1160, 576, { color: 'rgba(255,255,255,0.22)', lw: 2, alpha: aE * t4 });
  text('论文解读 · 非官方 · 非结论 · 画面均为自绘', 960, 618, { size: 26, color: C.dim, align: 'center', alpha: aE * t4 });

  const t5 = ease(prog(t, l3 + 1.05, SC.s5.start + 15.1));
  text('链接在简介', 960, 676, { size: 32, color: C.yellow, align: 'center', weight: 600, alpha: aE * t5 });
  text('中文译版：xianlun.cn/abs/2612.29384v1', 960, 730, { size: 22, color: C.muted, align: 'center', alpha: aE * t5 });
}

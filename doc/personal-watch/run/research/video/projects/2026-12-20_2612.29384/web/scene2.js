'use strict';
/* 场景 2 · 自致活锁：上下文压缩 ⇄ 重读文件 */

function scene_s2(t) {
  const s = SC.s2;
  const l1 = L('l2_1').start;
  const l2 = L('l2_2').start;
  const l3 = L('l2_3').start;
  const l4 = L('l2_4').start;
  const l5 = L('l2_5').start;

  const aA = win(t, s.start + 0.05, s.start + 0.55, l3 - 0.35, l3 + 0.05);
  if (aA > 0.001) drawWindow(t, aA, l1, l2);

  const aB = win(t, l3 - 0.15, l3 + 0.35, l5 - 0.35, l5 + 0.05);
  if (aB > 0.001) drawLoop(t, aB, l3, l4);

  const aC = ease(prog(t, l5 - 0.15, l5 + 0.35));
  if (aC > 0.001) drawScript(t, aC, l5);
}

/* ---------- Phase A：上下文窗口 → 摘要 ---------- */
function drawWindow(t, a, l1, l2) {
  text('工具框架的上下文窗口', 300, 168, { size: 38, weight: 600, alpha: a });
  text('对话越来越长 → 把旧消息换成摘要', 1640, 172, { size: 26, color: C.muted, align: 'right', alpha: a });

  panel(230, 220, 1460, 250, { r: 22, alpha: a, fill: '#0f1420' });

  const aSum = ease(prog(t, l1 + 3.8, l1 + 4.8));
  const blocks = [
    { x: 270, w: 240, label: '旧消息 1', c: C.muted, old: true },
    { x: 530, w: 240, label: '旧消息 2', c: C.muted, old: true },
    { x: 790, w: 240, label: '旧消息 3', c: C.muted, old: true },
    { x: 1050, w: 240, label: '文件 F1', c: C.orange, f1: true },
    { x: 1310, w: 340, label: '文件 F2 · F3', c: C.green },
  ];
  const aLost = ease(prog(t, l2 + 0.4, l2 + 1.0));
  blocks.forEach((b, i) => {
    const ta = a * ease(prog(t, l1 + 0.1 + i * 0.15, l1 + 0.55 + i * 0.15));
    if (b.old) {
      const al = ta * (1 - aSum);
      if (al > 0.001) {
        panel(b.x, 286, b.w, 118, { r: 14, alpha: al, fill: '#141c2e', stroke: C.panelEdge });
        text(b.label, b.x + b.w / 2, 345, { size: 24, color: b.c, align: 'center', alpha: al, weight: 600 });
      }
    } else if (b.f1) {
      const isLost = aLost > 0.5;
      panel(b.x, 286, b.w, 118, {
        r: 14, alpha: ta, fill: isLost ? '#1c1214' : '#1b1a12',
        stroke: hexA(isLost ? C.red : C.orange, 0.5), lw: isLost ? 3 : 2,
      });
      text(b.label, b.x + b.w / 2, 345, { size: 24, color: isLost ? C.red : C.orange, align: 'center', alpha: ta, weight: 600 });
      if (aLost > 0.001) cross(b.x + b.w - 32, 310, 20, C.red, { alpha: ta * aLost, lw: 4 });
    } else {
      panel(b.x, 286, b.w, 118, { r: 14, alpha: ta, fill: '#141c2e', stroke: C.panelEdge });
      text(b.label, b.x + b.w / 2, 345, { size: 24, color: b.c, align: 'center', alpha: ta, weight: 600 });
    }
  });

  // 「摘要」块从旧消息区域淡入
  if (aSum > 0.001) {
    panel(270, 286, 760, 118, { r: 14, alpha: a * aSum, fill: '#131e18', stroke: hexA(C.green, 0.45), lw: 3 });
    text('摘要（压缩后）', 650, 345, { size: 34, color: C.green, align: 'center', alpha: a * aSum, weight: 700 });
    text('旧消息被替换掉了', 650, 392, { size: 20, color: C.muted, align: 'center', alpha: a * aSum });
  }

  // F1 被丢掉
  if (aLost > 0.001) {
    text('文件 F1 不在摘要里', 1170, 512, { size: 26, color: C.orange, align: 'center', alpha: a * aLost, weight: 600 });
    arrow(1170, 540, 1170, 596, { color: C.orange, lw: 3, head: 14, alpha: a * aLost });
  }

  // 三张文件卡（下排）
  const files = [
    { x: 500, label: '文件 F1', color: C.orange, lost: true },
    { x: 890, label: '文件 F2', color: C.green, lost: false },
    { x: 1280, label: '文件 F3', color: C.green, lost: false },
  ];
  files.forEach((f, i) => {
    const baseA = a * ease(prog(t, l1 + 1.5 + i * 0.15, l1 + 2.0 + i * 0.15));
    const lostA = f.lost ? aLost : 0;
    const isLost = f.lost && lostA > 0.5;
    panel(f.x, 640, 200, 84, {
      r: 14, alpha: baseA, fill: isLost ? '#1c1214' : '#121a2a',
      stroke: isLost ? hexA(C.red, 0.55) : hexA(f.color, 0.45), lw: isLost ? 3 : 2,
    });
    text(f.label, f.x + 100, 682, { size: 26, color: isLost ? C.red : f.color, align: 'center', alpha: baseA, weight: 600 });
    if (f.lost) {
      if (isLost) {
        cross(f.x + 172, 660, 22, C.red, { alpha: baseA * lostA * 0.9, lw: 4 });
        text('被摘要丢掉', f.x + 100, 754, { size: 23, color: C.red, align: 'center', alpha: baseA * lostA, weight: 600 });
      } else {
        text('等摘要之后？', f.x + 100, 754, { size: 23, color: C.muted, align: 'center', alpha: baseA * (1 - lostA) });
      }
    } else {
      check(f.x + 172, 660, 22, C.green, { alpha: baseA, lw: 4 });
      text('还在窗口里', f.x + 100, 754, { size: 23, color: C.muted, align: 'center', alpha: baseA });
    }
  });
}

/* ---------- Phase B：两个动作互相推 ---------- */
function drawLoop(t, a, l3, l4) {
  text('压缩 与 重读 互相触发', 960, 158, { size: 40, weight: 600, align: 'center', alpha: a });

  // 节点 A：压缩
  const aA = ease(prog(t, l3 + 0.1, l3 + 0.7));
  panel(320, 300, 460, 150, { r: 22, alpha: a * aA, fill: '#101a2c', stroke: hexA(C.blue, 0.5), lw: 3 });
  text('压缩', 550, 352, { size: 42, color: C.blue, align: 'center', weight: 700, alpha: a * aA });
  text('用摘要替换旧消息', 550, 408, { size: 24, color: C.muted, align: 'center', alpha: a * aA });

  // 节点 B：重读
  const aB = ease(prog(t, l3 + 0.8, l3 + 1.4));
  panel(1140, 300, 460, 150, { r: 22, alpha: a * aB, fill: '#1b1a12', stroke: hexA(C.orange, 0.55), lw: 3 });
  text('重读', 1370, 352, { size: 42, color: C.orange, align: 'center', weight: 700, alpha: a * aB });
  text('把被丢的文件再读一次', 1370, 408, { size: 24, color: C.muted, align: 'center', alpha: a * aB });

  // 上箭头 A → B
  const aAr1 = ease(prog(t, l3 + 1.4, l3 + 2.1));
  arrow(788, 348, 1132, 348, { color: C.orange, lw: 5, head: 20, alpha: a * aAr1 });
  text('丢掉文件', 960, 316, { size: 26, color: C.orange, align: 'center', alpha: a * aAr1, weight: 600 });

  // 下箭头 B → A
  const aAr2 = ease(prog(t, l3 + 2.2, l3 + 2.9));
  arrow(1132, 402, 788, 402, { color: C.blue, lw: 5, head: 20, alpha: a * aAr2 });
  text('又触发压缩', 960, 436, { size: 26, color: C.blue, align: 'center', alpha: a * aAr2, weight: 600 });

  // 中心：循环
  const aC = ease(prog(t, l3 + 2.6, l3 + 3.2));
  text('循环', 960, 376, { size: 34, color: C.yellow, align: 'center', weight: 700, alpha: a * aC });

  // l4：每一步都成功、整体不动
  const aD = ease(prog(t, l4 + 0.1, l4 + 0.8));
  if (aD > 0.001) {
    check(660, 566, 26, C.green, { alpha: a * aD, lw: 5 });
    text('每一步都成功', 700, 566, { size: 28, color: C.green, weight: 600, alpha: a * aD });
    cross(1120, 566, 22, C.red, { alpha: a * aD, lw: 5 });
    text('整体一动不动', 1160, 566, { size: 28, color: C.red, weight: 600, alpha: a * aD });
    text('进展 = 0', 960, 638, { size: 36, color: C.red, align: 'center', weight: 700, alpha: a * aD });
  }

  // l4 后半：命名「自致活锁」
  const aN = ease(prog(t, l4 + 2.2, l4 + 2.9));
  if (aN > 0.001) {
    text('自致活锁', 960, 720, { size: 64, color: C.yellow, align: 'center', weight: 800, alpha: a * aN, glow: 20 });
    text('self-induced livelock', 960, 782, { size: 26, color: C.muted, align: 'center', alpha: a * aN });
  }
}

/* ---------- Phase C：连脚本也会卡 ---------- */
function drawScript(t, aC, l5) {
  panel(320, 208, 1280, 520, { r: 24, alpha: aC, fill: '#0f1420', stroke: hexA(C.yellow, 0.35) });
  text('用一个「协作脚本」代替模型', 960, 270, { size: 36, weight: 700, alpha: aC, align: 'center' });
  text('只读缺失的文件 · 齐了立刻行动 · 从不编造 · 从不提前退出', 960, 318, { size: 24, color: C.muted, alpha: aC, align: 'center' });

  const items = ['只读缺失的文件', '文件齐了立刻行动', '从不编造，也从不提前退出'];
  items.forEach((it, i) => {
    const ia = aC * ease(prog(t, l5 + 0.3 + i * 0.5, l5 + 0.75 + i * 0.5));
    check(380, 398 + i * 72, 26, C.green, { alpha: ia, lw: 5 });
    text(it, 420, 398 + i * 72, { size: 28, color: C.ink, alpha: ia });
  });

  // 右侧：仍然转圈
  const aL = ease(prog(t, l5 + 1.9, l5 + 2.6));
  const cx = 1290, cy = 520, r = 96;
  for (let i = 0; i < 2; i++) {
    ctx.save();
    ctx.globalAlpha = aC * aL;
    ctx.strokeStyle = i === 0 ? hexA(C.blue, 0.5) : hexA(C.orange, 0.5);
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.arc(cx, cy, r - i * 34, i === 0 ? -1.2 : 1.95, i === 0 ? 1.9 : 5.1);
    ctx.stroke();
    ctx.restore();
  }
  arrow(cx + 55, cy + 74, cx + 82, cy + 44, { color: C.orange, lw: 4, head: 16, alpha: aC * aL });
  arrow(cx - 82, cy - 44, cx - 55, cy - 74, { color: C.blue, lw: 4, head: 16, alpha: aC * aL });
  text('还是卡住', cx, cy, { size: 28, color: C.yellow, align: 'center', weight: 700, alpha: aC * aL });
  text('连它也会陷入同一个圈', cx, 668, { size: 24, color: C.muted, align: 'center', alpha: aC * aL });
}

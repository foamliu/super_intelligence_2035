'use strict';
/* 场景 1 · 两个时钟：一段视频 → 播放条（屏幕时间）+ 世界时间（0.75 → 12.19） */

function scene_s1(t) {
  const s = SC.s1;
  const l1 = L('l1_1').start;   // 1.20  «同一段视频里，其实藏着两个不一样的时间。»
  const l2 = L('l1_2').start;   // 5.64  «一个，是播放条上的位置；另一个，是事情真正发生的先后。»

  const aIn = ease(prog(t, s.start + 0.15, s.start + 0.85));

  /* ---------- 视频卡片 ---------- */
  panel(400, 128, 1120, 392, { r: 24, alpha: aIn, fill: '#0f1420' });

  // 卡片左上：「▶ 视频片段」
  ctx.save();
  ctx.globalAlpha = aIn;
  ctx.beginPath();
  ctx.moveTo(438, 156); ctx.lineTo(438, 180); ctx.lineTo(458, 168); ctx.closePath();
  ctx.fillStyle = C.muted; ctx.fill();
  ctx.restore();
  text('视频片段', 472, 168, { size: 23, color: C.muted, alpha: aIn });

  // 跑道 + 起点
  seg(470, 388, 1450, 388, { color: 'rgba(255,255,255,0.18)', lw: 3, alpha: aIn });
  seg(470, 370, 470, 406, { color: 'rgba(255,255,255,0.25)', lw: 3, alpha: aIn });

  // 终点线
  const xFin = 1210;
  seg(xFin, 322, xFin, 454, { color: C.yellow, lw: 3, alpha: aIn * 0.8, dash: [10, 10] });
  text('终点线', xFin, 296, { size: 22, color: C.yellow, align: 'center', alpha: aIn * 0.9 });

  // 播放进度 p：1.0s 起跑，10.6s 跑完
  const p = prog(t, 1.0, 10.6);
  const rx = lerp(470, 1450, p);
  for (let i = 1; i <= 7; i++) {
    const q = clamp(p - i * 0.013);
    dot(lerp(470, 1450, q), 388, 10 - i * 1.05, C.green, { alpha: aIn * (0.18 - i * 0.02) });
  }
  dot(rx, 388, 11, C.green, { alpha: aIn * (p > 0.002 ? 1 : 0.75), glow: 26 });

  /* ---------- 屏幕时间条（播放条） ---------- */
  const bx0 = 400, bx1 = 1520, by = 618;
  const barA = ease(prog(t, s.start + 0.55, s.start + 1.15));
  const xNow = lerp(bx0, bx1, p);

  ctx.save();
  ctx.globalAlpha = aIn * barA;
  rr(bx0, by - 8, bx1 - bx0, 16, 8);
  ctx.fillStyle = 'rgba(255,255,255,0.10)'; ctx.fill();
  rr(bx0, by - 8, Math.max(16, xNow - bx0), 16, 8);
  ctx.fillStyle = hexA(C.blue, 0.85); ctx.fill();
  ctx.restore();

  for (let i = 0; i <= 8; i++) {
    const xt = lerp(bx0, bx1, i / 8);
    seg(xt, by + 12, xt, by + 20, { color: 'rgba(255,255,255,0.22)', lw: 2, alpha: aIn * barA });
  }
  dot(xNow, by, 13, C.blue, { alpha: aIn * barA, glow: 20, ring: 3 });

  // 屏幕时间标签（l1_2 起出现）
  const aLab = ease(prog(t, l2 - 0.1, l2 + 0.6));
  const w1 = tLabel(bx0, by - 46, 'screen', C.blue, { size: 34, alpha: aLab });
  text('屏幕时间', bx0 + w1 + 10, by - 46, { size: 30, color: C.blue, alpha: aLab, weight: 600 });
  text('= 播放条上的位置', bx0 + w1 + 10 + 128, by - 46, { size: 24, color: C.muted, alpha: aLab });

  /* ---------- 世界时间轴 ---------- */
  const aW = ease(prog(t, l2 + 3.0, l2 + 3.8));
  if (aW > 0.001) {
    const wy = 806;
    axis(bx0, bx1, wy, C.green, { alpha: aW, lw: 3, ticks: 0 });

    const w2 = tLabel(bx0, wy - 46, 'world', C.green, { size: 34, alpha: aW });
    text('世界时间', bx0 + w2 + 10, wy - 46, { size: 30, color: C.green, alpha: aW, weight: 600 });
    text('= 事情真正发生的先后', bx0 + w2 + 10 + 128, wy - 46, { size: 24, color: C.muted, alpha: aW });

    // 「冲线」事件：正常播放时两个时钟对齐 → 同一个 x
    const xf = lerp(bx0, bx1, (xFin - 470) / (1450 - 470));
    dot(xf, wy, 9, C.green, { alpha: aW, glow: 18 });
    seg(xf, wy - 18, xf, wy - 40, { color: C.green, lw: 2.5, alpha: aW });
    text('冲线', xf, wy + 38, { size: 24, color: C.green, align: 'center', alpha: aW, weight: 600 });

    dot(xf, by, 9, C.yellow, { alpha: aW, glow: 16 });
    seg(xf, by - 18, xf, by - 36, { color: C.yellow, lw: 2.5, alpha: aW });
    text('冲线', xf, by - 60, { size: 24, color: C.yellow, align: 'center', alpha: aW, weight: 600 });

    const aC = ease(prog(t, l2 + 3.6, l2 + 4.2));
    seg(xf, by + 16, xf, wy - 16, { color: 'rgba(255,255,255,0.5)', lw: 2.5, alpha: aC, dash: [7, 8] });
    text('两个时钟对齐', xf + 16, (by + wy) / 2, { size: 22, color: C.muted, alpha: aC });
  }
}

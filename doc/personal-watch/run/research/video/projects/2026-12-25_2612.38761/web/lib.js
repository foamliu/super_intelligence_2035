'use strict';
/* 3b1b 风格 Canvas 动画：通用绘制库（纯函数，时间 t 显式驱动） */

const W = 1920, H = 1080;
const cv = document.getElementById('c');
const ctx = cv.getContext('2d');

const C = {
  bg: '#0b0e14',
  panel: '#101622',
  panelEdge: 'rgba(255,255,255,0.13)',
  ink: '#e9eef6',
  muted: '#8b97ab',
  dim: '#5a6678',
  blue: '#58C4DD',
  green: '#83C167',
  yellow: '#F2D35A',
  red: '#FC6255',
  orange: '#F0AC5F',
  purple: '#B18CE0',
};
const FZH = '"Microsoft YaHei","PingFang SC","Noto Sans SC",sans-serif';
const FMATH = '"Cambria Math","Times New Roman",Georgia,serif';

/* ---------- 数学 ---------- */
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
const easeOut = (t) => { t = clamp(t); return 1 - Math.pow(1 - t, 3); };
const easeIn = (t) => { t = clamp(t); return t * t * t; };
const prog = (t, t0, t1) => clamp((t - t0) / Math.max(1e-6, t1 - t0));
/* fade in a..b, hold, fade out c..d */
const win = (t, a, b, c, d) => {
  if (t <= a) return 0;
  if (t < b) return ease(prog(t, a, b));
  if (t <= c) return 1;
  if (t < d) return 1 - ease(prog(t, c, d));
  return 0;
};

/* ---------- 时间轴 ---------- */
const T = window.TIMINGS;
const SC = T.scenes;
const LM = {};
T.lines.forEach((l) => { LM[l.id] = l; });
const L = (id) => LM[id];

/* ---------- 颜色 ---------- */
function hexA(hex, a) {
  const h = hex.replace('#', '');
  const r = parseInt(h.slice(0, 2), 16), g = parseInt(h.slice(2, 4), 16), b = parseInt(h.slice(4, 6), 16);
  return `rgba(${r},${g},${b},${a})`;
}

/* ---------- 基础图元 ---------- */
function rr(x, y, w, h, r) {
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, r);
}

function panel(x, y, w, h, o = {}) {
  const { r = 20, fill = C.panel, stroke = C.panelEdge, lw = 2, alpha = 1 } = o;
  if (alpha <= 0.001) return;
  ctx.save();
  ctx.globalAlpha *= alpha;
  rr(x, y, w, h, r);
  if (fill) { ctx.fillStyle = fill; ctx.fill(); }
  if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.stroke(); }
  ctx.restore();
}

function text(str, x, y, o = {}) {
  const { size = 30, color = C.ink, align = 'left', base = 'middle',
          font = FZH, alpha = 1, weight = 400, italic = false,
          ls = 0, glow = 0 } = o;
  if (alpha <= 0.001) return;
  ctx.save();
  ctx.globalAlpha *= alpha;
  ctx.font = `${italic ? 'italic ' : ''}${weight} ${size}px ${font}`;
  ctx.fillStyle = color;
  ctx.textAlign = align;
  ctx.textBaseline = base;
  if (ls) ctx.letterSpacing = ls + 'px';
  if (glow) { ctx.shadowColor = color; ctx.shadowBlur = glow; }
  ctx.fillText(str, x, y);
  ctx.restore();
}

/* 多段混排（数学斜体 + 中文），默认居中；返回总宽 */
function mathLine(parts, cx, y, o = {}) {
  const size = o.size || 34, alpha = o.alpha ?? 1, align = o.align || 'center';
  if (alpha <= 0.001) return 0;
  ctx.save();
  ctx.globalAlpha *= alpha;
  const ws = [];
  let total = 0;
  for (const p of parts) {
    ctx.font = `${p.italic || p.math ? 'italic ' : ''}${p.weight || 400} ${p.size || size}px ${p.math ? FMATH : FZH}`;
    const w = ctx.measureText(p.s).width;
    ws.push(w); total += w;
  }
  let x = align === 'center' ? cx - total / 2 : align === 'right' ? cx - total : cx;
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'left';
  parts.forEach((p, i) => {
    ctx.font = `${p.italic || p.math ? 'italic ' : ''}${p.weight || 400} ${p.size || size}px ${p.math ? FMATH : FZH}`;
    ctx.fillStyle = p.color || C.ink;
    ctx.fillText(p.s, x, y + (p.dy || 0));
    x += ws[i];
  });
  ctx.restore();
  return total;
}

/* 斜体 t + 下标（t_screen / t_world） */
function tLabel(x, y, sub, color, o = {}) {
  const size = o.size || 30, alpha = o.alpha ?? 1, align = o.align || 'left';
  if (alpha <= 0.001) return 0;
  ctx.save();
  ctx.globalAlpha *= alpha;
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'left';
  ctx.font = `italic ${size}px ${FMATH}`;
  const wT = ctx.measureText('t').width;
  ctx.font = `italic ${Math.round(size * 0.62)}px ${FMATH}`;
  const wS = ctx.measureText(sub).width;
  const total = wT + wS + 1;
  let sx = align === 'center' ? x - total / 2 : align === 'right' ? x - total : x;
  ctx.fillStyle = color;
  ctx.font = `italic ${size}px ${FMATH}`;
  ctx.fillText('t', sx, y);
  ctx.font = `italic ${Math.round(size * 0.62)}px ${FMATH}`;
  ctx.fillText(sub, sx + wT + 1, y + size * 0.22);
  ctx.restore();
  return total;
}

function seg(x0, y0, x1, y1, o = {}) {
  const { color = C.ink, lw = 3, alpha = 1, dash = null, cap = 'round' } = o;
  if (alpha <= 0.001) return;
  ctx.save();
  ctx.globalAlpha *= alpha;
  ctx.strokeStyle = color;
  ctx.lineWidth = lw;
  ctx.lineCap = cap;
  if (dash) ctx.setLineDash(dash);
  ctx.beginPath();
  ctx.moveTo(x0, y0); ctx.lineTo(x1, y1);
  ctx.stroke();
  ctx.restore();
}

function dot(x, y, r, color, o = {}) {
  const { alpha = 1, glow = 0, ring = 0 } = o;
  if (alpha <= 0.001) return;
  ctx.save();
  ctx.globalAlpha *= alpha;
  if (glow) { ctx.shadowColor = color; ctx.shadowBlur = glow; }
  ctx.fillStyle = color;
  ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
  ctx.shadowBlur = 0;
  if (ring) { ctx.strokeStyle = hexA('#ffffff', 0.8); ctx.lineWidth = ring; ctx.stroke(); }
  ctx.restore();
}

function arrow(x0, y0, x1, y1, o = {}) {
  const { color = C.ink, lw = 4, head = 16, alpha = 1, dash = null } = o;
  if (alpha <= 0.001) return;
  const ang = Math.atan2(y1 - y0, x1 - x0);
  const bx = x1 - Math.cos(ang) * head * 0.9;
  const by = y1 - Math.sin(ang) * head * 0.9;
  seg(x0, y0, bx, by, { color, lw, alpha, dash });
  ctx.save();
  ctx.globalAlpha *= alpha;
  ctx.fillStyle = color;
  ctx.beginPath();
  ctx.moveTo(x1, y1);
  ctx.lineTo(x1 - Math.cos(ang - 0.48) * head, y1 - Math.sin(ang - 0.48) * head);
  ctx.lineTo(x1 - Math.cos(ang + 0.48) * head, y1 - Math.sin(ang + 0.48) * head);
  ctx.closePath();
  ctx.fill();
  ctx.restore();
}

/* 圆角胶囊 chip：x,y 为左上角；返回总宽 */
function chip(str, x, y, color, o = {}) {
  const { size = 26, alpha = 1, fillA = 0.14, padX = 18, padY = 10, weight = 600 } = o;
  if (alpha <= 0.001) return 0;
  ctx.save();
  ctx.globalAlpha *= alpha;
  ctx.font = `${weight} ${size}px ${FZH}`;
  const w = ctx.measureText(str).width + padX * 2;
  const h = size + padY * 2;
  rr(x, y, w, h, h / 2);
  ctx.fillStyle = hexA(color, fillA); ctx.fill();
  ctx.strokeStyle = hexA(color, 0.55); ctx.lineWidth = 2; ctx.stroke();
  ctx.fillStyle = color; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  ctx.fillText(str, x + padX, y + h / 2 + 1);
  ctx.restore();
  return w;
}

/* 时间轴：x0..x1 at y，ticks 为等分数 */
function axis(x0, x1, y, color, o = {}) {
  const { alpha = 1, lw = 3, ticks = 0, tickH = 10, tickAlpha = 0.55 } = o;
  if (alpha <= 0.001) return;
  seg(x0, y, x1, y, { color, lw, alpha });
  for (let i = 0; i <= ticks; i++) {
    const x = lerp(x0, x1, i / Math.max(1, ticks));
    seg(x, y - tickH, x, y + tickH, { color, lw: 2, alpha: alpha * tickAlpha });
  }
}

/* 映射带：上区间 [xT0,xT1] at yT -> 下区间 [xB0,xB1] at yB */
function ribbon(xT0, xT1, yT, xB0, xB1, yB, color, o = {}) {
  const { alpha = 1, fillA = 0.22, strokeA = 0.8, lw = 2, dash = null } = o;
  if (alpha <= 0.001) return;
  const mid = (yT + yB) / 2;
  ctx.save();
  ctx.globalAlpha *= alpha;
  ctx.beginPath();
  ctx.moveTo(xT0, yT);
  ctx.lineTo(xT1, yT);
  ctx.bezierCurveTo(xT1, mid, xB1, mid, xB1, yB);
  ctx.lineTo(xB0, yB);
  ctx.bezierCurveTo(xB0, mid, xT0, mid, xT0, yT);
  ctx.closePath();
  const g = ctx.createLinearGradient(0, yT, 0, yB);
  g.addColorStop(0, hexA(color, fillA));
  g.addColorStop(1, hexA(color, fillA * 0.7));
  ctx.fillStyle = g;
  ctx.fill();
  ctx.strokeStyle = hexA(color, strokeA);
  ctx.lineWidth = lw;
  if (dash) ctx.setLineDash(dash);
  ctx.stroke();
  ctx.restore();
}

/* 对勾 / 叉号 */
function check(x, y, s, color, o = {}) {
  const { alpha = 1, lw = 6 } = o;
  if (alpha <= 0.001) return;
  seg(x - s * 0.45, y + s * 0.02, x - s * 0.08, y + s * 0.38, { color, lw, alpha });
  seg(x - s * 0.08, y + s * 0.38, x + s * 0.5, y - s * 0.36, { color, lw, alpha });
}
function cross(x, y, s, color, o = {}) {
  const { alpha = 1, lw = 6 } = o;
  if (alpha <= 0.001) return;
  seg(x - s * 0.38, y - s * 0.38, x + s * 0.38, y + s * 0.38, { color, lw, alpha });
  seg(x + s * 0.38, y - s * 0.38, x - s * 0.38, y + s * 0.38, { color, lw, alpha });
}

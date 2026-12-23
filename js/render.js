// Отрисовка: изометрия 2:1, тайл 132×66. Мир → экран: proj(); экран → мир: unproj().
import { N } from './data.js';
import { T, idx, fbm, MAPCOL } from './world.js';

export const HW = 66, HH = 33, HUMAN = .42;   // HUMAN — масштаб человечка (рост ≈ 1,8 м при этаже ≈ 3 м)
export const proj = (x, y) => ({ x: (x - y) * HW, y: (x + y) * HH });
export const unproj = (sx, sy) => ({ x: (sx / HW + sy / HH) / 2, y: (sy / HH - sx / HW) / 2 });

let A = null, SHEETS = {};
export async function loadAtlas() {
  A = await (await fetch('assets/atlas.json')).json();
  await Promise.all(Object.keys({ city: 1, land: 1, bld: 1, cars: 1, det: 1 }).map(k => new Promise((res, rej) => {
    const im = new Image(); im.onload = res; im.onerror = () => rej(new Error('Не загрузился assets/' + k + '.png')); im.src = 'assets/' + k + '.png'; SHEETS[k] = im;
  })));
  return A;
}
export const frame = n => A.frames[n];
// Рисует кадр атласа по центру x с нижней кромкой на bottom
export function drawFrame(ctx, n, x, bottom, scale = 1) {
  const f = A.frames[n]; if (!f) return;
  ctx.drawImage(SHEETS[f[0]], f[1], f[2], f[3], f[4], x - f[3] * scale / 2, bottom - f[4] * scale, f[3] * scale, f[4] * scale);
}
const B = n => 'buildingTiles_' + String(n).padStart(3, '0');

// Кадр земли для каждого тайла считается один раз
export function groundFrames(t) {
  const out = new Array(N * N), isR = k => t[k] === T.ROAD || t[k] === T.LROAD;
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const k = idx(i, j), g = t[k];
    if (g === T.ROAD || g === T.LROAD) {
      const bits = [j > 0 && isR(k - N), i < N - 1 && isR(k + 1), j < N - 1 && isR(k + N), i > 0 && isR(k - 1)].map(b => b ? 1 : 0).join('');
      out[k] = A.meta.roads[g === T.ROAD ? 'city' : 'land'][bits] || (g === T.ROAD ? 'cityTiles_080' : 'landscapeTiles_081');
    } else out[k] = ['landscapeTiles_067', 'landscapeTiles_083', 'landscapeTiles_066', 'landscapeTiles_059', '', '', 'cityTiles_072', 'cityTiles_080'][g];
  }
  return out;
}

// ---------- деревья, камни, кусты ----------
function shadow(ctx, x, y, rx, ry, a = .25) { ctx.fillStyle = `rgba(0,0,0,${a})`; ctx.beginPath(); ctx.ellipse(x, y, rx, ry, 0, 0, 7); ctx.fill(); }
function tri(ctx, a, b, c, col) { ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(...a); ctx.lineTo(...b); ctx.lineTo(...c); ctx.fill(); }
function blob(ctx, x, y, r, dark, light) {
  ctx.fillStyle = dark; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill();
  ctx.fillStyle = light; ctx.beginPath(); ctx.arc(x + r * .25, y - r * .3, r * .7, 0, 7); ctx.fill();
}
export function drawTree(ctx, c, o, t, k) {
  const s = o.s, sway = Math.sin(t * 1.2 + k) * 1.2 * s;
  if (o.kind === 'pine') {
    shadow(ctx, c.x + 8, c.y + 3, 30 * s, 13 * s);
    ctx.fillStyle = '#5a3d24'; ctx.fillRect(c.x - 3 * s, c.y - 26 * s, 6 * s, 28 * s);
    for (const [y0, r] of [[0, 30], [26, 24], [48, 17], [66, 10]]) {
      const top = c.y - (24 + y0 + 40) * s, base = c.y - (14 + y0) * s, x = c.x + sway * y0 / 40;
      tri(ctx, [x, top], [x - r * s, base], [x, base + 7 * s], '#2f5a2a');
      tri(ctx, [x, top], [x + r * s, base], [x, base + 7 * s], '#447a36');
    }
  } else if (o.kind === 'birch') {
    shadow(ctx, c.x + 6, c.y + 3, 22 * s, 10 * s);
    ctx.fillStyle = '#e9e5da'; ctx.fillRect(c.x - 2.5 * s, c.y - 58 * s, 5 * s, 60 * s);
    ctx.fillStyle = '#2b2b2b'; for (let n = 0; n < 5; n++) ctx.fillRect(c.x - 2.5 * s, c.y - (10 + n * 10) * s, 3 * s, 1.5 * s);
    for (const [dx, dy, r] of [[-9, 58, 13], [9, 62, 12], [0, 72, 14], [-4, 50, 10], [7, 48, 10]]) blob(ctx, c.x + dx * s + sway, c.y - dy * s, r * s, '#6f9a3a', '#93be52');
  } else {
    shadow(ctx, c.x + 8, c.y + 4, 34 * s, 15 * s);
    ctx.fillStyle = '#4a3220'; ctx.beginPath(); ctx.moveTo(c.x - 6 * s, c.y + 1); ctx.lineTo(c.x - 3 * s, c.y - 34 * s); ctx.lineTo(c.x + 3 * s, c.y - 34 * s); ctx.lineTo(c.x + 6 * s, c.y + 1); ctx.fill();
    for (const [dx, dy, r] of [[-14, 42, 17], [14, 44, 17], [0, 58, 21], [-6, 34, 14], [10, 32, 13]]) blob(ctx, c.x + dx * s + sway, c.y - dy * s, r * s, '#3d6a2c', '#5a8c3a');
  }
}
export function drawRock(ctx, c, o) {
  const s = o.s * 9;
  shadow(ctx, c.x + 2, c.y + 2, s * 1.3, s * .6, .3);
  ctx.fillStyle = '#8b8b86'; ctx.beginPath(); ctx.moveTo(c.x - s * 1.2, c.y + 1); ctx.lineTo(c.x - s * .7, c.y - s * .9); ctx.lineTo(c.x + s * .3, c.y - s * 1.2); ctx.lineTo(c.x + s * 1.1, c.y - s * .2); ctx.lineTo(c.x + s * .9, c.y + 2); ctx.fill();
  ctx.fillStyle = '#a9a9a2'; ctx.beginPath(); ctx.moveTo(c.x - s * .7, c.y - s * .9); ctx.lineTo(c.x + s * .3, c.y - s * 1.2); ctx.lineTo(c.x + s * .1, c.y - s * .3); ctx.fill();
}
export function drawBush(ctx, c, o) {
  const s = o.s;
  shadow(ctx, c.x, c.y + 2, 14 * s, 6 * s);
  for (const [dx, dy, r] of [[-6, 7, 8], [6, 7, 8], [0, 12, 9]]) blob(ctx, c.x + dx * s, c.y - dy * s, r * s, '#3f6b2e', '#5b8a3d');
  if (o.berries) { ctx.fillStyle = '#c8283a'; for (const [dx, dy] of [[-6, 9], [4, 13], [7, 6], [-2, 15], [0, 5]]) { ctx.beginPath(); ctx.arc(c.x + dx * s, c.y - dy * s, 1.8, 0, 7); ctx.fill(); } }
}

// ---------- постройки ----------
// Возвращает верхнюю точку здания (для прозрачности, когда оно закрывает игрока)
export function drawBuilding(ctx, c, o) {
  const bottom = c.y + HH + 33;
  drawFrame(ctx, B(o.base), c.x, bottom);
  let top = bottom - 127;
  for (const f of o.floors) { top -= 32; drawFrame(ctx, B(f), c.x, top + 85); }
  if (o.roof >= 0) drawFrame(ctx, B(o.roof), c.x, top - 7 + A.frames[B(o.roof)][4]);
  if (o.cross) { ctx.fillStyle = '#fff'; ctx.fillRect(c.x - 12, top - 4, 24, 24); ctx.fillStyle = '#d92b2b'; ctx.fillRect(c.x - 3, top, 6, 16); ctx.fillRect(c.x - 8, top + 5, 16, 6); }
  if (o.police) sign(ctx, c.x, bottom - 96, 'ПОЛИЦИЯ', '#1f4fa0');
  if (o.lab) sign(ctx, c.x, bottom - 150, 'БИОКОМБИНАТ', '#3d6b2a');
  return top;
}
function sign(ctx, x, y, txt, col) {
  ctx.font = 'bold 9px sans-serif'; const w = ctx.measureText(txt).width + 8;
  ctx.fillStyle = col; ctx.fillRect(x - w / 2, y - 7, w, 12); ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.fillText(txt, x, y + 2);
}
export function drawPump(ctx, c) {
  shadow(ctx, c.x, c.y + 2, 10, 4);
  ctx.fillStyle = '#c23b2b'; ctx.fillRect(c.x - 5, c.y - 22, 10, 22); ctx.fillStyle = '#eee'; ctx.fillRect(c.x - 3, c.y - 19, 6, 6); ctx.fillStyle = '#222'; ctx.fillRect(c.x + 5, c.y - 14, 3, 9);
}
export function drawWreck(ctx, c, o) {
  shadow(ctx, c.x, c.y + 2, 20, 9, .3);
  drawFrame(ctx, o.f, c.x, c.y + 6, 1.3);
  if (!o.done) return;
  ctx.fillStyle = 'rgba(30,25,20,.25)'; ctx.beginPath(); ctx.ellipse(c.x, c.y - 6, 18, 10, 0, 0, 7); ctx.fill();
}

// Лагерные постройки
export function drawCamp(ctx, c, o, t) {
  if (o.t === 'fire') {
    ctx.fillStyle = '#666'; for (let k = 0; k < 7; k++) { const a = k / 7 * 6.28; ctx.beginPath(); ctx.ellipse(c.x + Math.cos(a) * 11, c.y + Math.sin(a) * 5.5, 3, 2, 0, 0, 7); ctx.fill(); }
    ctx.fillStyle = '#5a3a1e'; ctx.save(); ctx.translate(c.x, c.y); ctx.rotate(.5); ctx.fillRect(-8, -1.5, 16, 3); ctx.rotate(-1); ctx.fillRect(-8, -1.5, 16, 3); ctx.restore();
    for (let k = 0; k < 3; k++) { const h = 14 - k * 3 + Math.sin(t * 12 + k * 2) * 2; ctx.fillStyle = ['#e2553b', '#f59a2c', '#ffe08a'][k]; ctx.beginPath(); ctx.moveTo(c.x - (6 - k * 1.5), c.y); ctx.quadraticCurveTo(c.x, c.y - h * 1.6, c.x + (6 - k * 1.5), c.y); ctx.fill(); }
  } else if (o.t === 'barricade') {
    for (let k = -3; k <= 3; k++) { const x = c.x + k * 8, y = c.y + 4 - Math.abs(k), h = 18 + (k & 1) * 4; ctx.fillStyle = o.hp < 60 ? '#5a4128' : '#8a6238'; ctx.fillRect(x - 3, y - h, 6, h); tri(ctx, [x - 3, y - h], [x, y - h - 5], [x + 3, y - h], '#6b4a2b'); }
    ctx.fillStyle = '#9e7444'; ctx.save(); ctx.translate(c.x, c.y - 8); ctx.rotate(-.1); ctx.fillRect(-30, -2, 60, 4); ctx.rotate(.2); ctx.fillRect(-30, -9, 60, 4); ctx.restore();
  } else if (o.t === 'tent') {
    shadow(ctx, c.x, c.y + 4, 40, 16);
    tri(ctx, [c.x - 34, c.y + 6], [c.x, c.y - 30], [c.x + 6, c.y + 16], '#5f7a3a');
    tri(ctx, [c.x + 6, c.y + 16], [c.x, c.y - 30], [c.x + 36, c.y], '#7a9648');
    tri(ctx, [c.x - 4, c.y + 10], [c.x, c.y - 10], [c.x + 6, c.y + 14], '#2a2a1e');
  } else if (o.t === 'farm') {
    ctx.fillStyle = '#6b4a2b'; ctx.beginPath(); ctx.moveTo(c.x, c.y - HH + 4); ctx.lineTo(c.x + HW - 8, c.y); ctx.lineTo(c.x, c.y + HH - 4); ctx.lineTo(c.x - HW + 8, c.y); ctx.fill();
    ctx.fillStyle = '#5f9a3a'; for (let a = -3; a <= 3; a++) for (let b = -1; b <= 1; b++) { const x = c.x + a * 12 + b * 12, y = c.y + a * 4 - b * 6; ctx.beginPath(); ctx.arc(x, y - 3, 4 + Math.sin(t + a) * .5, 0, 7); ctx.fill(); }
  } else if (o.t === 'shelter') drawBuilding(ctx, c, { base: 37, floors: [], roof: 75 });
  else if (o.t === 'workshop') { drawBuilding(ctx, c, { base: 92, floors: [], roof: 88 }); sign(ctx, c.x, c.y - 10, 'МАСТЕРСКАЯ', '#6b4a2b'); }
}

// ---------- люди и мертвецы ----------
export function drawHuman(ctx, x, y, o) {
  const c = proj(x, y), w = Math.sin(o.walk || 0), f = o.fx || 1, sc = HUMAN * (o.big ? 1.25 : 1);
  shadow(ctx, c.x, c.y, 11 * sc, 5 * sc, .32);
  ctx.save(); ctx.translate(c.x, c.y); ctx.scale(f * sc, sc); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  const fem = o.fem;
  ctx.strokeStyle = o.pants; ctx.lineWidth = 5.5;
  ctx.beginPath(); ctx.moveTo(-3, -17); ctx.lineTo(-3 + w * 5, -1); ctx.moveTo(3, -17); ctx.lineTo(3 - w * 5, -1); ctx.stroke();
  ctx.fillStyle = '#1b1612'; ctx.fillRect(-6 + w * 5, -2, 6, 3); ctx.fillRect(0 - w * 5, -2, 6, 3);
  ctx.fillStyle = o.hurt > 0 ? '#fff' : o.shirt; ctx.beginPath(); ctx.roundRect(fem ? -7 : -8, -37, fem ? 14 : 16, 22, 5); ctx.fill();
  if (o.zombie) { ctx.fillStyle = 'rgba(80,20,15,.55)'; ctx.fillRect(-4, -30, 6, 7); }
  ctx.strokeStyle = o.skin; ctx.lineWidth = 4.2;
  if (o.zombie) { ctx.beginPath(); ctx.moveTo(4, -32); ctx.lineTo(17, -30 + w * 2); ctx.moveTo(-3, -32); ctx.lineTo(12, -27 - w * 2); ctx.stroke(); }
  else {
    const sw = o.atk > 0 ? (1 - o.atk / (o.rate || .5)) * 2.6 - 1.3 : w * .5;
    ctx.beginPath(); ctx.moveTo(-5, -32); ctx.lineTo(-7 - w * 3, -19); ctx.stroke();
    ctx.save(); ctx.translate(5, -32); ctx.rotate(sw); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(3, 12); ctx.stroke();
    weapon(ctx, o.weapon); ctx.restore();
  }
  ctx.fillStyle = o.skin; ctx.beginPath(); ctx.arc(0, -44, 7.5, 0, 7); ctx.fill();
  hair(ctx, o.hairStyle ?? 0, o.hair);
  ctx.fillStyle = o.zombie ? '#e33' : '#1b1612'; ctx.fillRect(3.5, -46, 2, 2);
  ctx.restore();
  const top = c.y - 56 * sc;
  if (o.bar !== undefined && o.bar < 1) { ctx.fillStyle = '#000a'; ctx.fillRect(c.x - 9, top - 4, 18, 3); ctx.fillStyle = '#d33'; ctx.fillRect(c.x - 9, top - 4, 18 * Math.max(0, o.bar), 3); }
  if (o.label) { ctx.font = 'bold 8px sans-serif'; ctx.textAlign = 'center'; ctx.fillStyle = '#000b'; ctx.fillText(o.label, c.x + .7, top - 5.3); ctx.fillStyle = o.labelCol || '#efe4d0'; ctx.fillText(o.label, c.x, top - 6); }
}
function hair(ctx, s, col) {
  ctx.fillStyle = col;
  if (s === 4) return;                                           // лысый
  if (s === 3) { ctx.beginPath(); ctx.arc(0, -45, 7.6, Math.PI * 1.1, Math.PI * 1.95); ctx.fill(); return; }
  ctx.beginPath(); ctx.arc(0, -45.5, 8, Math.PI * .95, Math.PI * 2.08); ctx.fill();
  if (s === 1) { ctx.fillRect(-8, -46, 5, 14); }                   // длинные
  if (s === 2) { ctx.beginPath(); ctx.ellipse(-9, -40, 3, 6, .4, 0, 7); ctx.fill(); }   // хвост
}
function weapon(ctx, w) {
  if (!w || w === 'fists') return;
  ctx.lineWidth = 3;
  const line = (col, a, b) => { ctx.strokeStyle = col; ctx.beginPath(); ctx.moveTo(...a); ctx.lineTo(...b); ctx.stroke(); };
  if (w === 'pistol') { ctx.fillStyle = '#222'; ctx.fillRect(1, 10, 9, 4); }
  else if (w === 'shotgun') { ctx.fillStyle = '#3a2a1e'; ctx.fillRect(-1, 9, 6, 5); ctx.fillStyle = '#333'; ctx.fillRect(4, 10, 14, 3); }
  else if (w === 'crossbow') { ctx.fillStyle = '#5a3d24'; ctx.fillRect(0, 10, 14, 3); line('#333', [12, 5], [12, 18]); }
  else if (w === 'spear') { line('#7a5a3a', [3, 2], [5, 34]); tri(ctx, [3, 34], [7, 34], [5, 41], '#aaa'); }
  else if (w === 'knife') line('#ccc', [3, 12], [4, 20]);
  else if (w === 'machete') line('#ccc', [3, 12], [5, 28]);
  else if (w === 'axe' || w === 'fireaxe') { line('#7a5a3a', [3, 10], [4, 28]); ctx.fillStyle = w === 'axe' ? '#888' : '#c33'; ctx.fillRect(1, 23, 9, 6); }
  else { line('#7a5a3a', [3, 12], [4, 27]); if (w === 'nailbat') { ctx.fillStyle = '#bbb'; for (let k = 0; k < 4; k++) ctx.fillRect(5, 18 + k * 2.5, 3, 1); } }
}
export function drawCar(ctx, c) {
  const v = proj(Math.cos(c.ang), Math.sin(c.ang)), a = Math.atan2(v.y, v.x);
  const d = ['E', 'SE', 'S', 'SW', 'W', 'NW', 'N', 'NE'][((Math.round(a / (Math.PI / 4)) % 8) + 8) % 8], p = proj(c.x, c.y);
  shadow(ctx, p.x, p.y + 2, 22, 10, .3);
  drawFrame(ctx, 'police_' + d, p.x, p.y + 8, 1.45);
}

// ---------- мини-карта ----------
// Карта рисуется в изометрии: тайл → 2×1 пикселя
export function buildMinimap(t, getObj) {
  const c = document.createElement('canvas'); c.width = N * 2; c.height = N; const g = c.getContext('2d');
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const k = idx(i, j), o = getObj(k);
    g.fillStyle = o && o.t === 'b' ? '#3b332d' : o && o.t === 'tree' ? '#3d6a2c' : MAPCOL[t[k]];
    g.fillRect(i - j + N - 1, (i + j) / 2, 2, 1);
  }
  return c;
}
export const grassTint = (i, j, seed) => { const n = fbm(i * 1.7, j * 1.7, seed + 50); return n < .45 ? `rgba(30,50,10,${(.45 - n) * .5})` : `rgba(210,200,90,${(n - .45) * .35})`; };

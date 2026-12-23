// Мир: план местности, рельеф, дороги, растительность, здания, столкновения. Детерминирован: один и тот же при каждом запуске.
import * as THREE from 'three';
import { KIT, U, part, mat, worldMat, depthLeaf } from './gfx.js';

export const SIZE = 480, HALF = SIZE / 2;
export function rng(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const hash = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const vnoise = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); const a = hash(i, j), b = hash(i + 1, j), c = hash(i, j + 1), d = hash(i + 1, j + 1); return a + (b - a) * f + (c - a) * g + (a - b - c + d) * f * g; };
const fbm = (x, y) => vnoise(x, y) * .55 + vnoise(x * 2.1 + 7, y * 2.1) * .3 + vnoise(x * 4.3, y * 4.3 + 3) * .15;
const ss = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// ---------- план: x — восток, z — юг ----------
export const SPAWN = { x: -172, z: -148 };
const ROADS = [   // [ширина, город?, точки]
  [8.5, 0, [[-260, 62], [-200, 58], [-140, 40], [-84, 30], [-30, 24], [30, 20]]], [9, 1, [[30, 20], [80, 20], [130, 20], [190, 20], [214, 20]]], [8.5, 0, [[214, 20], [260, 20]]],
  [8.5, 1, [[100, -112], [100, -50], [100, 20], [100, 78], [100, 118]]], [7.5, 1, [[178, -70], [178, 20], [178, 70]]], [7.5, 1, [[42, -52], [100, -52], [178, -52]]], [7.5, 1, [[42, 20], [42, -20], [42, -52]]],
  [7, 0, [[100, 118], [104, 140], [130, 158], [172, 166]]], [6, 0, [[-84, 30], [-78, 70], [-66, 110], [-58, 136], [-34, 160]]], [7, 0, [[100, -112], [104, -140], [130, -170], [176, -190]]],
];
const TRAILS = [[[-172, -148], [-150, -128], [-122, -112], [-104, -80], [-96, -40], [-90, 0], [-86, 28]], [[-58, 136], [-80, 150], [-108, 150]], [[-104, -80], [-60, -86], [-10, -96], [40, -110], [90, -118]]];
/** Здания: id, тип, x, z, поворот (фасад смотрит на +z при 0), владелец, имя */
export const SITES = [
  ['hut', 'hut', -122, -120, 0, null], ['gas', 'gas', -70, 2, 0, null], ['g_house', 'brickhouse', -104, 12, 0, null],
  // посёлок Заречный (община)
  ['medpoint', 'garage', -44, 128, 270, 'zar', 'Мастерская Заречного'], ['v1', 'house', -78, 128, 90, 'zar'], ['v2', 'house', -88, 108, 90, 'zar'], ['v3', 'hut', -52, 104, 270, 'zar', 'Дом старосты'], ['v4', 'barn', -20, 142, 0, 'zar'], ['v5', 'brickhouse', -48, 172, 180, 'zar'], ['v6', 'church', -74, 158, 90, 'zar'],
  // Северск
  ['shop', 'shop', 62, 4, 0, null], ['flats1', 'flats', 82, -4, 90, null], ['hospital', 'clinic', 120, 2, 0, null, 'Городская больница'], ['garage', 'garage', 62, 37, 180, null], ['flats2', 'panel', 83, 46, 90, null], ['police', 'police', 146, 38, 180, null], ['flats3', 'panel', 118, 46, 270, null], ['shop2', 'shop', 150, 2, 0, null, 'Универсам'], ['flats4', 'flats', 160, -24, 90, null], ['flats5', 'panel', 83, -32, 90, null], ['h1', 'brickhouse', 60, -36, 180, null], ['flats6', 'flats', 124, -36, 180, null], ['h2', 'house', 60, -68, 0, null], ['h3', 'brickhouse', 78, -70, 0, null], ['h4', 'house', 122, -70, 0, null], ['church', 'church', 150, -74, 0, null], ['h5', 'brickhouse', 118, 74, 270, null], ['h6', 'house', 82, 78, 90, null], ['h7', 'house', 118, 98, 270, null], ['h8', 'brickhouse', 82, 102, 90, null], ['flats7', 'flats', 196, 0, 0, null], ['h9', 'house', 194, 40, 180, null], ['h10', 'brickhouse', 160, 58, 90, null],
  // вокзал и торговцы, промзона, биокомбинат
  ['station', 'station', 60, -132, 180, 'vok'], ['vware', 'warehouse', 22, -122, 180, 'vok', 'Депо'], ['ware', 'warehouse', 150, 142, 0, null], ['ware2', 'garage', 196, 150, 270, null], ['lab', 'warehouse', 190, -206, 0, 'gar', 'Биокомбинат'], ['lab2', 'clinic', 160, -208, 0, 'gar', 'Лаборатория'], ['farm', 'barn', -150, 92, 90, null], ['farmh', 'house', -168, 78, 0, null],
];
export const PLACES = { wake: [-172, -148, 'Поляна'], hut: [-122, -118, 'Хижина лесника'], gas: [-70, 6, 'Заправка «Северная»'], medpoint: [-52, 134, 'Посёлок Заречный'], city: [60, 18, 'Въезд в Северск'], hospital: [120, 4, 'Городская больница'], police: [146, 36, 'Отделение полиции'], station: [60, -128, 'Вокзал'], ware: [150, 142, 'Промзона'], lab: [176, -196, 'Биокомбинат'], lake: [-196, 150, 'Озеро'], farm: [-156, 88, 'Ферма'] };
const LAKE = { x: -196, z: 158, r: 34 }; export const WATER_Y = -1.15;

// ---------- маски (0,5 м на точку): R асфальт, G плитка, B грунт; вторая — «плоско» ----------
const RES = 960, toPx = v => (v + HALF) * RES / SIZE;
let mask, flat, splatCanvas;
function smoothPts(pts, step = 3) { const c = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(p[0], 0, p[1])), false, 'centripetal'), n = Math.max(2, Math.round(c.getLength() / step)); return c.getSpacedPoints(n).map(p => [p.x, p.z]); }
export const roads = ROADS.map(([w, town, p]) => ({ w, town, p: smoothPts(p) })), trails = TRAILS.map(p => smoothPts(p, 4));
function paintMasks() {
  const mk = () => { const c = document.createElement('canvas'); c.width = c.height = RES; const g = c.getContext('2d', { willReadFrequently: true }); g.lineCap = g.lineJoin = 'round'; return [c, g]; }, [c, g] = mk(), [cf, f] = mk(), K = RES / SIZE;
  g.fillStyle = f.fillStyle = '#000'; g.fillRect(0, 0, RES, RES); f.fillRect(0, 0, RES, RES); g.globalCompositeOperation = f.globalCompositeOperation = 'lighter';
  const line = (q, pts, w, col, blur = 0) => { q.filter = blur ? `blur(${blur}px)` : 'none'; q.strokeStyle = col; q.lineWidth = w * K; q.beginPath(); pts.forEach((p, i) => q[i ? 'lineTo' : 'moveTo'](toPx(p[0]), toPx(p[1]))); q.stroke(); };
  const rect = (q, x, z, w, d, a, col, blur = 0) => { q.save(); q.filter = blur ? `blur(${blur}px)` : 'none'; q.translate(toPx(x), toPx(z)); q.rotate(-a * Math.PI / 180); q.fillStyle = col; q.fillRect(-w * K / 2, -d * K / 2, w * K, d * K); q.restore(); };
  for (const r of roads) { if (r.town) line(g, r.p, r.w + 6.4, '#00ff00', .8); else line(g, r.p, r.w + 2.6, '#0000c0', 2); line(f, r.p, r.w + 22, '#fff', 10); }
  for (const r of roads) line(g, r.p, r.w, '#ff0000', .6);
  for (const t of trails) { line(g, t, 2.2, '#0000aa', 2); line(f, t, 9, '#777', 7); }
  for (const [, type, x, z, a] of SITES) { const m = KIT[type], town = x > 34 && x < 214 && z > -88 && z < 118 && type !== 'house', w = m.w + 5, d = m.d + 5; rect(f, x, z, w + 14, d + 14, a, '#fff', 8); const s = Math.sin(a * Math.PI / 180), k = Math.cos(a * Math.PI / 180), o = type === 'gas' ? 7 : 2.5; rect(g, x + s * o, z + k * o, w + (type === 'gas' ? 14 : 2), d + (type === 'gas' ? 14 : 4), a, town || /gas|warehouse|garage|clinic|station|shop/.test(type) ? '#00d800' : '#0000b0', 3); }
  rect(g, 150, 128, 60, 30, 0, '#00e000', 4); rect(f, 150, 130, 80, 60, 0, '#fff', 8); rect(g, 176, -186, 70, 26, 0, '#00e000', 5); rect(f, 176, -196, 90, 60, 0, '#fff', 8); line(f, [[-60, -154.5], [240, -154.5]], 26, '#fff', 8); line(g, [[-60, -152], [240, -152]], 6.5, '#0000ff', 2); line(g, [[-48, -157.6], [-12, -157.6]], 6, '#0000ff', 2); line(g, [[72, -157.6], [144, -157.6]], 6, '#0000ff', 2); rect(g, 52, -143, 62, 8, 0, '#00ff00', 1); rect(f, 60, 30, 330, 210, 0, '#666', 30); rect(f, -60, 134, 90, 90, 0, '#777', 14);
  const s = f.createRadialGradient(toPx(SPAWN.x), toPx(SPAWN.z), 0, toPx(SPAWN.x), toPx(SPAWN.z), 26); s.addColorStop(0, '#fff'); s.addColorStop(1, '#0000'); f.filter = 'none'; f.fillStyle = s; f.fillRect(toPx(SPAWN.x) - 30, toPx(SPAWN.z) - 30, 60, 60);
  mask = g.getImageData(0, 0, RES, RES).data; flat = f.getImageData(0, 0, RES, RES).data; splatCanvas = c;
}
const px = (arr, x, z, ch) => { const u = Math.min(RES - 1.01, Math.max(0, toPx(x))), v = Math.min(RES - 1.01, Math.max(0, toPx(z))), i = u | 0, j = v | 0, f = u - i, g = v - j, q = (a, b) => arr[(b * RES + a) * 4 + ch]; return ((q(i, j) * (1 - f) + q(i + 1, j) * f) * (1 - g) + (q(i, j + 1) * (1 - f) + q(i + 1, j + 1) * f) * g) / 255; };
export const ground = (x, z) => ({ road: px(mask, x, z, 0), slab: px(mask, x, z, 1), dirt: px(mask, x, z, 2) });
export const isFree = (x, z, m = .12) => px(mask, x, z, 0) < m && px(mask, x, z, 1) < m && px(mask, x, z, 2) < m + .15;
const wild = (x, z) => ss(.42, .56, fbm(x * .013 + 40, z * .013 + 9) + (x < 20 ? .1 : -.02) - (Math.hypot(x - SPAWN.x, z - SPAWN.z) < 9 ? 1 : 0) - (x > 34 && x < 214 && z > -90 && z < 120 ? .5 : 0) - (Math.hypot(x + 60, z - 138) < 52 ? .5 : 0));
export function heightAt(x, z) {
  const f = px(flat, x, z, 0), e = Math.max(0, Math.max(Math.abs(x), Math.abs(z)) - 222) * .16, l = Math.hypot((x - LAKE.x) * .82, z - LAKE.z), lk = 1 - ss(LAKE.r * .55, LAKE.r * 1.25, l + (vnoise(x * .08, z * .08) - .5) * 9);
  let h = ((fbm(x * .016, z * .016) - .36) * 9 + (vnoise(x * .11, z * .11) - .5) * .7) * (1 - Math.min(1, f * 1.1)); h = h * (1 - lk) - 3.4 * lk; return h + e * (1 - f);
}

// ---------- столкновения ----------
const CELL = 8, grid = new Map(), key = (i, j) => i * 4096 + j;
export function addCollider(c) {   // {x,z,r} или {x,z,w,d,a}
  const R = c.r || Math.hypot(c.w, c.d) / 2; c.R = R; c.cells = []; if (c.w) { c.s = Math.sin(c.a || 0); c.k = Math.cos(c.a || 0); }
  for (let i = Math.floor((c.x - R) / CELL); i <= Math.floor((c.x + R) / CELL); i++) for (let j = Math.floor((c.z - R) / CELL); j <= Math.floor((c.z + R) / CELL); j++) { const k = key(i + 512, j + 512); (grid.get(k) || grid.set(k, []).get(k)).push(c); c.cells.push(k); } return c;
}
export function removeCollider(c) { for (const k of c.cells || []) { const a = grid.get(k), i = a.indexOf(c); if (i >= 0) a.splice(i, 1); } c.cells = []; }
export const buildings = [];
const pushBox = (o, r, x0, z0, x1, z1) => { const cx = Math.max(x0, Math.min(o.x, x1)), cz = Math.max(z0, Math.min(o.z, z1)); let dx = o.x - cx, dz = o.z - cz, d = dx * dx + dz * dz; if (d >= r * r) return false; if (d > 1e-8) { d = Math.sqrt(d); o.x = cx + dx / d * r; o.z = cz + dz / d * r; } else { const a = o.x - x0, b = x1 - o.x, c = o.z - z0, e = z1 - o.z, m = Math.min(a, b, c, e); if (m === a) o.x = x0 - r; else if (m === b) o.x = x1 + r; else if (m === c) o.z = z0 - r; else o.z = z1 + r; } return true; };
const _l = { x: 0, z: 0 };
/** Выталкивает круг (p.x, p.z, r) из препятствий. skip — свой коллайдер. Возвращает true при касании. */
export function collide(p, r, skip) {
  let hit = false; for (let it = 0; it < 2; it++) {
    for (const c of grid.get(key(Math.floor(p.x / CELL) + 512, Math.floor(p.z / CELL) + 512)) || []) {
      if (c === skip || c.off || c.gate && skip === 'me') continue; const dx = p.x - c.x, dz = p.z - c.z; if (c.r) { const R = c.r + r, d = dx * dx + dz * dz; if (d < R * R && d > 1e-8) { const q = R / Math.sqrt(d); p.x = c.x + dx * q; p.z = c.z + dz * q; hit = true; } }
      else { _l.x = dx * c.k - dz * c.s; _l.z = dx * c.s + dz * c.k; if (pushBox(_l, r, -c.w / 2, -c.d / 2, c.w / 2, c.d / 2)) { p.x = c.x + _l.x * c.k + _l.z * c.s; p.z = c.z - _l.x * c.s + _l.z * c.k; hit = true; } }
    }
    for (const b of buildings) { const dx = p.x - b.x, dz = p.z - b.z; if (dx * dx + dz * dz > b.R * b.R) continue; b.toLocal(p.x, p.z, _l); let h = false; for (const w of b.m.walls) if (pushBox(_l, r, w[0], w[1], w[2], w[3])) h = true; if (h) { b.toWorld(_l.x, _l.z, p); hit = true; } }
  }
  const lim = HALF - 8; p.x = Math.max(-lim, Math.min(lim, p.x)); p.z = Math.max(-lim, Math.min(lim, p.z)); return hit;
}
/** Есть ли прямая видимость (для выстрелов и слуха). */
export function clear(ax, az, bx, bz) { const n = Math.ceil(Math.hypot(bx - ax, bz - az) / .45), q = {}; for (let i = 1; i < n; i++) { q.x = ax + (bx - ax) * i / n; q.z = az + (bz - az) * i / n; for (const b of buildings) { if ((q.x - b.x) ** 2 + (q.z - b.z) ** 2 > b.R * b.R) continue; b.toLocal(q.x, q.z, _l); for (const w of b.m.walls) if ((w[2] - w[0] < .4 || w[3] - w[1] < .4) && _l.x > w[0] && _l.x < w[2] && _l.z > w[1] && _l.z < w[3]) return false; } } return true; }
export const buildingAt = (x, z, pad = 0) => buildings.find(b => { b.toLocal(x, z, _l); return Math.abs(_l.x) < b.m.w / 2 + pad && Math.abs(_l.z) < b.m.d / 2 + pad; });

// ---------- здание ----------
export class Building {
  constructor([id, type, x, z, deg, owner, name]) {
    Object.assign(this, { id, type, x, z, deg, owner, m: KIT[type], level: 1, cond: owner ? 85 : 45 + Math.floor(hash(x, z) * 25), name: name || KIT[type].title, looted: {} }); const a = this.a = deg * Math.PI / 180; this.s = Math.sin(a); this.k = Math.cos(a); this.R = Math.hypot(this.m.w, this.m.d) / 2 + 1.2; this.y = heightAt(x, z);
    const g = this.obj = new THREE.Group(); g.position.set(x, this.y, z); g.rotation.y = a; this.mat = worldMat({ cut: 1, std: { side: THREE.DoubleSide } }); this.shell = part(type, this.mat); this.roof = part(type + '_roof', this.mat); g.add(this.shell, this.roof); if (KIT[type + '_canopy']) { this.canopy = part(type + '_canopy', this.mat); g.add(this.canopy); } this.refresh(); g.updateMatrixWorld(true);
  }
  toLocal(x, z, o) { const dx = x - this.x, dz = z - this.z; o.x = dx * this.k - dz * this.s; o.z = dx * this.s + dz * this.k; return o; }
  toWorld(x, z, o) { o.x = this.x + x * this.k + z * this.s; o.z = this.z - x * this.s + z * this.k; return o; }
  get doors() { return this._d ||= this.m.doors.map(d => { const p = this.toWorld(d[0], d[1], {}), c = this.toWorld(0, 0, {}), out = this.toWorld(d[0] + Math.sign(d[0]) * (Math.abs(d[0]) > this.m.w / 2 - .3 ? 1.3 : 0), d[1] + Math.sign(d[1]) * (Math.abs(d[1]) > this.m.d / 2 - .3 ? 1.3 : 0), {}), inn = { x: 2 * p.x - out.x, z: 2 * p.z - out.z }; return { ...p, w: d[2], out, inn }; }); }
  get spots() { return this._s ||= this.m.loot.map((l, i) => ({ ...this.toWorld(l[0], l[1], {}), kind: l[2], i, b: this })); }
  refresh() {   // внешний вид по уровню и состоянию
    for (const n of [2, 3]) { const k = 'up' + n; if (this.level >= n && !this[k]) { this[k] = part(`${this.type}_${k}`, this.mat); this.obj.add(this[k]); this[k].updateMatrixWorld(true); } else if (this.level < n && this[k]) { this[k].removeFromParent(); this[k] = null; } }
    const u = this.mat.userData.u; u.uDamage.value = Math.max(0, 1 - this.cond / 100) * .8; u.uLit.value = this.owner ? .85 : hash(this.x * 1.7, this.z) > .72 ? .16 : 0;
  }
  setInside(on) { this.roof.visible = !on; if (this.up3) this.up3.visible = !on; this.roof.castShadow = true; this.mat.userData.u.uCut.value = on ? 1 : 0; if (this.canopy) this.canopy.visible = !this.under; }
  get lights() { return this.owner ? this._li ||= [...(this.m.lights || []), ...(this.level > 1 ? this.m.lights2 || [] : [])].map(l => ({ ...this.toWorld(l[0], l[2], {}), y: this.y + l[1], power: 22, range: 11, always: 1 })) : []; }
}

// ---------- рельеф: один материал со смешиванием пяти покрытий, границами владений и мокрым асфальтом ----------
export const zones = { value: Array.from({ length: 24 }, () => new THREE.Vector4(0, 0, 0, -1)) }, zoneN = { value: 0 }, zoneCol = { value: [new THREE.Color('#ffa54a'), new THREE.Color('#6fd08a'), new THREE.Color('#6fb4e8'), new THREE.Color('#e0503c')] };
export const myc = { value: Array.from({ length: 24 }, () => new THREE.Vector4(0, 0, 0, 0)) }, mycN = { value: 0 };
function terrainMat() {
  const t = new THREE.CanvasTexture(splatCanvas); t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 4; const m = new THREE.MeshStandardMaterial({ roughness: 1 });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uCol: U.uCol, uNrm: U.uNrm, uTime: U.uTime, uWet: U.uWet, uAsh: U.uAsh, uNight: U.uNight, uMyc: myc, uMycN: mycN, uMask: { value: t }, uZones: zones, uZoneN: zoneN, uZoneCol: zoneCol });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aWild; varying float vWild; varying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = (modelMatrix * vec4(position, 1.)).xyz; vWild = aWild;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      precision highp sampler2DArray; uniform sampler2DArray uCol, uNrm; uniform sampler2D uMask; uniform float uTime, uWet, uAsh, uNight; uniform vec4 uMyc[24]; uniform int uMycN; uniform vec4 uZones[24]; uniform int uZoneN; uniform vec3 uZoneCol[4]; varying float vWild; varying vec3 vW;
      float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
      float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }
      void lay(inout vec3 c, inout vec3 n, float k, float l, float sc) { if (k > .004) { vec2 u = vW.xz * vec2(1., -1.) / sc; c = mix(c, textureGrad(uCol, vec3(u, l), dX / sc, dY / sc).rgb, k); n = mix(n, textureGrad(uNrm, vec3(u, l), dX / sc, dY / sc).xyz * 2. - 1., k); } }`.replace('void lay(', 'vec2 dX, dY;\n void lay('))
      .replace('#include <map_fragment>', `dX = dFdx(vW.xz * vec2(1., -1.)); dY = dFdy(vW.xz * vec2(1., -1.)); vec4 mk = texture2D(uMask, vW.xz / ${SIZE}. + .5); float n1 = vn(vW.xz * .8), n2 = vn(vW.xz * 3.3), n3 = vn(vW.xz * .045), nn = (n1 * .6 + n2 * .4 - .5);
      vec3 c = vec3(0.), tn = vec3(0., 0., 1.); lay(c, tn, 1., 14., 4.); lay(c, tn, smoothstep(.32, .68, vWild + nn * .5), 15., 4.); float kd = smoothstep(.34, .62, mk.b + nn * .55); lay(c, tn, kd, 16., 3.); c *= mix(vec3(1.), vec3(.7, .62, .52), kd); c *= .78 + .5 * n3 + .12 * nn; float under = c.g;
      float ks = smoothstep(.42, .52, mk.g + nn * .42), kr = smoothstep(.46, .53, mk.r + nn * .16); lay(c, tn, ks, 13., 3.4); lay(c, tn, kr, 12., 4.); c *= mix(1., .82, ks * (1. - kr)); float hard = max(ks, kr); c *= mix(1., .82 + .36 * vn(vW.xz * .21), hard); c = mix(c, c * vec3(.62, .58, .52), hard * smoothstep(.62, .8, vn(vW.xz * .5 + 9.)) * .6); if (kr > .5) c = mix(c, vec3(.03), smoothstep(.72, .8, vn(vW.xz * .33 + 31.)) * .35);
      float edge = smoothstep(.02, .1, abs(mk.r + nn * .16 - .495)); c *= mix(.62, 1., max(edge, 1. - step(.25, mk.r)));
      diffuseColor.rgb = c * 1.08; float puddle = hard * smoothstep(.62, .7, vn(vW.xz * .16 + 4.) + nn * .1); float rgh = mix(.96, .1, puddle * (.35 + .65 * uWet)); diffuseColor.rgb *= 1. - puddle * .45; tn = mix(tn, vec3(0., 0., 1.), puddle);
      vec3 emi = vec3(0.); float my = 0., ml = 99.; for (int i = 0; i < 24; i++) { if (i >= uMycN) break; float l = length(vW.xz - uMyc[i].xy); my = max(my, 1. - smoothstep(uMyc[i].z * .5, uMyc[i].z, l + nn * 5.)); ml = min(ml, l); }
      if (my > .01) { float v1 = abs(vn(vW.xz * .5 + n1 * .8) - .5), v2 = abs(vn(vW.xz * 1.6 + 7.) - .5); float vein = max(1. - smoothstep(.01, .034, v1), .75 * (1. - smoothstep(.01, .055, v2))) * my; diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * .35 + vec3(.035, .032, .036), my * .85); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.4, .38, .34), vein * .8); emi += vec3(.3, .4, .13) * vein * (.12 + .5 * uNight) * (.55 + .45 * sin(uTime * 1.4 - ml * .8)); rgh = mix(rgh, .7, my); }
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.17, .163, .158) * (.75 + .5 * n1), uAsh * (.62 + .3 * n2)); if (uZoneN > 0) for (int o = 0; o < 4; o++) { float d = 1e3; for (int i = 0; i < 24; i++) { if (i >= uZoneN) break; if (int(uZones[i].w + .5) != o) continue; float e = length(vW.xz - uZones[i].xy) - uZones[i].z; float h = clamp(.5 + .5 * (d - e) / 9., 0., 1.); d = mix(d, e, h) - 9. * h * (1. - h); } if (d < 3.) { float a = atan(vW.z, vW.x); float ln = exp(-d * d * 9.), gl = exp(-abs(d) * 1.1) * .28, dash = .65 + .35 * smoothstep(-.2, .2, sin((vW.x + vW.z) * 2.2 - uTime * 1.6)); emi += uZoneCol[o] * (ln * dash * .85 + gl * step(d, .3)); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * (uZoneCol[o] * .5 + .75), step(d, 0.) * .22); } }`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = rgh;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize(normal + (viewMatrix * vec4(tn.x, 0., -tn.y, 0.)).xyz * .85);').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += emi;');
  }; return m;
}

function terrain(scene) {
  const C = 48, S = 2, n = C / S, m = terrainMat(), E = HALF + C;
  for (let cx = -E; cx < E; cx += C) for (let cz = -E; cz < E; cz += C) {
    const P = [], N = [], W = [], I = []; for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { const x = cx + i * S, z = cz + j * S, h = heightAt(x, z); P.push(x, h, z); const nx = heightAt(x - 1, z) - heightAt(x + 1, z), nz = heightAt(x, z - 1) - heightAt(x, z + 1), l = Math.hypot(nx, 2, nz); N.push(nx / l, 2 / l, nz / l); W.push(Math.min(1, wild(x, z) + (h < WATER_Y + .7 ? 1 : 0))); if (i < n && j < n) { const a = j * (n + 1) + i; I.push(a, a + n + 1, a + 1, a + 1, a + n + 1, a + n + 2); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('aWild', new THREE.Float32BufferAttribute(W, 1)); g.setIndex(I); const q = new THREE.Mesh(g, m); q.receiveShadow = true; q.matrixAutoUpdate = false; scene.add(q);
  }
  const w = new THREE.Mesh(new THREE.CircleGeometry(LAKE.r * 1.9, 48).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#1d3538', roughness: .08, metalness: .2, transparent: true, opacity: .86 })); w.position.set(LAKE.x, WATER_Y, LAKE.z); w.receiveShadow = true;
  w.material.onBeforeCompile = s => { s.uniforms.uTime = U.uTime; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = (modelMatrix * vec4(position, 1.)).xyz;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; uniform float uTime;').replace('#include <normal_fragment_maps>', 'vec2 q = vW.xz; normal = normalize(normal + (viewMatrix * vec4(sin(q.x * 1.7 + uTime) * .05 + sin(q.y * 3.1 - uTime * 1.3) * .04, 0., cos(q.y * 1.9 + uTime * .8) * .05 + sin(q.x * 4.3 + q.y * 2. + uTime) * .03, 0.)).xyz);'); }; scene.add(w);
}

// ---------- разметка, бордюры ----------
const nearOther = (r, x, z, pad) => roads.some(o => o !== r && o.p.some(p => (p[0] - x) ** 2 + (p[1] - z) ** 2 < (o.w / 2 + pad) ** 2));
function roadDetails(scene) {
  const P = [], C = [], I = [], cu = { P: [], N: [], I: [] }, quad = (a, b, w, col, y = .035) => { const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, nx = -dz / l * w / 2, nz = dx / l * w / 2, i = P.length / 3; for (const [x, z] of [[a[0] + nx, a[1] + nz], [a[0] - nx, a[1] - nz], [b[0] - nx, b[1] - nz], [b[0] + nx, b[1] + nz]]) { P.push(x, heightAt(x, z) + y, z); C.push(...col); } I.push(i, i + 2, i + 1, i, i + 3, i + 2); };
  const Y = [.72, .5, .1], Wt = [.72, .72, .68];
  for (const r of roads) {
    let acc = 0; const off = (i, d) => { const a = r.p[Math.max(0, i - 1)], b = r.p[Math.min(r.p.length - 1, i + 1)], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz); return [r.p[i][0] - dz / l * d, r.p[i][1] + dx / l * d]; };
    for (let i = 0; i < r.p.length - 1; i++) {
      const [x, z] = r.p[i], x2 = nearOther(r, x, z, 1.5) || nearOther(r, ...r.p[i + 1], 1.5); acc++; if (x2) continue; if (r.town && i > 1 && i < r.p.length - 3 && (nearOther(r, ...r.p[i + 2], 1.5) || nearOther(r, ...r.p[i - 1], 1.5))) { const a = r.p[i], b = r.p[i + 1], dx = (b[0] - a[0]), dz = (b[1] - a[1]), l = Math.hypot(dx, dz); for (let k = -r.w / 2 + .6; k < r.w / 2 - .3; k += .95) quad([a[0] - dz / l * k, a[1] + dx / l * k], [b[0] - dz / l * k, b[1] + dx / l * k], .5, Wt); continue; }
      if (r.w > 8) { quad(off(i, .14), off(i + 1, .14), .1, Y); quad(off(i, -.14), off(i + 1, -.14), .1, Y); } else if (r.w > 6.5 && acc % 2) quad(off(i, 0), off(i + 1, 0), .13, Wt); if (!r.town && r.w > 7) for (const s of [1, -1]) quad(off(i, s * (r.w / 2 - .5)), off(i + 1, s * (r.w / 2 - .5)), .11, Wt); else if (r.w > 8 && acc % 2) for (const s of [1, -1]) quad(off(i, s * r.w * .27), off(i + 1, s * r.w * .27), .1, Wt);
      if (r.town) for (const s of [1, -1]) { if (hash(x, z + s) > .94) continue; const d = s * (r.w / 2 + .05), e = s * (r.w / 2 + .3), a = off(i, d), b = off(i + 1, d), a2 = off(i, e), b2 = off(i + 1, e); if (nearOther(r, ...a, .4) || nearOther(r, ...b, .4)) continue; const ya = heightAt(...a), yb = heightAt(...b), n = [a[0] - a2[0], a[1] - a2[1]], l = Math.hypot(...n), k = cu.P.length / 3; const f = s > 0; for (const [p, y, N] of [[a, ya - .05, [n[0] / l, 0, n[1] / l]], [b, yb - .05, [n[0] / l, 0, n[1] / l]], [b, yb + .15, [n[0] / l, .3, n[1] / l]], [a, ya + .15, [n[0] / l, .3, n[1] / l]], [a, ya + .15, [0, 1, 0]], [b, yb + .15, [0, 1, 0]], [b2, yb + .15, [0, 1, 0]], [a2, ya + .15, [0, 1, 0]], [a2, ya + .15, [-n[0] / l, 0, -n[1] / l]], [b2, yb + .15, [-n[0] / l, 0, -n[1] / l]], [b2, yb - .05, [-n[0] / l, 0, -n[1] / l]], [a2, ya - .05, [-n[0] / l, 0, -n[1] / l]]]) { cu.P.push(p[0], y, p[1]); cu.N.push(...N); } for (const q of [0, 4, 8]) f ? cu.I.push(k + q, k + q + 2, k + q + 1, k + q, k + q + 3, k + q + 2) : cu.I.push(k + q, k + q + 1, k + q + 2, k + q, k + q + 2, k + q + 3); }
    }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(P.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); g.setIndex(I);
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .9, transparent: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, side: THREE.DoubleSide, depthWrite: false });
  m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = position;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); } float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }').replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.a = .8 * smoothstep(.3, .55, vn(vW.xz * 1.1) * .55 + vn(vW.xz * 7.) * .45) * (.6 + .4 * vn(vW.xz * 19.));'); };
  const q = new THREE.Mesh(g, m); q.receiveShadow = true; q.renderOrder = 1; scene.add(q);
  const c = new THREE.BufferGeometry(); c.setAttribute('position', new THREE.Float32BufferAttribute(cu.P, 3)); c.setAttribute('normal', new THREE.Float32BufferAttribute(cu.N, 3)); c.setIndex(cu.I); const cm = new THREE.Mesh(c, new THREE.MeshStandardMaterial({ color: '#8f8a80', roughness: .95, side: THREE.DoubleSide })); cm.receiveShadow = true; scene.add(cm);
}

// ---------- россыпь: одинаковые предметы кусков карты рисуются одним вызовом ----------
const CH = 40, _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
export const nodes = new Map();        // ресурсы: дерево, камень, куст, машина, мусор …
const batch = new Map();
let uid = 0;
/** Ставит деталь. o: {a, s, col, kind, hp, ck: материал, tilt} */
function put(name, x, z, o = {}) {
  const k = KIT[name], mk = o.mat || 'prop', id = `${name}|${mk}|${Math.floor(x / CH)}|${Math.floor(z / CH)}`, b = batch.get(id) || batch.set(id, { name, mk, L: [] }).get(id), a = o.a ?? 0, s = o.s ?? 1; const e = { x, z, y: o.y ?? heightAt(x, z), a, s, col: o.col, b, i: b.L.length, tilt: o.tilt }; b.L.push(e);
  if (!o.ghost) { if (k.box) e.c = addCollider({ x: x + (k.box[2] || 0) * Math.sin(a) * s, z: z + (k.box[2] || 0) * Math.cos(a) * s, w: k.box[0] * s, d: k.box[1] * s, a, h: k.sz[1] }); else if (k.r) e.c = addCollider({ x, z, r: k.r * s, h: k.sz[1] }); else if (k.L) e.c = addCollider({ x, z, w: k.W, d: k.L, a, h: 1.6 }); }
  if (o.kind) { const n = { id: ++uid, x, z, kind: o.kind, name, hp: o.hp ?? 3, max: o.hp ?? 3, e, r: e.c ? e.c.R : .5 }; e.node = n; nodes.set(n.id, n); if (e.c) e.c.node = n; }
  return e;
}
const setM = (e, k = 1, fall = 0) => { _q.setFromAxisAngle(UP, e.a); if (fall || e.tilt) _q.multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), fall || e.tilt)); _m.compose(_p.set(e.x, e.y, e.z), _q, _s.setScalar(Math.max(.0001, e.s * k))); e.b.mesh.setMatrixAt(e.i, _m); e.b.mesh.instanceMatrix.needsUpdate = true; };
export const transformNode = (n, k, fall) => setM(n.e, k, fall);
export function hideNode(n) { setM(n.e, 0); if (n.e.c) n.e.c.off = true; n.gone = true; }
export function showNode(n) { setM(n.e, 1); if (n.e.c) n.e.c.off = false; n.gone = false; n.hp = n.max; }
const wreckMat = worldMat({ car: 1 }); wreckMat.userData.u.uDamage.value = .62; const goodMat = worldMat({ car: 1 }); goodMat.userData.u.uDamage.value = .2;
const special = { wreck: wreckMat, good: goodMat };
function flush(scene) {
  for (const b of batch.values()) { const m = special[b.mk] || mat(b.mk), me = b.mesh = new THREE.InstancedMesh(KIT[b.name].g, m, b.L.length); me.castShadow = b.name !== 'grass' && !b.name.startsWith('debris'); me.receiveShadow = true; if (b.mk === 'leaf') me.customDepthMaterial = depthLeaf(); const cols = b.L.some(e => e.col); b.L.forEach((e, i) => { setM(e); if (cols) me.setColorAt(i, _c.set(e.col || '#ffffff')); }); me.computeBoundingSphere(); me.matrixAutoUpdate = false; scene.add(me); }
}
const _c = new THREE.Color();

export const RAIL_GAPS = [[-6, 6], [78, 90], [138, 150], [198, 210]], RAIL_Z = -152;
export const lamps = [];   // {x,y,z}
function populate() {
  const r = rng(77), pick = a => a[r() * a.length | 0], R = (a, b) => a + (b - a) * r(), far = (x, z, d) => !buildings.some(b => { b.toLocal(x, z, _l); return Math.abs(_l.x) < b.m.w / 2 + d && Math.abs(_l.z) < b.m.d / 2 + d + (b.type === 'gas' && _l.z > 0 ? 8 : 0); }) && !(Math.abs(z + 154.5) < 8 && x > -66), occ = []; const ok = (x, z, d) => far(x, z, 1.2) && !occ.some(o => (o[0] - x) ** 2 + (o[1] - z) ** 2 < (o[2] + d) ** 2) && (occ.push([x, z, d]), true);
  // --- город: фонари, машины, мусор
  for (const rd of roads) {
    const n = rd.p.length; for (let i = 2; i < n - 2; i++) {
      const [x, z] = rd.p[i], [x2, z2] = rd.p[i + 1], a = Math.atan2(x2 - x, z2 - z), nx = Math.cos(a), nz = -Math.sin(a), s = i % 2 ? 1 : -1;
      if (rd.town && i % 8 === 3 && !nearOther(rd, x, z, 3)) { const d = s * (rd.w / 2 + .7), X = x + nx * d, Z = z + nz * d; if (far(X, Z, .4)) { occ.push([X, Z, .5]); put('lamp', X, Z, { a: a - s * Math.PI / 2 }); lamps.push({ x: X - nx * s * 1.4, y: heightAt(X, Z) + 5.9, z: Z - nz * s * 1.4, power: 60, range: 17, on: hash(X, Z) > .45, flick: hash(Z, X) > .75 }); } }
      if (!rd.town && rd.w > 8 && i % 9 === 4) { const d = rd.w / 2 + 2.6; put('pole', x + nx * d, z + nz * d, { a }); }
      if (r() < (rd.town ? .17 : .045)) { const d = s * R(rd.w * .16, rd.w * .4), X = x + nx * d, Z = z + nz * d; if (ok(X, Z, 3.2)) { const t = pick(['sedan', 'sedan', 'wagon', 'van', 'pickup', 'police', 'sedan', 'truck', 'bus']), big = t === 'bus' || t === 'truck'; if (big && r() < .45) continue; const A = a + (s > 0 ? 0 : Math.PI) + R(-.35, .35) * (r() < .4 ? 3 : 1), col = pick(['#b8382c', '#3f6a94', '#d8d4c8', '#c89a34', '#5a7a5a', '#8a8d92', '#2f3338', '#a86a3a']); put('car_' + t, X, Z, { a: A, col: /sedan|wagon/.test(t) ? col : 0, mat: 'wreck', kind: 'wreck', hp: 4 }); const k = KIT['car_' + t]; for (const wz of k.wz) for (const sx of [1, -1]) if (r() < .85) put(k.wr > .43 ? 'wheel_big' : 'wheel', X + Math.sin(A) * wz + Math.cos(A) * sx * k.wx, Z + Math.cos(A) * wz - Math.sin(A) * sx * k.wx, { a: A, y: heightAt(X, Z) + k.wr, ghost: 1 }); } }
      if (rd.town && r() < .5) { const d = s * R(rd.w * .3, rd.w / 2 + 2.6); put('debris' + (1 + (r() * 3 | 0)), x + nx * d, z + nz * d, { a: R(0, 6.3), ghost: 1 }); }
      if (rd.town && r() < .1) { const d = s * (rd.w / 2 + R(1.4, 2.8)), X = x + nx * d, Z = z + nz * d; if (ground(X, Z).road < .1 && ok(X, Z, 1.6)) put(pick(['rubble1', 'rubble1', 'rubble2', 'barrels', 'bench', 'dumpster']), X, Z, { a: a - s * Math.PI / 2, kind: 'trash', hp: 1 }); }
    }
  }
  const fix = (n, x, z, deg = 0, o = {}) => { occ.push([x, z, 2.4]); return put(n, x, z, { a: deg * Math.PI / 180, ...o }); };
  fix('busstop', 72, 27.2, 180); fix('busstop', -90, 38, 170); fix('billboard', -128, 28, 150); fix('billboard', 24, 34, 200); fix('sign_road', -40, 16, -80); fix('watertower', 22, -20); fix('sign_stop', 93.6, 12.5, 90); fix('sign_stop', 172, 12.5, 90);
  for (const [x, z, a] of [[128, 120, 0], [135, 120, 4], [128, 122.8, 0], [172, 128, 90], [172, 121, 88], [130, 156, 12]]) fix('container', x, z, a, { col: pick(['#b8482c', '#3f6a94', '#c8862e', '#6a7a5a']), kind: 'crate', hp: 1 });
  for (const [x, z, a] of [[30, 16, 90], [30, 20, 84], [30, 24.5, 96], [214, 17, 90], [214, 22, 85]]) fix('jersey', x, z, a);
  for (let x = -54; x < 236; x += 12) if (!RAIL_GAPS.some(g => g.includes(x))) put('rail', x, -152, { a: Math.PI / 2, ghost: 1 }); for (const x of [-42, -30, -18, 78, 90, 102, 114, 126, 138]) put('rail', x, -157.6, { a: Math.PI / 2, ghost: 1 }); for (const x of [-40, -26, 96, 110, 124]) fix('wagon', x, -157.6, 90, { kind: 'crate', hp: 1, y: heightAt(x, -157.6) + .2 });
  for (const [x, z] of [[205, -214], [210, -208], [203, -207]]) fix('silo', x + 8, z); fix('barrels', 178, -194); fix('barrels', 171, -196, 40);
  for (let i = 0; i < 9; i++) { fix('fence_net', 128 + i * 3 - 6, 159, 0); fix('fence_net', 150 + i * 3, -182 + 0, 0); }
  for (const b of buildings) { if (b.type === 'house' || b.type === 'brickhouse' || b.type === 'barn') { const W = b.m.w / 2 + 4, D = b.m.d / 2 + 3.6, q = {}; for (let x = -W + 1.5; x < W; x += 3) { if (r() < .85) { b.toWorld(x, -D, q); if (isFree(q.x, q.z, .4)) put('fence_wood', q.x, q.z, { a: b.a }); } } for (let z = -D + 1.5; z < D - 1; z += 3) for (const s of [1, -1]) if (r() < .8) { b.toWorld(s * W, z, q); if (isFree(q.x, q.z, .4) && far(q.x, q.z, .5)) put('fence_wood', q.x, q.z, { a: b.a + Math.PI / 2 }); } }
    if (r() < .7) { const q = b.toWorld(b.m.w / 2 + 1.4, R(-2, 2), {}); if (ok(q.x, q.z, 1)) put(pick(['dumpster', 'barrels', 'rubble1']), q.x, q.z, { a: b.a + Math.PI / 2, kind: 'trash', hp: 1 }); } }
  // --- природа
  for (let gx = -HALF - 40; gx < HALF + 40; gx += 4.4) for (let gz = -HALF - 40; gz < HALF + 40; gz += 4.4) {
    const x = gx + R(-1.9, 1.9), z = gz + R(-1.9, 1.9), out = Math.max(Math.abs(x), Math.abs(z)) > HALF - 6, w = out ? 1 : wild(x, z), h = heightAt(x, z); if (h < WATER_Y + .25 || !out && (!isFree(x, z) || !far(x, z, 2.6)) || Math.abs(z + 154.5) < 8.5 && x > -66) continue;
    const town = x > 34 && x < 214 && z > -90 && z < 120, q = r();
    if (q < w * .62) { const con = fbm(x * .02 + 3, z * .02) > .44, t = con ? pick(['pine1', 'pine2', 'pine3', 'pine1', 'pine2', 'birch1', 'dead1']) : pick(['birch1', 'birch2', 'oak1', 'birch2', 'pine3', 'pine1', 'dead2']); put(t, x, z, { a: R(0, 6.3), s: R(.78, 1.18), mat: 'leaf', kind: out ? 0 : 'tree', hp: 4, col: `hsl(${R(20, 50)},${con ? 8 : 18}%,${R(80, 97)}%)` }); if (r() < .35 && !out) put(pick(['bush1', 'bush2', 'mushroom']), x + R(-1.8, 1.8), z + R(-1.8, 1.8), { a: R(0, 6), s: R(.7, 1.1), mat: 'leaf', ghost: 1 }); }
    else if (q < w * .62 + .035) put(pick(['rock1', 'rock2', 'rock1', 'rock4', 'rock3']), x, z, { a: R(0, 6), s: R(.8, 1.2), kind: 'rock', hp: 4 }); else if (q < w * .62 + .075 && !out) put(pick(['berry', 'log', 'stump', 'berry', 'bush2', 'mushroom']), x, z, { a: R(0, 6), mat: 'leaf', s: R(.85, 1.15), }).name = 0; else if (town && q > .93) put(pick(['oak1', 'birch1', 'bush2', 'bush1', 'birch2']), x, z, { a: R(0, 6), s: R(.6, .9), mat: 'leaf', kind: 'tree', hp: 4 });
  }
  for (const b of batch.values()) if (b.name === 'berry' || b.name === 'log' || b.name === 'mushroom') for (const e of b.L) if (!e.node && isFree(e.x, e.z, .5)) { const n = { id: ++uid, x: e.x, z: e.z, kind: b.name === 'log' ? 'log' : 'berry', name: b.name, hp: b.name === 'log' ? 3 : 1, max: b.name === 'log' ? 3 : 1, e, r: .6 }; e.node = n; nodes.set(n.id, n); if (e.c) e.c.node = n; }
  // стартовая поляна: сразу есть что собрать
  for (const [n, x, z, k, hp] of [['log', -168.5, -151, 'log', 3], ['rock1', -174.5, -144, 'rock', 4], ['rock4', -170, -144.5, 'rock', 4], ['berry', -176.5, -149, 'berry', 1], ['stump', -167.5, -146, 0, 1]]) put(n, x, z, { a: x, mat: n === 'berry' ? 'leaf' : 'prop', kind: k, hp });
}

// ---------- трава вокруг камеры ----------
class Grass {
  constructor(scene, n) { this.n = n; this.m = new THREE.InstancedMesh(KIT.grass.g, mat('grass'), n); this.m.receiveShadow = true; this.m.frustumCulled = false; this.m.setColorAt(0, _c.set('#fff')); scene.add(this.m); this.cx = 1e9; }
  update(c, span) { const S = 1.05, R = Math.min(30, span + 5); if (Math.hypot(c.x - this.cx, c.z - this.cz) < 3 && Math.abs(R - this.R) < 2) return; this.cx = c.x; this.cz = c.z; this.R = R; let k = 0; const i0 = Math.floor((c.x - R) / S), i1 = Math.ceil((c.x + R) / S), j0 = Math.floor((c.z - R) / S), j1 = Math.ceil((c.z + R) / S);
    for (let i = i0; i < i1 && k < this.n; i++) for (let j = j0; j < j1 && k < this.n; j++) { const h = hash(i, j); if (h > .8) continue; const x = (i + hash(j, i)) * S, z = (j + hash(i + 9, j)) * S; if ((x - c.x) ** 2 + (z - c.z) ** 2 > R * R || !isFree(x, z, .2)) continue; const d = vnoise(x * .16, z * .16); const wd = wild(x, z); if (d < .36 + wd * .16 || buildingAt(x, z, .4)) continue; const y = heightAt(x, z); if (y < WATER_Y + .1) continue; const s = .45 + d * .85 + h * .3; _q.setFromAxisAngle(UP, h * 9); _m.compose(_p.set(x, y - .03, z), _q, _s.set(s, s * (.7 + h * .7), s)); this.m.setMatrixAt(k, _m); const v = (.62 + .34 * vnoise(x * .05, z * .05)) * (1 - wd * .35); this.m.setColorAt(k, _c.setRGB(v * (.92 + h * .3), v, v * .85)); k++; }
    this.m.count = k; this.m.instanceMatrix.needsUpdate = true; this.m.instanceColor.needsUpdate = true; }
}

export function buildWorld(scene, quality = 1) {
  paintMasks(); for (const s of SITES) { const b = new Building(s); buildings.push(b); scene.add(b.obj); } terrain(scene); roadDetails(scene); populate(); flush(scene); return { grass: new Grass(scene, quality > 0 ? 2600 : 1100) };
}
/** Карта местности для экрана карты */
export function drawMap(size) {
  const c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d'), im = g.createImageData(size, size), k = SIZE / size;
  for (let j = 0; j < size; j++) for (let i = 0; i < size; i++) { const x = i * k - HALF, z = j * k - HALF, h = heightAt(x, z), sh = 1 + (h - heightAt(x + 2.5, z + 2.5)) * .3, m = ground(x, z), w = wild(x, z); let q = h < WATER_Y ? [38, 66, 74] : m.road > .5 ? [122, 116, 106] : m.slab > .5 ? [92, 86, 76] : m.dirt > .5 ? [104, 86, 62] : [58 + 14 * (1 - w), 66 + 12 * (1 - w), 42 + 8 * (1 - w)]; const n = .94 + hash(i, j) * .12, o = (j * size + i) * 4; for (let t = 0; t < 3; t++) im.data[o + t] = q[t] * sh * n; im.data[o + 3] = 255; }
  g.putImageData(im, 0, 0); for (const b of buildings) { g.save(); g.translate((b.x + HALF) / k, (b.z + HALF) / k); g.rotate(-b.a); g.fillStyle = '#d9cfba'; g.strokeStyle = '#2a241c'; g.lineWidth = 1; g.fillRect(-b.m.w / k / 2, -b.m.d / k / 2, b.m.w / k, b.m.d / k); g.strokeRect(-b.m.w / k / 2, -b.m.d / k / 2, b.m.w / k, b.m.d / k); g.restore(); } return c;
}

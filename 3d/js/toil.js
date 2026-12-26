// Работа, у которой есть место: делянка лесорубов (своя земля, грядки, посадка, рост, рубка) и забой, куда люди уходят под землю.
// В сохранении у постройки: g — середина делянки, gs — сколько мест, clk — отработанные часы, on — вышла ли смена, dep — глубина. Числа в data.js: PLOT, SHAFT.
import * as THREE from 'three';
import { KIT, part, mat, depthOf } from './gfx.js';
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as W from './world.js';
import * as ui from './ui.js';
import * as Home from './home.js';
import { placed, PAVED } from './place.js';

const { hypot, sin, cos, atan2, min, max, floor, round, random, ceil, PI } = Math, dist = (a, b) => hypot(a.x - b.x, a.z - b.z); let X; export const init = ctx => { X = ctx; };

// ---------- делянка: земля ----------
const STEP = 2.9, REACH = { lumber: 9.5, sawmill: 7.2 }, CLEAR = 999999;
/** Места под деревья рядами со сдвигом, ближние к середине первыми */
const rows = n => { const L = []; for (let i = -5; i <= 5; i++) for (let j = -5; j <= 5; j++) L.push([(i + (j & 1) / 2) * STEP, j * STEP * .87]); return L.sort((a, b) => hypot(...a) - hypot(...b)).slice(0, n); };
const open = (x, z, p) => !W.buildingAt(x, z, 1.6) && W.ground(x, z).road < .12 && !W.inLake(x, z) && W.heightAt(x, z) > W.WATER_Y + .3 && !placed.some(o => o.p !== p && hypot(o.x - x, o.z - z) < (PAVED[o.p.id] ? 1 : o.half + .9)) && ![...near(x, z)].length;
const near = function* (x, z) { for (const n of W.nodes.values()) if (n.kind !== 'tree' && !n.gone && R.S.gone[n.id] == null && Math.abs(n.x - x) < 2 && Math.abs(n.z - z) < 2) yield n; };
/** Бригада сама выбирает кусок земли рядом: где больше свободных мест и где земля своя */
function claim(p) {
  const q = D.PLOT[p.id], r = REACH[p.id], S0 = rows(q.n); let best = null, b = 4; for (const d of [r + 2.6, r + 6]) for (let i = 0; i < 16; i++) {
    const a = i * PI / 8, x = p.x + sin(a) * d, z = p.z + cos(a) * d; if (R.S.put.some(o => o !== p && o.g && R.here(o) && hypot(o.g[0] - x, o.g[1] - z) < r + REACH[o.id] - 1)) continue; const own = X.zoneAt(x, z); if (own && own !== 'me') continue;
    let n = own ? 1.5 : 0; for (const [u, v] of S0) n += open(x + u, z + v, p); if (n > b) { b = n; best = [+x.toFixed(1), +z.toFixed(1)]; } if (n > q.n) break;
  }
  p.g = best || 0; if (!best) return void (p.gs = 0); let wood = 0; for (const n of W.nodes.values()) if (n.kind === 'tree' && !n.gone && R.S.gone[n.id] == null && hypot(n.x - best[0], n.z - best[1]) < r + .6) { W.hideNode(n); R.S.gone[n.id] = CLEAR; wood += 2; } if (wood) { R.S.stock.wood = (R.S.stock.wood || 0) + wood; ui.msg(`Участок расчищен под посадки: ${wood} дерева на склад`, 'good'); }
}
/** Возраст дерева на месте i: null — ещё не посеяно, 0..1 — растёт, a[1] — сколько раз уже рубили */
export function age(p, i, n = p.gs) { const T = D.PLOT[p.id].grow, t = (p.clk ?? 0) + (p.on ? R.S.t % 1 : 0) - i / n * T; return t < 0 ? null : [t / T % 1, floor(t / T)]; }
const SOW = .05;
/** Где сейчас работа: свежая лунка или самое старое дерево */
export function due(p) { let b = 0, k = -1; for (let i = 0; i < p.gs; i++) { const a = age(p, i); if (!a) continue; if (a[0] < SOW) return { i, sow: 1 }; if (a[0] > k) { k = a[0]; b = i; } } return { i: b, sow: k < .5 }; }

// ---------- сколько выходит ----------
export const depth = p => p.dep ?? 2;
/** Доля полной выработки: молодая делянка кормит слабо, глубокий забой щедрее */
export function rate(p) { const q = D.PLOT[p.id]; if (q) return p.g === 0 ? .2 : (p.clk ?? 0) < q.grow ? .3 : (p.gs ?? q.n) / q.n; const s = D.SHAFT[p.id]; return s ? .85 + min(s.gain, depth(p) / 100) : 1; }
export const ripe = p => (p.clk ?? 0) >= D.PLOT[p.id].grow;
/** Строка для карточки в «Деревне» */
export function note(p) {
  const q = D.PLOT[p.id]; if (D.SHAFT[p.id]) return [['Глубина', `${round(depth(p))} м`], ['Добыча от глубины', `${round(rate(p) * 100)}%`]]; if (!q) return null; if (p.g === 0) return [['Делянка', 'рядом нет места, перенеси']]; if (!p.g) return null;
  let up = 0, old = 0; for (let i = 0; i < p.gs; i++) { const a = age(p, i); if (a) a[0] > .8 ? old++ : up++; } const left = q.grow - (p.clk ?? 0); return [['Посадки', `${up + old} из ${p.gs}`], ['Скоро под топор', old], left > 0 ? ['Первая рубка', `через ${ceil(left)} ч работы`] : ['Растёт дерево', `${q.grow} ч`]];
}
/** Час смены: деревья растут, забой уходит глубже */
export function hour() {
  const S = R.S, L = S.put.filter(p => D.PLOT[p.id] || D.SHAFT[p.id]); if (!L.length) return; const run = new Set(C.shops().filter(w => w.k > 0 || w.why.startsWith('Нет сырья') && S.folk.some(f => f.job === 'craft')).map(w => S.put[w.i]));
  for (const p of L) { p.on = run.has(p) ? 1 : 0; if (!p.on) continue; if (D.PLOT[p.id]) { p.clk = (p.clk ?? 0) + 1; continue; } const was = depth(p), s = D.SHAFT[p.id]; p.dep = +(was + s.dig).toFixed(2); if (floor(p.dep / 10) > floor(was / 10)) { for (const k in s.find) S.stock[k] = (S.stock[k] || 0) + s.find[k]; ui.msg(`${D.BUILD[p.id].n}: ${floor(p.dep / 10) * 10} метров. ${s.say[floor(p.dep / 10) % s.say.length]}`, 'good'); } }
}

// ---------- делянка на глазах ----------
const live = new Map(), M4 = new THREE.Matrix4(), Q4 = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), V1 = new THREE.Vector3(), V2 = new THREE.Vector3(); const falls = [];
const TREE = ['pine1', 'pine3'], put = (m, i, x, y, z, a, s, sy = s) => m.setMatrixAt(i, M4.compose(V1.set(x, y, z), Q4.setFromAxisAngle(UP, a), V2.set(s, sy, s)));
function inst(id, k, n) { const m = new THREE.InstancedMesh(KIT[id].g, mat(k), n); m.customDepthMaterial = depthOf(k); m.castShadow = m.receiveShadow = true; m.count = 0; return m; }
function wipe(o) { const q = live.get(o); if (!q) return; q.G.removeFromParent(); for (const m of q.G.children) m.dispose?.(); q.cs.forEach(c => c && W.removeCollider(c)); live.delete(o); }
function grow(o) {
  const p = o.p, r = REACH[p.id]; let q = live.get(o); if (p.g && hypot(p.g[0] - p.x, p.g[1] - p.z) > r + 9) { p.g = null; p.clk = 0; wipe(o); q = null; } if (p.g == null) claim(p); if (!p.g) return;
  const free = placed.length; if (!q || q.free !== free) {      // рядом что-то построили или снесли: пересчитать места
    const at = rows(D.PLOT[p.id].n).map(([u, v]) => ({ x: p.g[0] + u, z: p.g[1] + v })).filter(s => open(s.x, s.z, p)); if (q && at.length === q.at.length) q.free = free; else {
      wipe(o); p.gs = at.length; const G = new THREE.Group(), n = max(1, at.length); q = { G, at, free, cs: [], cut: [], T: TREE.map(t => inst(t, 'leaf#i', n)), bed: inst('gv_bed', 'low#i', n), stump: inst('stump', 'low#i', n), pole: inst('gv_stake', 'prop#i', 20) }; G.add(...q.T, q.bed, q.stump, q.pole); let k = 0;
      for (let i = 0; i < 16; i++) { const a = i * PI / 8, x = p.g[0] + sin(a) * r, z = p.g[1] + cos(a) * r; if (W.ground(x, z).road < .1 && !W.buildingAt(x, z, .4) && !W.inLake(x, z)) put(q.pole, k++, x, X.floorY(x, z), z, a, 1); } q.pole.count = k; q.pole.computeBoundingSphere();
      const d = dist({ x: p.g[0], z: p.g[1] }, p), ux = (p.x - p.g[0]) / d, uz = (p.z - p.g[1]) / d, s = part('gv_sign', mat('prop')); s.position.set(p.g[0] + ux * r, X.floorY(p.g[0] + ux * r, p.g[1] + uz * r), p.g[1] + uz * r); s.rotation.y = atan2(ux, uz); s.castShadow = true; G.add(s); X.scene.add(G); live.set(o, q);
    }
  }
  const c = [0, 0]; let b = 0, st = 0; q.at.forEach((s, i) => {
    const a = age(p, i), y = X.floorY(s.x, s.z), k = a ? a[0] : 0, t = i & 1, cut = a ? a[1] : 0; if (q.cut[i] !== undefined && cut > q.cut[i] && hypot(s.x - X.hero.x, s.z - X.hero.z) < 45) topple(s, t, i); q.cut[i] = cut;
    if (!a || k < .16) put(q.bed, b++, s.x, y, s.z, i, 1); if (a && cut && k < .3) put(q.stump, st++, s.x + .5, y - k * .9, s.z + .3, i, .5); const h = a && k > SOW ? size(k) : 0; if (h) put(q.T[t], c[t]++, s.x, y - .05, s.z, i * 2.4, h * .52, h * .6);
    if (h > .55 && !q.cs[i]) q.cs[i] = W.addCollider({ x: s.x, z: s.z, r: .28 }); else if (h <= .55 && q.cs[i]) { W.removeCollider(q.cs[i]); q.cs[i] = null; }
  }); q.T.forEach((m, i) => { m.count = c[i]; }); q.bed.count = b; q.stump.count = st; for (const m of [...q.T, q.bed, q.stump]) { m.instanceMatrix.needsUpdate = true; m.computeBoundingSphere(); }
}
const size = k => .1 + .9 * min(1, (k - SOW) / .75) ** .8;
function topple(s, t, i) { const m = part(TREE[t], mat('leaf')), a = i * 2.4; m.position.set(s.x, X.floorY(s.x, s.z), s.z); m.scale.set(.52, .6, .52); m.castShadow = true; X.scene.add(m); falls.push({ m, a, t: 0 }); X.snd('chop', .6); X.float(s.x, X.floorY(s.x, s.z) + 3, s.z, 'Берегись!', '#ffe2ae', 1.6); }

/** Делянки из старых сохранений уже выросли */
export function enter() { const S = R.S; if (!S.d.toil) for (const p of S.put) if (D.PLOT[p.id]) p.clk ??= D.PLOT[p.id].grow; S.d.toil = 1; }
// ---------- люди ----------
const CRAFT = /mill|kiln|smelter|weaver|still|market|field|smokehse|pigsty|joinery|cartr|brewhse|medtent|lumber|quarry|pit/;
const to = (o, x, z) => ({ x: o.x + cos(o.p.a) * x + sin(o.p.a) * z, z: o.z - sin(o.p.a) * x + cos(o.p.a) * z });
/** Место мастерового: цех, дерево на делянке или вход в забой */
export function place(m, i) {
  if (m.folk.job !== 'craft') return null; const S = R.S, W0 = C.shops().filter(w => w.k > 0).map(w => S.put[w.i]), L = placed.filter(o => W0.includes(o.p) && CRAFT.test(o.p.id)); if (!L.length) return null; const o = L[i % L.length];
  if (D.SHAFT[o.p.id]) { const [x, z] = D.SHAFT[o.p.id].path[0]; return { ...to(o, x, z), stay: 1, face: o, done: () => { m.pit = { o, k: 0, t: 0 }; } }; }
  if (D.PLOT[o.p.id] && live.get(o)?.at.length) return stand(m, o); const a = i * 2.4; return { x: o.x + sin(a) * (o.half + 1.1), z: o.z + cos(a) * (o.half + 1.1), face: o };
}
function stand(m, o) { const w = due(o.p), s = live.get(o).at[w.i]; if (!s) return null; const a = w.i * 1.7, q = { x: s.x + sin(a) * .95, z: s.z + cos(a) * .95, face: s, done: () => { m.grove = { o, i: w.i, sow: w.sow }; } }; return q; }
/** Дерево упало или лунка засеяна: перейти к следующему */
export function next(m) { const g = m.grove; if (!placed.includes(g.o) || !live.has(g.o)) { m.grove = null; return null; } const w = due(g.o.p); if (w.i === g.i) { g.sow = w.sow; return null; } m.grove = null; return stand(m, g.o); }
export const deed = m => m.grove.sow ? 'farm' : 'wood';
const shift = () => { const h = R.S.t; return h >= 7 && h < 13 || h >= 14 && h < 19; };
/** Смена под землёй. Пока человек внизу, его не видно: только стук и пыль из устья */
export function under(m, dt) {
  const q = m.pit; if (!q.in) return false; const h = X.hero, o = q.o; q.t -= dt; if (!placed.includes(o)) { Object.assign(m, { x: q.x, z: q.z, hy: 0, pit: null, cx: undefined }); return false; }
  if ((q.n = (q.n ?? 1) - dt) < 0) { q.n = 1.6 + random() * 2.4; const d = dist(o, h); if (d < 28) { X.snd('pick', .22 * (1 - d / 30)); if (random() < .5) X.puff(q.x, X.floorY(q.x, q.z) + q.hy + 1, q.z, { life: 1.6, size: .4, grow: 1.2, vy: .5, spread: .5, a: .3, col: [.62, .58, .5] }); } }
  if (q.t > 0 && shift()) return true; q.in = 0; q.back = 1; m.x = q.x; m.z = q.z; m.cx = undefined; m.A.backpack('porter'); return false;
}
/** Спуск и подъём по ступеням. true — человек занят дорогой в забой */
export function mine(m, dt) {
  const q = m.pit, o = q.o, P = D.SHAFT[o.p.id].path; if (!placed.includes(o)) { m.pit = null; m.hy = 0; return false; } const g = P[q.k + (q.back ? -1 : 1)];
  if (!g) { if (q.back) return out(m, o); Object.assign(q, { in: 1, t: 14 + random() * 14, x: m.x, z: m.z, hy: m.hy || 0 }); m.x = m.z = 1e4; m.A.obj.visible = false; return true; }
  const a = P[q.k], w = hypot(g[0] - a[0], g[1] - a[1]) || 1; q.s = min(1, (q.s || 0) + dt * 1.15 / w); const e = to(o, a[0] + (g[0] - a[0]) * q.s, a[1] + (g[1] - a[1]) * q.s), f = to(o, g[0], g[1]); m.a = atan2(f.x - m.x, f.z - m.z) || m.a; m.x = e.x; m.z = e.z; m.cx = undefined; const y0 = X.floorY(m.x, m.z); m.hy = o.y + (a[2] || 0) + ((g[2] || 0) - (a[2] || 0)) * q.s - y0; m.A.move('Walk', 1); if (q.s >= 1) { q.s = 0; q.k += q.back ? -1 : 1; } return true;
}
/** Наверху с грузом: отнести на склад и вернуться */
function out(m, o) {
  m.pit = null; m.hy = 0; const d = C.depot(m)?.at, drop = () => { m.A.backpack(false); if (!shift() || !placed.includes(o)) return; const [x, z] = D.SHAFT[o.p.id].path[0], b = to(o, x, z); m.trip = { ...b, q: { ...b, stay: 1, face: o, done: () => { m.pit = { o, k: 0, t: 0 }; } }, p: 'work', n: 0 }; };
  if (!d || dist(d, m) > 60) { drop(); return true; } const a = atan2(m.x - d.x, m.z - d.z), e = { x: d.x + sin(a) * 2.6, z: d.z + cos(a) * 2.6 }; m.trip = { ...e, q: { ...e, stay: 1, face: d, done: () => X.after(.05, drop) }, p: 'work', n: 0 }; return true;
}

let t = 0; export function step(dt) {
  for (const f of [...falls]) { f.t += dt; const k = min(1, f.t / 1.3), r = k * k * 1.45; f.m.quaternion.setFromAxisAngle(V1.set(cos(f.a), 0, -sin(f.a)), r); if (f.t > 1.3 && !f.hit) { f.hit = 1; X.snd('crash', .35); for (let i = 0; i < 10; i++) X.puff(f.m.position.x + sin(f.a) * i * .5, f.m.position.y + .2, f.m.position.z + cos(f.a) * i * .5, { life: .9, size: .3, grow: .8, vy: .6, spread: .8, a: .4, col: [.5, .42, .3] }); } if (f.t > 6) { f.m.removeFromParent(); falls.splice(falls.indexOf(f), 1); } }
  if ((t -= dt) > 0) return; t = .8; if (!KIT.gv_bed) return; for (const o of live.keys()) if (!placed.includes(o)) wipe(o);
  for (const o of placed) if (D.PLOT[o.p.id]) { const c = X.focus || X.hero, d = hypot(o.x - c.x, o.z - c.z); if (d < 80 || !live.has(o) && o.p.g == null) grow(o); const q = live.get(o); if (q) q.G.visible = d < 95; }
}
/** Самопроверка чисел */
export const check = () => [...Object.keys(D.PLOT), ...Object.keys(D.SHAFT)].every(k => D.BUILD[k]?.make) && Object.values(D.SHAFT).every(s => s.path.length > 1 && Object.keys(s.find).every(k => D.ITEMS[k])) && Object.keys(D.PLOT).every(k => REACH[k] && rows(D.PLOT[k].n).every(q => hypot(...q) < REACH[k]));
export const grove = o => live.get(o);

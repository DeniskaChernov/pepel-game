// Стройка: призрак под пальцем, линии стен и дорог, стыковка, сетка, правка поставленного (снос, перенос, цвет), дома на ровной площадке.
import { burst } from './physics.js';
import * as THREE from 'three';
import { KIT, part, mat, worldMat, light, FAST } from './gfx.js';
import * as W from './world.js';
import * as D from './data.js';
import * as R from './game.js';
import * as Estate from './estate.js';
import * as C from './city.js';
import * as ui from './ui.js';
import * as Ward from './ward.js';
import * as Layout from './layout.js';

const { sin, cos, PI, max, min, abs, hypot, round, atan2 } = Math, $ = i => document.getElementById(i), dist = (a, b) => hypot(a.x - b.x, a.z - b.z);
export const placed = [], myDyn = [], ghost = { id: null, a: 0, x: 0, z: 0, held: 0, list: [], grid: +(localStorage.getItem('pepel3d-grid') ?? 1) }, PAVED = { road: 1, path: 1, plaza: 1 }, COLORS = ['#ffffff', '#f2d2a8', '#bcd8b4', '#a9c8e2', '#eab0a0', '#cfc0ea', '#8f9aa2'];
let X, S = null, edit = null, okM, badM; export function init(ctx) { X = ctx; }
const ways = () => S.put.filter(p => PAVED[p.id] && R.here(p)), mark = W.REG ? { r: W.REG } : {};   // r — участок мира, где стоит постройка
export const isLine = id => !!(D.BUILD[id]?.line || PAVED[id]), LEN = 3;
/** Высота настила моста: над водой, а у берега по земле */
const deckY = (x, z) => max(W.WATER_Y + .75, W.heightAt(x, z) + .06), baseY = (id, x, z) => D.BUILD[id]?.deck ? deckY(x, z) : W.heightAt(x, z);
/** Настила под ногами больше нет: герой и машины выбираются на ближайший берег */
function ashore(q) { if (!W.inLake(q.x, q.z) || W.ice.on) return; for (let r = 1; r < 60; r += 1.5) for (let i = 0; i < 16; i++) { const x = q.x + sin(i * .393) * r, z = q.z + cos(i * .393) * r; if (!W.inLake(x, z) && W.isFree(x, z, 1)) { q.x = x; q.z = z; return; } } }
const half = id => { const k = KIT[id]; return !k ? 1 : k.w ? hypot(k.w, k.d) / 2 : k.box ? hypot(k.box[0], k.box[1]) / 2 * .85 : k.arch ? 3.8 : k.r || .5; };

// ---------- что уже стоит ----------
const tinted = {}; const matOf = p => { const lit = /^ward_|yolka|wonder|tunnel|treehouse|drums|theatre|tattoo|dndtable|generator|tower|stall|lamp|lantern|kiln|smelter|still|market|flame|statue|fountain|booth|joinery|cartr|kpp|chapel|library|medtent|brewhse/.test(p.id); return p.tint ? tinted[p.tint + lit] ||= worldMat({ tint: p.tint, lit: lit ? 1 : 0 }) : mat(lit ? 'lit' : 'prop'); };
/** Фонарь без тока гаснет */
export const relight = (o, on) => o.mesh?.children.forEach(c => { if (c.isMesh) c.material = on ? matOf(o.p) : dark(o.p.tint); }); const dark = t => tinted['off' + (t || '')] ||= worldMat({ tint: t || '#ffffff', lit: 0 });
/** Корпус постройки по её уровню; второй и третий уровни без своей модели получают навес, бочки и фонарь у стены */
function body(o) { const p = o.p, id = o.skin = Estate.skin(p), k = KIT[id] || {}, l = Estate.lv(p); for (const c of [...o.mesh.children]) if (c.userData.body) c.removeFromParent(); const add = (n, x, z) => { const c = part(n, n === id ? matOf(p) : mat(/lamp/.test(n) ? 'lit' : 'prop')); if (FAST) c.geometry = light(n); c.userData.body = 1; if (x != null) c.position.set(x, 0, z); o.mesh.add(c); }; add(id); if (l > 1 && id === p.id && k.box && KIT.t_lvl2 && D.PUP[p.id] && !k.gate && !D.BUILD[p.id].line && !WALL.test(p.id)) { add('t_lvl2', k.box[0] / 2 - .35, k.box[1] / 2 + .3); if (l > 2) add('t_lamp3', -k.box[0] / 2 + .2, k.box[1] / 2 + .25); }
  if (l > 1 && id === p.id && WALL.test(p.id) && KIT.t_line2) { add('t_line2', 0, 0); if (l > 2) { add('t_line3', 0, 0); o.mesh.children.at(-1).position.y = min(3.2, k.sz?.[1] || 1) - .05; } } }
const WALL = /^(fence_wood|[sm]wall|sandbags|spikes|barricade)$/;
export const repave = () => W.pave(ways(), 1);
export function remodel(o) { if (placed.includes(o)) body(o); }
export function addPlaced(p) {
  const k = KIT[p.id] || {}, y = baseY(p.id, p.x, p.z), o = { p, x: p.x, z: p.z, y, half: k.box ? max(k.box[0], k.box[1]) / 2 : k.r || .3, cs: [] }; if (PAVED[p.id]) { o.half = .2; o.mesh = new THREE.Group(); placed.push(o); return o; }
  const m = o.mesh = new THREE.Group(); body(o); m.position.set(p.x, y, p.z); m.rotation.y = p.a; if (k.spin) { o.spin = part(k.spin[0], matOf(p)); o.spin.position.set(...k.spin.slice(1)); m.add(o.spin); } if (p.id === 'turret') { o.top = part('turret_top', mat('prop')); o.top.position.y = .95; m.add(o.top); } X.scene.add(m); if (D.BUILD[p.id]?.deck) W.decks.push(o.deck = { x: p.x, z: p.z, s: sin(p.a), k: cos(p.a), hw: k.box[0] / 2 + .06, hd: k.box[1] / 2, y });
  const wall = /^([sm]?wall|m?gate)$/.test(p.id) ? 2 : /^(fence_|wire)/.test(p.id) ? 1 : 0, at = (dx, q) => W.addCollider({ x: p.x + dx * cos(p.a), z: p.z - dx * sin(p.a), wall, h: k.sz?.[1], ...q }); if (k.gate) o.cs = [at(0, { w: 3, d: .3, a: p.a, gate: 1 })]; else if (k.arch) o.cs = [at(-3.5, { r: .55 }), at(3.5, { r: .55 })]; else if (!k.flat) o.cs = [at(0, k.box ? { w: k.box[0], d: k.box[1], a: p.a } : { r: k.r || .4 })]; if (D.SHAFT[p.id]?.hole) { o.hole = W.dig({ x: p.x, z: p.z, a: p.a, ...D.SHAFT[p.id].hole }); X.grass?.(); } placed.push(o); return o;
}
export function hitPlaced(o, d) { if (!placed.includes(o) || PAVED[o.p.id]) return; o.p.hp -= d; X.chips(o.x, o.y + .8, o.z, [.45, .32, .2]); X.snd('chop', .5); burst(o.x, o.y + .8, o.z, o.p.hp > 0 ? 3 : 18, /wall|tower|well/.test(o.p.id) ? [.5, .5, .48] : [.45, .32, .2], o.p.hp > 0 ? 2.2 : 4, .13); if (o.p.hp <= 0) { removePlaced(o); ui.msg(`Разрушено: ${D.BUILD[o.p.id].n}`, 'bad'); } }
export function removePlaced(o) { placed.splice(placed.indexOf(o), 1); S.put.splice(S.put.indexOf(o.p), 1); o.mesh.removeFromParent(); o.cs.forEach(W.removeCollider); if (o.hole) W.fill(o.hole); if (o.deck) { W.decks.splice(W.decks.indexOf(o.deck), 1); ashore(X.hero); S.cars.forEach(ashore); } if (PAVED[o.p.id]) W.pave(ways(), 1); X.sync(); }
/** Расчистка под стройку: деревья и камни на месте идут в дело */
let crew = 0; const got = (k, n) => crew ? S.stock[k] = (S.stock[k] || 0) + n : R.add(k, n);   // бригада сносит материал на склад, герой кладёт в сумку
const wide = q => q.r > 1.8 ? q.r * .75 : 0;   // развалины и остовы шире дерева: мешают стройке и краем
function clearNodes(x, z, r, ok) { for (const q of W.nodes.values()) if ((!q.gone || S.gone[q.id] < 999999) && abs(q.x - x) < r + wide(q) && abs(q.z - z) < r + wide(q) && (ok ? ok(q) : hypot(q.x - x, q.z - z) < r + wide(q))) { if (q.gone) { } else if (q.kind === 'tree') { got('wood', 2); felled++; } else if (q.kind === 'rock') got('stone', 2); W.hideNode(q); S.gone[q.id] = 999999; } } let felled = 0;
export function addHouse(n, cut) {
  const b = new W.Building(n), k = b.m; let y = 0; for (const [a, c] of [[0, 0], [1, 1], [1, -1], [-1, 1], [-1, -1]]) { const q = b.toWorld(a * k.w / 2, c * k.d / 2, {}); y += W.heightAt(q.x, q.z) / 5; } b.y = y + .02; W.addPad(b); b.obj.position.y = b.y; b.obj.updateMatrixWorld(true); W.buildings.push(b); myDyn.push(b); X.scene.add(b.obj);
  if (cut) clearNodes(b.x, b.z, b.R + 1, q => W.buildingAt(q.x, q.z, 1.2 + wide(q)) === b);
}
export function enter() { S = R.S; for (const n of S.built) if (R.regOf(n[0]) === W.REG) addHouse(n); for (const p of S.put) if (R.here(p)) addPlaced(p); W.pave(ways());
  // мир оброс развалинами позже, чем построены старые посёлки: на своей земле их нет
  const own = [...myDyn, ...placed]; for (const q of W.nodes.values()) if (/^(wr_|derel|body|skelet|crater|barrier|grave2)/.test(q.name) && own.some(o => hypot(o.x - q.x, o.z - q.z) < (o.R || 2) + q.r + 1)) W.hideNode(q);
}

// ---------- призрак ----------
/** Фасад к ближайшей дороге, если она рядом */
function faceRoad(x, z) { let b = null, q = 26; for (const r of W.roads) for (const p of r.p) { const d = hypot(p[0] - x, p[1] - z); if (d < q) { q = d; b = p; } } return b ? round(atan2(b[0] - x, b[1] - z) / (PI / 12)) * PI / 12 : null; }
export function place(id) {
  stop(); S = R.S; okM ||= worldMat({ see: false, tint: '#2fff24' }); badM ||= worldMat({ see: false, tint: '#ff3a24' }); okM.userData.u.uGhost.value = badM.userData.u.uGhost.value = 1; const h = X.hero, r0 = half(id) + 1.8; Object.assign(ghost, { id, held: 0, from: null, a: round((h.a + PI) / (PI / 12)) * PI / 12, ...front(r0) });
  if (isLine(id)) ghost.a = round((h.a + PI) / (PI / 4)) * PI / 4; if (D.HOUSES[id]) ghost.a = faceRoad(ghost.x, ghost.z) ?? ghost.a; if (vil.on && !isLine(id)) near0(id); bar(); update(1);
}
/** С видом на всю деревню призрак сразу встаёт на свободное место поближе к середине */
function near0(id) { const c = { x: ghost.x, z: ghost.z }, a0 = ghost.a; for (let r = 0; r < 46; r += 3) for (let i = 0, n = r ? 6 + r / 3 : 1; i < n; i++) { const x = round(c.x + sin(i / n * 2 * PI + r) * r), z = round(c.z + cos(i / n * 2 * PI + r) * r), a = D.HOUSES[id] ? faceRoad(x, z) ?? a0 : a0; if (!why({ x, z, a })) { vil.x += (x - vil.x) * .7; vil.z += (z - vil.z) * .7; return Object.assign(ghost, { x, z, a, held: 1 }); } } }
export function startEdit() { stop(); S = R.S; edit = { o: null }; ui.close(); bar(); }
/** Сдвиг камеры от героя в режиме стройки: джойстик двигает её, а не героя */
export const pan = { x: 0, z: 0 };
/** Вид на всю деревню (village.js): on — открыт, x и z — середина кадра, sync зовётся, когда стройка закончила дело */
export const vil = { on: 0, x: 0, z: 0, sync() {} };
export const mode = () => ghost.id ? 'place' : vil.on ? 'vil' : edit ? 'edit' : null;
/** Куда ставить, пока палец не указал место: перед героем или в середину вида на деревню */
const front = r => vil.on ? { x: vil.x, z: vil.z } : { x: X.hero.x + sin(X.hero.a) * r + pan.x, z: X.hero.z + cos(X.hero.a) * r + pan.z };
export function stop() { Layout.ring(); const K = ghost.keep; ghost.keep = null; if (K) { K.n ? addHouse(K.n) : addPlaced(K.p); if (PAVED[K.p?.id]) W.pave(ways(), 1); X.sync(); X.grass(); } for (const g of ghost.list) g.m.removeFromParent(); ghost.list = []; ghost.id = ghost.bp = ghost.st = null; drag = 0; seat(); net(); if (edit?.o) glow(edit.o, 0); edit = null; $('place').hidden = true; if (vil.on) vil.sync(); }
const glow = (o, on) => { const m = o.obj ? o.mat : null; if (m) m.userData.u.uTint.value.set(on ? '#9ff0e6' : o.tint || '#ffffff'); else o.mesh?.children.forEach(c => c.scale.setScalar(on ? 1.05 : 1)); };
/** Дом встаёт вдоль улицы: перед крыльцом остаётся ровный отступ от дороги */
function street(q, id) { let b = null, d = 24; for (const r of W.roads) for (const p of r.p) { const k = hypot(p[0] - q.x, p[1] - q.z); if (k < d) { d = k; b = [p, r.w / 2]; } } if (!b) return q; const want = b[1] + KIT[id].d / 2 + 2.6, c = cos(ghost.a), s = sin(ghost.a), off = (b[0][0] - q.x) * s + (b[0][1] - q.z) * c; return abs(off - want) < 4 ? { x: +(q.x + s * (off - want)).toFixed(2), z: +(q.z + c * (off - want)).toFixed(2) } : q; }
function snap(q, id) {
  if (id === 'house') return ghost.grid ? street({ x: round(q.x), z: round(q.z) }, ghost.id) : q;
  if (isLine(id) && !PAVED[id]) { let b = null, d = 1.3; for (const o of placed) if (isLine(o.p.id) && !PAVED[o.p.id]) for (const s of [1, -1]) { const e = { x: o.x + cos(o.p.a) * 1.5 * s, z: o.z - sin(o.p.a) * 1.5 * s }, k = dist(e, q); if (k < d) { d = k; b = e; } } if (b) return { ...b, end: 1 }; }
  if (PAVED[id]) { let b = null, d = 2; for (const o of placed) if (PAVED[o.p.id]) for (const s of [1, -1]) { const e = { x: o.x + cos(o.p.a) * 1.5 * s, z: o.z - sin(o.p.a) * 1.5 * s }, k = dist(e, q); if (k < d) { d = k; b = e; } } if (b) return { ...b, end: 1 }; } return ghost.grid ? { x: round(q.x), z: round(q.z) } : q;
}
/** Куски линии от from до q: длина куска 3 м, направление кратно 15° */
function pieces() {
  const id = ghost.id; if (!isLine(id) || !ghost.from) { const q = !ghost.held && isLine(id) ? ghost : snap(ghost, D.HOUSES[id] ? 'house' : 'one'); return [{ x: q.x, z: q.z, a: ghost.a }]; }
  const A = ghost.from, B = snap(ghost, id), dx = B.x - A.x, dz = B.z - A.z, L = hypot(dx, dz), n = max(1, min(24, round(L / LEN))); let dir = L < .6 ? -ghost.a : atan2(dz, dx); if (ghost.grid && !B.end) dir = round(dir / (PI / 12)) * PI / 12; const st = B.end ? max(2.4, min(3.4, L / n)) : LEN; return Array.from({ length: n }, (_, i) => ({ x: A.x + cos(dir) * st * (i + .5), z: A.z + sin(dir) * st * (i + .5), a: -dir }));
}
function why(q) {
  const id = ghost.id, H = D.HOUSES[id], B = D.BUILD[id], tq = (H || B).tech, k = KIT[id], own = X.zoneAt(q.x, q.z); if (W.under(q.z)) return 'Под землёй не построишь'; if (!ghost.keep && C.locked(id)) return C.locked(id); if (id === 'flag' && !ghost.keep) { if (!S.d.town && !R.canFound()) return R.founding().find(q => !q[0])[1]; if (S.d.town && S.put.filter(p => p.id === 'flag' && R.here(p)).length > C.rank().i) return 'Ещё один флаг откроет следующая ступень'; } if (tq && !C.tech(tq)) return 'Нужна технология: ' + D.TECH[tq].n; if (own && own !== 'me') return 'Чужая земля'; if (id.startsWith('ward_')) { const e = Ward.why(q, ghost.keep?.p); if (e) return e; } if ((H || B.zone) && own !== 'me') return 'Нужна своя земля: поставь флаг'; if (B?.deck) { const e = id === 'jetty' ? [q.x + sin(q.a) * 3.2, q.z + cos(q.a) * 3.2] : 0; if (e ? !W.inLake(...e) : !W.lake(q.x, q.z) && ![...Array(12)].some((_, i) => W.lake(q.x + sin(i * .524) * 4.5, q.z + cos(i * .524) * 4.5))) return e ? 'Дальним концом к воде: поверни' : 'Мост ставят у воды'; } else if (W.onDeck(q.x, q.z)) return 'Здесь мост'; else if (W.inLake(q.x, q.z)) return 'Здесь вода'; if (max(abs(q.x), abs(q.z)) > W.HALF - 14) return 'Край карты'; const rad = half(id);
  if (W.buildings.some(b => dist(b, q) < (H ? b.R + rad - 2.4 : 0)) || W.buildingAt(q.x, q.z, PAVED[id] ? 0 : .5)) return 'Мешает здание'; if (H ? rad > 0 && placed.some(p => !PAVED[p.p.id] && dist(p, q) < rad + p.half * .7) : PAVED[id] ? placed.some(p => PAVED[p.p.id] && dist(p, q) < 1.2) : placed.some(p => !PAVED[p.p.id] && dist(p, q) < (isLine(id) && isLine(p.p.id) ? 1.4 : isLine(id) || isLine(p.p.id) ? max(half(p.p.id), rad) * .8 + .2 : rad + half(p.p.id)))) return 'Мешает постройка';
  if (H) { let lo = 99, hi = -99, road = 0; for (const [a, b] of [[0, 0], [1, 1], [1, -1], [-1, 1], [-1, -1]]) { const px = q.x + (a * k.w * cos(q.a) + b * k.d * sin(q.a)) / 2, pz = q.z + (-a * k.w * sin(q.a) + b * k.d * cos(q.a)) / 2, h = W.heightAt(px, pz); road = max(road, W.ground(px, pz).road); lo = min(lo, h); hi = max(hi, h); } if (road > .3) return 'На дороге нельзя'; if (W.inLake(q.x + k.w / 2, q.z + k.d / 2) || W.inLake(q.x - k.w / 2, q.z - k.d / 2)) return 'Здесь вода'; if (hi - lo > 3.4) return 'Слишком крутой склон'; } else if (!PAVED[id] && !isLine(id) && !B.line && !B.deck && id !== 'startline' && half(id) > 1 && W.ground(q.x, q.z).road > .6 && id !== 'arch' && id !== 'barricade') return 'На дороге нельзя'; return '';
}
// ---------- чертёж целиком ----------
const plan = () => { const c = cos(ghost.a), s = sin(ghost.a); return ghost.bp.L.map(([id, x, z, a, tint]) => ({ id, x: ghost.x + x * c + z * s, z: ghost.z - x * s + z * c, a: a + ghost.a, tint })); };
/** Поставить одну вещь: дом или постройку. K — переносимая, с её историей */
function raise(id, q, K) {
  const f = v => +v.toFixed(2);
  if (D.HOUSES[id]) { const n = [K ? K.n[0] : 'my' + Date.now().toString(36) + S.built.length, id, f(q.x), f(q.z), round(q.a * 180 / PI / 15) * 15, 'me', ...(K ? K.n.slice(6) : [])]; S.built.push(n); if (!K) S.b[n[0]] = { o: 'me', l: 1, c: 100, k: KIT[id].loot.map((_, i) => i), ...mark }; addHouse(n, 1); }
  else { const p = { hp: D.BUILD[id].hp, ...mark, ...K?.p, id, x: f(q.x), z: f(q.z), a: f(q.a), ...(q.tint ? { tint: q.tint } : {}) }; S.put.push(p); addPlaced(p); clearNodes(p.x, p.z, isLine(id) ? 2.1 : half(id) + .7); if (!K && (id === 'flowers' || /well|field|farm/.test(id))) p.w = 0; }
}
/** why() смотрит на ghost.id, поэтому на время проверки подменяем его */
const whyBp = q => { const id = ghost.id; ghost.id = q.id; const e = why(q); ghost.id = id; return e; };
const bpCost = L => { const c = {}; for (const q of L) for (const [k, n] of Object.entries(R.buildCost(q.id))) c[k] = (c[k] || 0) + n; return c; };
export function stamp(b) { if (!b) return; place('bench'); for (const g of ghost.list) g.m.removeFromParent(); ghost.list = []; ghost.bp = b; ghost.a = 0; ghost.key = ''; bar(); update(1); }
function updateBp() {
  const L = plan(); if (!ghost.held) Object.assign(ghost, front(9)); const key = [ghost.x, ghost.z, ghost.a].map(v => v.toFixed(2)).join(); if (key === ghost.key) return; ghost.key = key;
  if (!ghost.list.length) for (const q of L) { const m = new THREE.Group(); m.add(part(PAVED[q.id] ? 'road' : q.id, okM, { cast: false })); X.scene.add(m); ghost.list.push({ m }); }
  const P = plan(); let good = 0, err = ''; P.forEach((q, i) => { const g = ghost.list[i], e = whyBp(q); g.q = q; g.ok = !e; e ? err = e : good++; g.m.position.set(q.x, baseY(q.id, q.x, q.z), q.z); g.m.rotation.y = q.a; g.m.traverse(c => { if (c.isMesh) c.material = e ? badM : okM; }); });
  ghost.good = good; ghost.err = err; const c = bpCost(P.filter((_, i) => ghost.list[i].ok)); info(`<b>${ui.esc(ghost.bp.n)}: ${good} из ${P.length}</b> ${good ? ui.cost(c) : `<s>${err}</s>`}`); able(good && R.has(c));
}
function okBp() {
  ghost.key = ''; updateBp(); const L = ghost.list.filter(g => g.ok).map(g => g.q); if (!L.length) return ui.msg(ghost.err || 'Здесь нельзя', 'bad'); if (!R.pay(bpCost(L))) return ui.msg('Не хватает материалов', 'bad'); X.hero.A.do('Build'); X.snd('chop');
  for (const q of L) raise(q.id, q);
  const n = L.length; stop(); if (L.some(q => PAVED[q.id])) W.pave(ways(), 1); X.grass(); R.xp(6 + 4 * n); R.train('craft', 1 + n); X.sync(); R.check(); felled = 0; ui.msg(`Поставлено по чертежу: ${n}`, 'good');
}
// ---------- улица ----------
/** Улица одним движением: дорожка от точки до точки, дома по сторонам лицом к ней */
export function avenue(id) {
  place(id); if (!vil.on && !ghost.id) return; const c = vil.on ? { x: ghost.x, z: ghost.z } : front(12); let best = null, n = -1; for (let i = 0; i < 12; i++) { const u = cos(i * PI / 12) * 15, v = sin(i * PI / 12) * 15; ghost.st = { two: 1, from: { x: c.x - u, z: c.z - v }, to: { x: c.x + u, z: c.z + v } }; const g = streetPlan().reduce((s, q) => s + (!whyBp(q) ? PAVED[q.id] ? .1 : 1 : 0), 0); if (g > n + .05) { n = g; best = ghost.st; } } ghost.st = best; ghost.key = ''; bar(); update(1);
}
/** Сменить дома на той же улице */
export function streetOf(id) { const st = ghost.st; for (const g of ghost.list) g.m.removeFromParent(); ghost.list = []; ghost.id = id; ghost.st = st; bar(); update(1); }
export function sides() { if (!ghost.st) return; ghost.st.two ^= 1; bar(); update(1); }
function streetPlan() {
  const { from: A, to: B, two } = ghost.st, id = ghost.id, k = KIT[id], dir = round(atan2(B.z - A.z, B.x - A.x) / (PI / 12)) * PI / 12, u = cos(dir), v = sin(dir), n = max(1, min(30, round(dist(A, B) / LEN))), L = n * LEN, gap = 2.2, step = k.w + gap, m = Math.floor((L + gap) / step), pad = (L - m * step + gap) / 2, off = 1.6 + 2.2 + k.d / 2;
  const out = Array.from({ length: n }, (_, i) => ({ id: 'path', x: A.x + u * LEN * (i + .5), z: A.z + v * LEN * (i + .5), a: -dir }));
  for (let i = 0; i < m; i++) for (const s of two ? [1, -1] : [1]) { const t = pad + k.w / 2 + i * step; out.push({ id, x: A.x + u * t - v * s * off, z: A.z + v * t + u * s * off, a: atan2(v * s, -u * s) }); } return out;
}
function updateStreet() {
  const L = streetPlan(), key = ghost.id + L.map(q => q.x.toFixed(1) + q.z.toFixed(1)).join(); ghost.t = (ghost.t || 0) - 1; if (key === ghost.key && ghost.t > 0) return; ghost.key = key; ghost.t = 40;
  while (ghost.list.length > L.length) ghost.list.pop().m.removeFromParent(); const c = {}; let good = 0, all = 0, err = '', len = 0;
  L.forEach((q, i) => {
    let g = ghost.list[i]; if (g?.id !== q.id) { g?.m.removeFromParent(); const m = new THREE.Group(), n = PAVED[q.id] ? 'road' : q.id; for (const s of ['', '_roof']) if (KIT[n + s]) m.add(part(n + s, okM, { cast: false })); X.scene.add(m); g = ghost.list[i] = { m, id: q.id }; }
    const way = PAVED[q.id], add = R.buildCost(q.id), next = { ...c }; for (const k in add) next[k] = (next[k] || 0) + add[k]; let e = whyBp(q); if (way && W.pace(q.x, q.z) > 1.21) e = 'Дорога уже есть'; if (!e && !R.has(next)) e = 'Не хватает материалов'; if (!e) { Object.assign(c, next); way ? len += LEN : good++; } else if (!way) err = e; if (!way) all++;
    g.q = q; g.ok = !e; g.m.position.set(q.x, W.heightAt(q.x, q.z) + (way ? .03 : 0), q.z); g.m.rotation.y = q.a; g.m.scale.z = way ? .5 : 1; g.m.traverse(o => { if (o.isMesh) o.material = e && !(way && W.pace(q.x, q.z) > 1.21) ? badM : okM; });
  });
  ghost.good = good; ghost.err = err || 'Протяни улицу длиннее'; info(`<b>Улица: ${ui.name(ghost.id).toLowerCase()}, ${good} из ${all || 0}</b>${len ? ` дорожка ${len} м` : ''} ${good ? ui.cost(c) : `<s>${ghost.err}</s>`}${err && good ? `<em>${err}: ${all - good}</em>` : ''}`); able(good && R.has(c)); ghost.sum = c;
}
function okStreet() {
  ghost.key = ''; ghost.t = 0; updateStreet(); const L = ghost.list.filter(g => g.ok).map(g => g.q), n = L.filter(q => !PAVED[q.id]).length; if (!n) return ui.msg(ghost.err, 'bad'); if (!R.pay(ghost.sum)) return ui.msg('Не хватает материалов', 'bad'); X.hero.A.do('Build'); X.snd('chop');
  for (const q of L) raise(q.id, q); stop(); W.pave(ways(), 1); X.grass(); R.xp(8 * n); R.train('craft', 2 * n); X.sync(); R.check(); ui.msg(`Улица готова, новых домов: ${n}${felled ? `, срублено деревьев: ${felled}` : ''}`, 'good'); felled = 0;
}

// ---------- кнопки у призрака ----------
let drag = 0, grid0 = null; const info = t => { const i = $('p-info'); if (i && i.dataset.h !== t) { i.dataset.h = t; i.innerHTML = t; } }, able = v => { for (const k of ['p-ok', 'p-more']) { const b = $(k); if (b) b.disabled = !v; } };
/** Кнопки держатся вокруг постройки и не вылезают за экран; пока палец тянет, их нет */
function seat() {
  const e = $('pring'); if (!e) return; const on = !!ghost.id && !drag && !ui.isOpen(); if (e.hidden === on) e.hidden = !on; if (!on) return; const G = ghost.list.filter(g => !ghost.st || g.id !== 'path'), L = G.length ? G : ghost.list; if (!L.length) return; let x = 0, z = 0; for (const g of L) { x += g.m.position.x / L.length; z += g.m.position.z / L.length; }
  const k = W.uiZoom.v, p = X.toScreen(x, W.heightAt(x, z) + 1, z), q = X.toScreen(x + half(ghost.id) * Math.SQRT1_2, W.heightAt(x, z) + 1, z - half(ghost.id) * Math.SQRT1_2), r = max(66, min(ghost.st || isLine(ghost.id) ? 70 : 120, hypot(q[0] - p[0], q[1] - p[1]) / k + 26)), w = innerWidth / k, h = innerHeight / k, tall = h > w, rx = min(r + 26, w / 2 - 56);
  const top = tall ? 214 : vil.on ? 132 : 90, low = vil.on ? 106 : 130, ry = max(40, min(r * .8, (h - top - low - 22) / 2)), X0 = max(rx + 52, min(w - rx - 52, p[0] / k)), Y0 = max(top + ry, min(h - low - ry - 22, p[1] / k)); const s = `translate(${X0 | 0}px,${Y0 | 0}px)`; if (e.style.transform !== s) { e.style.transform = s; e.style.setProperty('--rx', (rx | 0) + 'px'); e.style.setProperty('--ry', (ry | 0) + 'px'); }
}
/** Клетки земли вокруг призрака: видно, куда он встанет */
function net() {
  const on = ghost.id && ghost.grid && !isLine(ghost.id) && !ghost.st && !ghost.bp && ghost.list.length; if (!on) { if (grid0) grid0.visible = false; return; } const N = 7, S2 = 2, cx = round(ghost.list[0].m.position.x / S2) * S2, cz = round(ghost.list[0].m.position.z / S2) * S2, key = cx + '|' + cz;
  if (!grid0) { const g = new THREE.BufferGeometry(), n = (2 * N + 1) * 2 * N * 2 * 2; g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(n * 4), 4)); grid0 = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, depthTest: false, toneMapped: false })); grid0.frustumCulled = false; grid0.renderOrder = 8; X.scene.add(grid0); }
  grid0.visible = true; if (grid0.k === key) return; grid0.k = key; const P = grid0.geometry.attributes.position, K = grid0.geometry.attributes.color; let i = 0; const put = (a, b) => { const x = cx + a * S2, z = cz + b * S2; P.setXYZ(i, x, W.heightAt(x, z) + .12, z); K.setXYZW(i++, 1, 1, 1, max(0, 1 - hypot(a, b) / N) * .5); };
  for (let a = -N; a <= N; a++) for (let b = -N; b < N; b++) { put(a, b); put(a, b + 1); put(b, a); put(b + 1, a); } P.needsUpdate = K.needsUpdate = true;
}
/** Что даст постройка, одной строкой */
const gives = id => { const H = D.HOUSES[id]; if (!H) return D.BUILD[id].t; const k = D.KINDS[R.kind(id)]; return k ? `${k.f}: ${round(k.v[0] * (D.BIG[id] || 1))} ${k.t}` : ''; };
export function update(force) {
  if (!ghost.id) return; seat(); if (ghost.st) return updateStreet(); if (ghost.bp) return updateBp(); if (!ghost.held && !ghost.from) Object.assign(ghost, front(half(ghost.id) + 1.8));
  const L = pieces(), id = ghost.id; while (ghost.list.length > L.length) ghost.list.pop().m.removeFromParent(); while (ghost.list.length < L.length) { const m = new THREE.Group(); const n = PAVED[id] ? 'road' : id; m.add(part(n, okM, { cast: false })); for (const s of ['_roof']) if (KIT[n + s]) m.add(part(n + s, okM, { cast: false })); if (KIT[n].spin) { const v = part(KIT[n].spin[0], okM, { cast: false }); v.position.set(...KIT[n].spin.slice(1)); m.add(v); } X.scene.add(m); ghost.list.push({ m }); }
  const key = L.map(q => q.x.toFixed(2) + q.z.toFixed(2) + q.a.toFixed(2)).join(); ghost.t = (ghost.t || 0) - 1; if (key === ghost.key && !force && ghost.t > 0) return; ghost.key = key; ghost.t = 15; let left = 24; const cost = R.buildCost(id); while (left && !R.has(times(cost, left))) left--;
  let good = 0, err = ''; L.forEach((q, i) => { const g = ghost.list[i], e = why(q) || (good >= left ? 'Не хватает материалов' : ''); g.q = q; g.ok = !e; if (e) err = e; else good++; g.m.position.set(q.x, baseY(id, q.x, q.z) + (PAVED[id] ? .02 : 0), q.z); g.m.rotation.y = q.a; g.m.scale.set(1, 1, id === 'path' ? .5 : 1); g.m.traverse(c => { if (c.isMesh) c.material = e ? badM : okM; }); });
  ghost.good = good; ghost.err = err; net(); const n = max(1, good), t = `<b>${ui.name(id)}${L.length > 1 ? ` ×${good}` : ''}</b> ${err && !good ? `<s>${err}</s>` : ui.cost(times(cost, n))}<small>${gives(id)}</small>`; const q = L[0], H = D.HOUSES[id], r = S.d.town && Layout.reach(id); Layout.ring(X.scene, q.x, q.z, r); const tt = t + (H && S.d.town ? Layout.chips(q.x, q.z, id, half(id) * .6) : r ? `<em>Обслужит зданий: ${Layout.serves(q.x, q.z, r)}</em>` : ''); info(tt); able(good);
}
const times = (c, n) => Object.fromEntries(Object.entries(c).map(([k, v]) => [k, v * n]));
/** more — поставить и сразу взяться за такую же рядом */
export function ok(more) {
  if (ghost.st) return okStreet(); if (ghost.bp) return okBp(); if (!ghost.id) return; update(1); const id = ghost.id, L = ghost.list.filter(g => g.ok).map(g => g.q); if (!L.length) return ui.msg(ghost.err || 'Здесь нельзя', 'bad'); const K = ghost.keep; if (!K && !R.pay(times(R.buildCost(id), L.length))) return ui.msg('Не хватает материалов', 'bad'); X.hero.A.do('Build'); X.snd('chop');
  if (K) { ghost.keep = null; if (K.n) S.built.splice(S.built.indexOf(K.n), 1); else S.put.splice(S.put.indexOf(K.p), 1); L.length = 1; }
  for (const q of L) { raise(id, q, K); for (let i = 0; i < (D.HOUSES[id] ? 26 : 5); i++) X.puff(q.x + (Math.random() - .5) * half(id) * 1.4, W.heightAt(q.x, q.z) + .3, q.z + (Math.random() - .5) * half(id) * 1.4, { life: 1, size: .4, grow: 1.1, vy: .9, spread: 1.4, a: .3, col: [.6, .54, .46] }); }
  if (PAVED[id]) W.pave(L.map(q => ({ ...q, id }))); X.grass(); if (!K) { R.xp(6 + 4 * L.length); R.train('craft', 1 + L.length); } ui.msg(K ? 'Перенесено' : (L.length > 1 ? `Построено: ${L.length}` : 'Построено') + (felled ? `, срублено деревьев: ${felled}` : ''), 'good'); felled = 0; X.sync(); if (id === 'flag' && !S.d.town) { S.d.town = S.day; X.founded(L[0]); } R.check(); if (K || !R.has(R.buildCost(id)) || !(isLine(id) || more)) return stop();
  if (more && !isLine(id)) beside(L[0]);
  if (isLine(id)) { const q = L[L.length - 1], e = { x: q.x + cos(q.a) * 1.5, z: q.z - sin(q.a) * 1.5 }; Object.assign(ghost, { from: e, x: e.x + cos(q.a) * 3, z: e.z - sin(q.a) * 3, held: 1 }); } update(1);
}
/** Следующая такая же встаёт рядом с прошлой: справа, слева, сзади или спереди, где свободно */
function beside(q) { const k = KIT[ghost.id], w = (k.w || k.box?.[0] || (k.r || .5) * 2) + (k.w ? 2.4 : .9), d = (k.d || k.box?.[1] || (k.r || .5) * 2) + (k.w ? 3 : .9), c = cos(q.a), s = sin(q.a); for (const [i, j] of [[1, 0], [-1, 0], [2, 0], [-2, 0], [0, -1], [0, 1], [3, 0], [-3, 0]]) { const p = { x: q.x + i * w * c + j * d * s, z: q.z - i * w * s + j * d * c, a: q.a }; if (!why(p)) { Object.assign(ghost, p, { held: 1 }); return; } } }
/** Дорожка от крыльца нового дома к улице перед ратушей: сперва переулок, потом сама улица */
function lane(c, a, q, d) {
  const x = q.x + sin(q.a) * d - c.x, z = q.z + cos(q.a) * d - c.z, u = x * cos(a) - z * sin(a), v = x * sin(a) + z * cos(a), V = 10.5, L = [], line = (n, f) => { for (let i = 0; i <= n; i++) L.push(f(n ? i / n : 0)); }, S0 = 2.4;
  line(round(abs(v - V) / S0), t => [u, v + (V - v) * t, PI / 2]); line(round(abs(u) / S0), t => [u * (1 - t), V, 0]); ghost.id = 'path'; const R0 = [];
  for (const [i, j, r] of L) { const p = { hp: D.BUILD.path.hp, ...mark, id: 'path', x: +(c.x + i * cos(a) + j * sin(a)).toFixed(2), z: +(c.z - i * sin(a) + j * cos(a)).toFixed(2), a: a + r }; if (X.zoneAt(p.x, p.z) !== 'me' || why(p) || placed.some(o => !PAVED[o.p.id] && dist(o, p) < o.half + 1)) continue; S.put.push(p); addPlaced(p); clearNodes(p.x, p.z, 1.4); R0.push(p); }
  ghost.id = null; if (R0.length) W.pave(R0);
}
/** Дорожки между своими зданиями: кратчайшая сеть от крыльца к крыльцу, по готовым дорогам бесплатно. path — поиск пути */
export function roads(path) {
  stop(); S = R.S; const B = W.buildings.filter(b => S.b[b.id]?.o === 'me' && dist(b, vil.on ? vil : X.hero) < 140), door = b => b.toWorld(0, b.m.d / 2 + 1.6, {}); if (B.length < 2) return ui.msg('Соединять нечего: нужно хотя бы два своих здания', 'bad');
  const D1 = B.map(door), on = [0], off = B.map((_, i) => i).slice(1), P = []; while (off.length) { let b = null, q = 1e9; for (const i of on) for (const j of off) { const d = dist(D1[i], D1[j]); if (d < q) { q = d; b = [i, j]; } } on.push(b[1]); off.splice(off.indexOf(b[1]), 1); if (q > 80) continue;
    let L = path(D1[b[0]].x, D1[b[0]].z, D1[b[1]].x, D1[b[1]].z); if (!L) continue; L = [D1[b[0]], ...L]; for (let k = 0; k < 3; k++) L = L.map((p, i) => i && i < L.length - 1 ? { x: (L[i - 1].x + p.x * 2 + L[i + 1].x) / 4, z: (L[i - 1].z + p.z * 2 + L[i + 1].z) / 4 } : p);
    let left = 0; for (let i = 1; i < L.length; i++) { const A = L[i - 1], C = L[i], l = dist(A, C), a = -atan2(C.z - A.z, C.x - A.x); while (left <= l) { const t = l ? left / l : 0; P.push({ x: +(A.x + (C.x - A.x) * t).toFixed(2), z: +(A.z + (C.z - A.z) * t).toFixed(2), a: +a.toFixed(2) }); left += 2.5; } left -= l; } }
  ghost.id = 'path'; const cost = R.buildCost('path'), done = []; let lack = 0; for (const q of P) { if (W.pace(q.x, q.z) > 1.21 || placed.some(o => PAVED[o.p.id] ? dist(o, q) < 1.7 : dist(o, q) < o.half + .8) || W.buildingAt(q.x, q.z, .2)) continue; if (!R.pay(cost)) { lack++; continue; } const p = { hp: D.BUILD.path.hp, ...mark, id: 'path', ...q }; S.put.push(p); addPlaced(p); clearNodes(p.x, p.z, 1.4); done.push(p); }
  ghost.id = null; if (done.length) { W.pave(done); X.grass(); X.sync(); X.snd('chop'); R.train('craft', 2); } ui.msg(done.length ? `Проложено дорожек: ${done.length}${lack ? `. На ${lack} не хватило камня` : '. По ним ходят на 20% быстрее'}` : lack ? 'Не хватает камня' : 'Дома уже соединены', done.length ? 'good' : lack ? 'bad' : ''); return done.length;
}
// ---------- стена по границе ----------
export const FENCES = ['fence_wood', 'fence_net', 'wall', 'swall', 'mwall'];
const FENCE = /^(fence_|[ms]?wall$|m?gate$|wire)/, gateOf = id => /^[ms]wall$/.test(id) && !C.locked('mgate') && (!D.BUILD.mgate.tech || C.tech(D.BUILD.mgate.tech)) ? 'mgate' : 'gate';
/** Замкнутая цепь кусков по краю земли. g — круги своей земли, q — ответ rim(): середина и слабое место. Дома обходит изнутри, на дорогах и дорожках ставит ворота; have — здесь уже закрыто */
export function ringPlan(g, q, id = 'wall') {
  const M = 720, c = q.c, R0 = [], out = [], bad = (x, z) => X.zoneAt(x, z) !== 'me' || W.buildingAt(x, z, 1.3), at = (r, i) => ({ x: c.x + sin(i * 2 * PI / M) * r, z: c.z + cos(i * 2 * PI / M) * r });
  for (let i = 0; i < M; i++) { const u = sin(i * 2 * PI / M), v = cos(i * 2 * PI / M); let r = 0; for (const o of g) { const x = o.x - c.x, z = o.z - c.z, b = x * u + z * v, e = b * b - x * x - z * z + (o.r - 1.6) ** 2; if (e > 0) r = max(r, b + Math.sqrt(e)); } let k = r; for (; k > r * .5; k -= .7) { const p = at(k, i); if (!bad(p.x, p.z)) break; } R0.push(k > r * .5 ? k : r); }
  const pts = R0.map((_, i) => { let r = 1e9; for (let k = -3; k <= 3; k++) r = min(r, R0[(i + k + M) % M]); return at(r, i); }), s = round(q.gap / (2 * PI) * M) % M, put = (A, B) => { const p = { x: (A.x + B.x) / 2, z: (A.z + B.z) / 2, a: -atan2(B.z - A.z, B.x - A.x), id }; out.push(p); }; let cur = pts[s];
  for (let i = 1; i <= M; i++) { const A = pts[(s + i - 1) % M], B = pts[(s + i) % M]; let t0 = 0; while (dist(cur, B) >= LEN) { let lo = t0, hi = 1; for (let k = 0; k < 12; k++) { const t = (lo + hi) / 2; dist(cur, { x: A.x + (B.x - A.x) * t, z: A.z + (B.z - A.z) * t }) < LEN ? lo = t : hi = t; } const n = { x: A.x + (B.x - A.x) * hi, z: A.z + (B.z - A.z) * hi }; put(cur, n); cur = n; t0 = hi; } }   // t0: на длинном скачке границы искать только вперёд, иначе цепь ходит туда-сюда вечно
 if (dist(cur, pts[s]) > .7) put(cur, pts[s]);
  const walls = placed.filter(o => FENCE.test(o.p.id)).map(o => { const x = o.x - c.x, z = o.z - c.z, d = hypot(x, z); return { d, u: x / d, v: z / d }; }), big = placed.filter(o => !PAVED[o.p.id] && !FENCE.test(o.p.id) && o.half > 1.2), pave = placed.filter(o => PAVED[o.p.id]);
  for (const p of out) { const x = p.x - c.x, z = p.z - c.z, d = hypot(x, z); p.have = walls.some(w => w.d > d * .6 && abs(x * w.v - z * w.u) < 1.45 && x * w.u + z * w.v > 0) || big.some(o => dist(o, p) < o.half + 1) || !!W.inLake(p.x, p.z) || !!W.buildingAt(p.x, p.z, .4); p.road = W.ground(p.x, p.z).road > .45 || pave.some(o => dist(o, p) < 1.9); }
  let last = -9, n = out.length; const gate = i => { const p = out[i]; if (!p || p.have) return; p.id = gateOf(id); p.gate = 1; last = i; }; for (let i = 0; i < n; i++) if (out[i].road && !(i && out[i - 1].road)) { let j = i; while (j < n && out[j].road) j++; const m = (i + j - 1) >> 1; if (m - last > 4) gate(m); }
  if (!out.some(p => p.gate) && !placed.some(o => /gate$/.test(o.p.id) && dist(o, c) < 160)) gate(out.findIndex(p => !p.have)); return out;
}
/** Ставит недостающие куски, пока хватает материалов. day — вечерняя бригада: берёт только со склада и не трогает последнюю треть. Возвращает, сколько поставлено */
export function ringBuild(L, day) {
  S = R.S; let n = 0; const T = day && R.town().cap / 3, f = v => +v.toFixed(2); crew = day ? 1 : 0;
  for (const q of L) { if (q.have) continue; const c = R.buildCost(q.id); if (day) { if (n >= day || Object.entries(c).some(([k, v]) => (S.stock[k] || 0) - v < T)) break; for (const k in c) S.stock[k] -= c[k]; } else if (!R.has(c) || !R.pay(c)) break; const p = { hp: D.BUILD[q.id].hp, ...mark, id: q.id, x: f(q.x), z: f(q.z), a: f(q.a) }; S.put.push(p); addPlaced(p); clearNodes(p.x, p.z, 2.1); q.have = 1; n++; }
  crew = felled = 0; if (n) { X.grass(); X.sync(); if (!day) { X.snd('chop'); R.xp(6 + 2 * n); R.train('craft', 1 + n / 4); } R.check(); } return n;
}
/** Премьер строит сам, на своей земле, вокруг ратуши: дома лицом к площади, огороды и цеха дальше, вышки по краю. Проход к крыльцу свободен */
const DECO = { lantern: 9, bench: 7, flowers: 6 }, RING = { well: 12, tent: 17, storage: 20, farm: 24, field: 30, tower: 36, market: 16 };
export function auto(id, at) {
  if (mode()) return 0; S = R.S; at ||= Layout.where(id); const hs = at ? null : C.hall(), c = at || hs && W.buildings.find(b => b.id === hs[0]) || placed.find(o => o.p.id === 'flag'); if (!c) return 0; const H = D.HOUSES[id], a = c.a || 0, h = half(id), st = min(h * 2 + 1.2, H ? 9 : 99), L = [], N = Math.ceil(66 / st); ghost.id = id;
  for (let i = -N; i <= N; i++) for (let j = -N; j <= N; j++) if (hs && !DECO[id] && j > 0 && j * st < 26 && abs(i * st) < h + 3) continue; else L.push([i * st, j * st]); const ways = DECO[id] ? placed.filter(o => PAVED[o.p.id]).map(o => [(o.x - c.x) * cos(a) - (o.z - c.z) * sin(a), (o.x - c.x) * sin(a) + (o.z - c.z) * cos(a)]) : [], far = p => ways.length ? abs(min(...ways.map(w => hypot(p[0] - w[0], p[1] - w[1]))) - 2) * 9 + hypot(...p) * .3 : abs(hypot(...p) - (at ? 9 : RING[id] || (DECO[id] ? 11 : 27))), key = new Map(L.map(p => [p, far(p)])); L.sort((p, q) => key.get(p) - key.get(q));
  const spot = L.map(([u, v]) => ({ x: +(c.x + u * cos(a) + v * sin(a)).toFixed(2), z: +(c.z - u * sin(a) + v * cos(a)).toFixed(2), a: H ? a + round(atan2(-u, -v) / (PI / 2)) * PI / 2 : a })).find(q => X.zoneAt(q.x, q.z) === 'me' && !why(q) && W.ground(q.x, q.z).road < .2 && !(DECO[id] && placed.some(o => o.p.id === id && dist(o, q) < DECO[id])) && !W.buildings.some(b => dist(b, q) < b.R + h + (H ? -1 : 1.5))); ghost.id = null; if (!spot) return 0; crew = 1;
  if (H) { const n = ['my' + Date.now().toString(36) + S.built.length, id, spot.x, spot.z, round(spot.a * 180 / PI / 15) * 15, 'me']; S.built.push(n); S.b[n[0]] = { o: 'me', l: 1, c: 100, k: KIT[id].loot.map((_, i) => i), ...mark }; addHouse(n, 1); if (hs) lane(c, a, spot, KIT[id].d / 2 + 1.2); } else { const p = { hp: D.BUILD[id].hp, id, ...mark, ...spot }; if (/well|farm|field/.test(id)) p.w = 0; S.put.push(p); addPlaced(p); clearNodes(p.x, p.z, h + .7); }
  crew = felled = 0; X.grass(); X.sync(); R.check(); return 1;
}
/** С сеткой поворот на 45°, без неё на 15° */
export const rotate = d => { if (ghost.st) { const { from: a, to: b } = ghost.st, x = (a.x + b.x) / 2, z = (a.z + b.z) / 2, t = PI / 6 * d, r = p => ({ x: x + (p.x - x) * cos(t) - (p.z - z) * sin(t), z: z + (p.x - x) * sin(t) + (p.z - z) * cos(t) }); ghost.st.from = r(a); ghost.st.to = r(b); return update(1); } const st = isLine(ghost.id) || ghost.grid ? PI / 4 : PI / 12; ghost.a = round((ghost.a + st * d) / (PI / 12)) * PI / 12; if (isLine(ghost.id) && ghost.from) { const L = max(3, dist(ghost, ghost.from)), a = round(-atan2(ghost.z - ghost.from.z, ghost.x - ghost.from.x) / (PI / 4)) * PI / 4 + PI / 4 * d; ghost.x = ghost.from.x + cos(a) * L; ghost.z = ghost.from.z - sin(a) * L; } update(1); };
export function grid() { ghost.grid = ghost.grid ? 0 : 1; localStorage.setItem('pepel3d-grid', ghost.grid); bar(); update(1); }

// ---------- палец по земле ----------
/** Нажатие и протяжка. p — точка земли, phase: 0 начало, 1 движение, 2 конец */
export function touch(p, phase) {
  if (phase === 2) { drag = 0; return; } if (!p) return; if (phase === 1 && ghost.id) drag = 1; const far = !vil.on && dist(p, X.hero) > 34 + hypot(pan.x, pan.z); if (edit) { if (phase === 0) pickAt(p); return; } if (!ghost.id || far) return; if (ghost.st) { const t = ghost.st; if (phase === 0) { t.end = dist(p, t.to) < 5 ? 'to' : dist(p, t.from) < 5 ? 'from' : ''; if (!t.end) { t.from = snap(p, 'path'); t.to = { ...t.from }; t.end = 'to'; } } else t[t.end || 'to'] = { x: p.x, z: p.z }; return update(1); } if (isLine(ghost.id)) { if (phase === 0) { ghost.from = snap(p, ghost.id); } } ghost.held = 1; ghost.x = p.x; ghost.z = p.z; if (D.HOUSES[ghost.id] && phase === 0) ghost.a = faceRoad(p.x, p.z) ?? ghost.a; update(1);
}
/** Выбрать постройку для правки: её красят, переносят и сносят кнопки p-tint, p-move, p-del */
export function choose(o) { S = R.S; if (edit?.o) glow(edit.o, 0); edit = o ? { o } : null; if (o) glow(o, 1); }
export const chosen = () => edit?.o;
/** Своя постройка или здание под точкой */
export function at(p) { let b = null, d = 2.2; for (const o of placed) { const k = dist(o, p) - o.half * .7; if (k < d) { d = k; b = o; } } const h = W.buildingAt(p.x, p.z, .6); if (h && R.S.b[h.id]?.o === 'me' && (!b || d > .6)) b = h; return b; }
function pickAt(p) { choose(at(p)); edit ||= { o: null }; bar(); }
/** Вырубить лес вокруг героя на своей земле */
export function clearing(p) { S = R.S; const h = p || X.hero; if (X.zoneAt(h.x, h.z) !== 'me') return ui.msg('Расчищать можно только свою землю', 'bad'); felled = 0; clearNodes(h.x, h.z, 11, q => (q.kind === 'tree' || q.kind === 'rock') && dist(q, h) < 11 && X.zoneAt(q.x, q.z) === 'me'); if (!p) { h.A.do('Swing'); S.h.st = 0; } X.snd('chop'); X.grass(); ui.msg(felled ? `Поляна готова, срублено деревьев: ${felled}` : 'Рубить тут нечего', felled ? 'good' : ''); felled = 0; }
const idOf = o => o.obj ? o.type : o.p.id, back = o => Object.fromEntries(Object.entries(R.buildCost(idOf(o))).map(([k, n]) => [k, Math.floor(n * .5)]).filter(q => q[1]));
export const canMove = o => !o.obj || myDyn.includes(o);
export function demolish(full) {
  S = R.S;   const o = edit?.o; if (!o) return; if (!canMove(o)) return ui.msg('Это здание стояло тут до тебя: снести нельзя', 'bad'); const id = idOf(o), a = o.obj ? o.a : o.p.a, K = full && (o.obj ? { n: S.built.find(n => n[0] === o.id), s: S.b[o.id] } : { p: o.p }); if (!full) for (const [k, n] of Object.entries(back(o))) R.add(k, n); X.snd('crash', .5); for (let i = 0; i < 14; i++) X.puff(o.x, W.heightAt(o.x, o.z) + .5, o.z, { life: 1, size: .5, grow: 1, vy: 1, spread: 3, a: .35, col: [.5, .45, .4] });
  if (o.obj) { o.obj.removeFromParent(); W.buildings.splice(W.buildings.indexOf(o), 1); myDyn.splice(myDyn.indexOf(o), 1); S.built = S.built.filter(n => n[0] !== o.id); delete S.b[o.id]; W.dropPad(o); X.sync(); } else removePlaced(o); X.grass(); edit.o = null; if (K) { if (K.n) { S.built.push(K.n); S.b[o.id] = K.s; } else S.put.push(K.p); place(id); ghost.keep = K; ghost.a = a; Object.assign(ghost, { x: o.x, z: o.z, held: vil.on }); update(1); }   // до установки постройка остаётся в сохранении на старом месте
   else { ui.msg('Снесено, половина материалов у тебя', 'good'); bar(); }
}
export function paint(n) { S = R.S; const o = edit?.o; if (!o) return; const s = o.obj ? S.b[o.id] : o.p; if (!s) return; const i = n ?? (COLORS.indexOf(s.tint || '#ffffff') + 1) % COLORS.length; s.tint = i ? COLORS[i] : undefined; if (o.obj) { o.tint = s.tint; o.refresh(); } else o.mesh.children[0].material = matOf(o.p); X.snd('item'); }
function bar() {
  if (!ghost.id) $('pring').hidden = true; if (vil.on && !ghost.id) { $('place').hidden = true; return vil.sync(); } const b = $('place'); b.hidden = false; b.classList.remove('top'); const B = (a, t, c = '', off) => `<button data-a="${a}" ${a === 'p-ok' ? 'id="p-ok"' : ''} class="${c}" ${off ? 'disabled' : ''}>${t}</button>`; if (edit) { const o = edit.o; b.innerHTML = `<p id="p-info">${o ? `<b>${o.obj ? o.name : ui.name(o.p.id)}</b> ${canMove(o) ? 'вернётся: ' + (R.costText(back(o)) || 'ничего') : 'можно перекрасить'}` : 'Нажми на постройку, которую хочешь изменить'}</p>${o ? `${B('p-del', 'Снести', 'bad', !canMove(o))}${B('p-move', 'Перенести', '', !canMove(o))}${B('p-tint', 'Цвет', '', PAVED[o.p?.id])}` : ''}${o ? '' : B('p-wood', 'Расчистить поляну')}${B('p-no', 'Готово', 'pri')}`; return; }
  b.innerHTML = `<p id="p-info"></p>${ghost.st ? B('p-side', ghost.st.two ? 'Обе стороны' : 'Одна сторона', 'on') : ghost.bp ? '' : B('p-grid', 'Сетка', ghost.grid ? 'on' : '')}${PAVED[ghost.id] ? B('roads', 'Соединить дома') : ''}`; b.classList.toggle('top', !!vil.on);
  const e = $('pring'), many = !ghost.st && !ghost.bp && !ghost.keep && !isLine(ghost.id); e.innerHTML = `${B('p-ok', ghost.st ? 'Построить улицу' : ghost.keep ? 'Сюда' : 'Готово', 'pri t')}${B('p-rot:1', 'Поворот', 'l')}${B('p-no', 'Отмена', 'r')}${many ? '<button data-a="p-more" id="p-more" class="b">Ещё такой</button>' : ''}`; seat();
}

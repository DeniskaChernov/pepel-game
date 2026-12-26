// Действие: особые мертвецы, главари, взрывы, рывок, набеги, события на карте, ловушки и турели. Состояние событий в S.d.acts, числа в data.js.
import * as Phys from './physics.js';
import * as THREE from 'three';
import { KIT, part, mat } from './gfx.js';
import * as W from './world.js';
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as deep from './deep.js';
import * as tales from './tales.js';
import * as Capers from './capers.js';
import * as Wild from './wild.js';
import * as ui from './ui.js';
import * as Blaze from './blaze.js';
import * as Dead from './dead.js';
import * as More from './events.js';
import * as Bots from './bots.js';
import * as Drama from './drama.js';
import * as Arms from './arms.js';
import * as Yard from './yard.js';

const { sin, cos, PI, max, min, hypot, floor, random, round, abs, atan2 } = Math, pick = a => a[floor(random() * a.length)], dist = (a, b) => hypot(a.x - b.x, a.z - b.z), clamp = (v, a, b) => max(a, min(b, v)), wrap = a => { while (a > PI) a -= 2 * PI; while (a < -PI) a += 2 * PI; return a; };
let X, S, d; const tele = [], clouds = [], now = () => S.day * 24 + S.t; export let raidOn = null, bossOn = null;
export function init(ctx) { X = ctx; }

// ---------- угроза на земле: круг или полоса, которая заполняется ----------
const G1 = new THREE.CircleGeometry(1, 40).rotateX(-PI / 2), G2 = new THREE.PlaneGeometry(1, 1).rotateX(-PI / 2).translate(0, 0, .5), TM = o => new THREE.MeshBasicMaterial({ color: '#ff4a30', transparent: true, opacity: o, depthWrite: false });
/** r — радиус или длина полосы, w — ширина полосы, через t секунд вызывает f */
export function warn(x, z, r, t, f, w, a = 0) { const g = new THREE.Group(), y = max(W.heightAt(x, z), W.heightAt(x + r * .6, z), W.heightAt(x - r * .6, z), W.heightAt(x, z + r * .6), W.heightAt(x, z - r * .6)), base = new THREE.Mesh(w ? G2 : G1, TM(.2)), fill = new THREE.Mesh(w ? G2 : G1, TM(.38)); g.add(base, fill); g.position.set(x, y + .12, z); g.rotation.y = a; base.scale.set(w || r, 1, r); g.renderOrder = 2; X.scene.add(g); tele.push({ g, fill, r, w, t, T: t, f }); }
function warnStep(dt) { for (const q of [...tele]) { q.t -= dt; const k = 1 - max(0, q.t) / q.T; q.fill.scale.set(q.w || q.r * k, 1, q.r * k); if (q.t <= 0) { q.g.removeFromParent(); q.g.children.forEach(m => m.material.dispose()); tele.splice(tele.indexOf(q), 1); q.f?.(); } } }

// ---------- взрывы, дым, споры ----------
export function boom(x, z, r = 4, dmg = 160, safe) {
  Yard.boom(x, z, r); const y = X.floorY(x, z), h = X.hero; for (let i = 0; i < 46; i++) { const a = random() * 6.28, q = random() * r * .5; X.puff(x + sin(a) * q, y + .3, z + cos(a) * q, { life: .35 + random() * .5, size: .9, grow: .9, vy: 3, spread: r * 2.2, a: .9, col: [1, .45 + random() * .35, .12] }); } for (let i = 0; i < 26; i++) X.puff(x, y + .6, z, { life: 1.6 + random(), size: .9, grow: 2.6, vy: 1.6, spread: r * 1.1, a: .4, col: [.16, .15, .14] });
  for (let i = 0; i < 16; i++) X.puff(x, y + .3, z, { life: 1, size: .12, vy: 6, spread: 9, g: 12, col: [.3, .26, .2] }); Phys.blast(x, z, r); Phys.burst(x, y + .4, z, 22, [.3, .25, .2], 7, .14); X.flash(x, y + 1.5, z); X.snd('boom'); X.view.shake = max(X.view.shake, clamp(.9 - dist(h, { x, z }) / 40, 0, .7)); h.noise = max(h.noise, 55);
  const see = q => W.clear(x, z, q.x, q.z); for (const e of [...X.foes]) { const k = dist(e, { x, z }); if (k < r + .4 && see(e)) X.hitFoe(e, dmg * (1.15 - k / r * .6), atan2(e.x - x, e.z - z), 1.1, 'fire'); } for (const m of [...X.men]) if ((m.f === 'band' || !safe) && dist(m, { x, z }) < r && see(m)) X.hitMan(m, dmg * .7); const k = dist(h, { x, z }); if (!safe && k < r && see(h)) X.hurt(dmg * .28 * (1 - k / r * .6)); for (const o of [...X.placed]) if (!safe && dist(o, { x, z }) < r * .7) X.hitPlaced(o, dmg * .5);
}
export const cloud = (x, z, r = 3.2, t = 6) => clouds.push({ x, z, r, t });
function cloudStep(dt) { for (const c of [...clouds]) { c.t -= dt; if (c.t <= 0) { clouds.splice(clouds.indexOf(c), 1); continue; } if (random() < dt * 26) { const a = random() * 6.28, q = Math.sqrt(random()) * c.r; X.puff(c.x + sin(a) * q, X.floorY(c.x, c.z) + .3 + random(), c.z + cos(a) * q, { life: 1.4, size: .7, grow: .8, vy: .4, spread: .5, a: .3 * min(1, c.t), col: [.66, .74, .42] }); } if (dist(c, X.hero) < c.r && !X.hero.car && W.clear(c.x, c.z, X.hero.x, X.hero.z)) { c.h = (c.h || 0) + dt; if (c.h > .7) { c.h = 0; if (!(R.count('mask') && d.filt > 0)) { deep.infect(2.2); X.hurt(3); } } } } }
/** Плевок: зелёный ком летит дугой */
export function glob(e, x, z, col) { const y = X.floorY(e.x, e.z) + 1.5, n = 14; for (let i = 0; i < n; i++) X.after(i * .05, () => { const k = (i + 1) / n; for (let j = 0; j < 2; j++) X.puff(e.x + (x - e.x) * k, y * (1 - k) + X.floorY(x, z) * k + sin(k * PI) * 2, e.z + (z - e.z) * k, { life: .35, size: .3, spread: .3, a: .9, col }); }); }
/** Бросок гранаты: летит дугой в ближайшего врага или вперёд */
export function nade() { const h = X.hero, T = X.aim(14), q = T ? min(13, dist(h, T)) : 8; if (T) h.a = atan2(T.x - h.x, T.z - h.z); const tx = h.x + sin(h.a) * q, tz = h.z + cos(h.a) * q; R.take('grenade', 1); h.A.do('Throw'); X.snd('swing'); X.after(.3, () => { const m = part('w_grenade', mat('held')); X.scene.add(m); fly.push({ m, x0: h.x, z0: h.z, y0: X.floorY(h.x, h.z) + 1.6, x: tx, z: tz, t: 0, T: .75 }); }); }
const fly = []; function flyStep(dt) { for (const f of [...fly]) { f.t += dt; const k = min(1, f.t / f.T), y1 = X.floorY(f.x, f.z) + .1; f.m.position.set(f.x0 + (f.x - f.x0) * k, f.y0 + (y1 - f.y0) * k + sin(k * PI) * 2.2, f.z0 + (f.z - f.z0) * k); f.m.rotation.x += dt * 14; if (f.t > f.T + .55) { f.m.removeFromParent(); fly.splice(fly.indexOf(f), 1); boom(f.x, f.z); } } }

// ---------- особые мертвецы ----------
/** Кого поднять: вид из D.DEAD или null */
export function kindFor() { if (!S || S.day < 2 && !W.FAR) return null; for (const [k, v] of Object.entries(D.DEAD).sort(() => random() - .5)) if ((S.day >= v.need || W.FAR && S.day + 3 >= v.need) && Dead.lives(v) && random() < v.p * min(1.6, .7 + S.day * .05)) return k; return null; }
export function born(e, kind) { const V = D.DEAD[kind] || D.BOSSES[kind]; if (!V) return; e.kind = kind; e.V = V; for (const w of V.wear || []) e.A.wear(w); if (V.arm) e.A.hold(V.arm); if (D.BOSSES[kind]) { e.boss = 1; e.mv = 3; e.k = { ...e.k, dmg: V.dmg, run: e.k.run * V.run, v: e.k.v * 1.2, r: .6 }; e.hp = e.max = V.hp * (1 + S.day * .01); e.r = .6; } else { e.hp *= V.hp; e.k = { ...e.k, dmg: e.k.dmg * V.dmg, run: e.k.run * V.run }; } }
export const armor = (e, kind) => { if (kind !== 'gun' || !e.V?.gun) return 1; if (e.boss && !e.told) { e.told = 1; ui.msg('Пули вязнут в туше: вблизи урон выше', 'bad'); } return e.V.gun; };
/** Смерть: споры, взрыв, награда за главаря */
export function died(e) {
  Dead.died(e); if (e.kind === 'spore') cloud(e.x, e.z); if (e.kind === 'gas') { const { x, z } = e; X.after(.5, () => boom(x, z, 3.4, 90)); } if (e.V && !d.seenDead.includes(e.kind) && !e.boss) { d.seenDead.push(e.kind); ui.msg(`${e.V.n}: ${e.V.t}`, 'good'); }
  if (e.boss) { bossOn = null; d.bosses[e.lord || e.kind] = S.day; d.know += e.V.kn; X.view.shake = .6; R.give(e.V.loot); Yard.trophy(e.kind); R.xp(250); ui.banner(['Главарь повержен', e.V.n, `Знаний: +${e.V.kn}. Округа вздохнёт свободнее`, '#ffc233']); for (const f of X.foes) if (dist(f, e) < 40) f.seen = 0; R.check(); R.save(); }
  if (e.raid && raidOn) { raidOn.k++; }
}
/** Поведение особых. true — ход уже сделан */
export function special(e, dt, dh) {
  if (e.kind === 'scream' && dh < 15 && e.seen > 0 && (e.sc = (e.sc || 0) - dt) <= 0) { e.sc = 15; e.A.do('ZScream', { full: true }); X.snd('scream'); for (const f of X.foes) if (dist(f, e) < 42) f.seen = 14; ui.msg('Крикун зовёт остальных!', 'bad'); X.after(1.2, () => { if (e.hp > 0) for (let i = 0; i < 2; i++) { const a = random() * 6.28; X.spawn(e.x + sin(a) * 20, e.z + cos(a) * 20, 'zombie_f', null, 'runner').seen = 10; } }); return true; }
  if (e.dash && !e.boss) return dash(e, dt); if (e.V?.act) return Dead.act(e, dt, dh);
  if (!e.boss) return false; if (dh < 26 && !bossOn) { bossOn = e; R.save(1); if (!e.met && !X.hero.car && !tales.mute.on) { e.met = 1; tales.bossIn(e); } else ui.banner(['Главарь', e.V.n, e.V.t, '#e0503c']); } if (dh > 60 && bossOn === e) bossOn = null; if (e.dash) return dash(e, dt); if (e.stun > 0) { e.stun -= dt; e.A.move('ZIdle'); return true; } if (dh > 22 || e.A.lock > 0 && e.A.fullLock) return e.A.lock > 0; if ((e.mv -= dt) > 0) return false;
  const k = pick(e.V.moves), h = X.hero, rage = e.hp < e.max * .4; e.mv = (rage ? 2.2 : 3.8) + random() * 1.6; e.a = atan2(h.x - e.x, h.z - e.z); const see = () => e.hp > 0;
  if (k === 'charge') { const a = e.a, L = 13; warn(e.x, e.z, L, .85, () => { if (see()) { e.dash = { a, l: L, hit: 0 }; X.snd('groan'); } }, 2.4, a); e.stun = .85; e.A.do('ZScream', { full: true, speed: 1.6 }); }
  else if (k === 'slam') { e.stun = 1; e.A.do('ZAttack', { full: true, speed: .8 }); warn(e.x, e.z, 4.6, .95, () => { if (!see()) return; ring(e.x, e.z, 4.6); if (dist(h, e) < 4.8 && W.clear(e.x, e.z, h.x, h.z)) X.hurt(e.k.dmg * 1.25); }); }
  else if (k === 'call') { e.stun = 1.2; e.A.do('ZScream', { full: true }); X.snd('scream'); for (let i = 0; i < 4; i++) { const a = random() * 6.28; X.spawn(e.x + sin(a) * 12, e.z + cos(a) * 12, i % 2 ? 'zombie_m' : 'zombie_f').seen = 12; } }
  else for (let i = 0; i < 3; i++) { const x = h.x + (i ? random() * 9 - 4.5 : 0), z = h.z + (i ? random() * 9 - 4.5 : 0); warn(x, z, 2.8, 1, () => k === 'fire' ? deep.ignite(x, z, 2.6, 4) : cloud(x, z, 2.8, 5)); } return true;
}
function dash(e, dt) { const q = e.dash, v = 15, ox = e.x, oz = e.z; e.a = q.a; e.x += sin(q.a) * v * dt; e.z += cos(q.a) * v * dt; q.l -= v * dt; const wall = W.collide(e, e.r); e.A.move('ZRun', 2.4); X.puff(e.x, X.floorY(e.x, e.z) + .2, e.z, { life: .8, size: .5, grow: 1, vy: .6, spread: 1.4, a: .3, col: [.5, .45, .38] }); if (!q.hit && dist(e, X.hero) < 1.7 && W.clear(e.x, e.z, X.hero.x, X.hero.z, 1)) { q.hit = 1; X.hurt(e.k.dmg * 1.35); X.hero.kx = sin(q.a) * 9; X.hero.kz = cos(q.a) * 9; } if (q.l <= 0 || wall && hypot(e.x - ox, e.z - oz) < v * dt * .4) { if (q.l > 0) { X.snd('crash', .7); X.view.shake = .3; ui.msg(`${e.V.n}: удар о стену! Бей`, 'good'); } e.stun = q.l > 0 ? 2.4 : .7; e.dash = null; } return true; }
export function ring(x, z, r) { const y = X.floorY(x, z); for (let i = 0; i < 40; i++) { const a = i / 40 * 6.28; X.puff(x + sin(a) * r * .4, y + .15, z + cos(a) * r * .4, { life: .7, size: .5, grow: .9, vx: sin(a) * r * 1.5, vz: cos(a) * r * 1.5, vy: .5, spread: .4, a: .4, col: [.55, .5, .42] }); } X.view.shake = max(X.view.shake, .4); X.snd('crash', .8); }
/** Главари участка: дома свои, в дальних землях места из плана, а облик по очереди */
const BK = Object.keys(D.BOSSES), LORDS = W.FAR ? (W.FAR.bosses || []).map(([x, z], i) => { const kind = BK[(W.REG * 7 + i) % BK.length]; return [`b${W.REG}_${i}`, { ...D.BOSSES[kind], x, z, kind }]; }) : Object.entries(D.BOSSES).map(([k, b]) => [k, { ...b, kind: k }]);
let bossT = 0; function bosses(dt) { if ((bossT -= dt) > 0) return; bossT = 1; if (bossOn && (bossOn.hp <= 0 || !X.foes.includes(bossOn))) bossOn = null; for (const [k, b] of LORDS) { if (d.bosses[k] && S.day - d.bosses[k] < 12 || dist(b, X.hero) > 62 || X.foes.some(e => e.lord === k)) continue; const p = free(b.x, b.z, 8); if (p) { const e = X.spawn(p.x, p.z, b.base, null, b.kind); e.lord = k; e.home = { ...p }; } } }

// ---------- люди с оружием ----------
export function band(x, z, n, goal) { const nm = pick(D.BANDS), L = []; for (let i = 0; i < n; i++) { const p = free(x, z, 5) || { x, z }, f = random() < .3; L.push(X.man({ model: f ? 'hero_f' : 'hero_m', look: { hair: f ? 'hair_long' : random() < .3 ? 'hair_mohawk' : 'hair_short', hairColor: pick(['#2a2019', '#5a3a24', '#8a7a6a', '#a8482c']), jacket: pick(['#3a3a40', '#5a4030', '#4a4a3a']), pants: '#33333a' }, ...p, f: 'band', n: nm, gun: pick(S.day > 8 ? ['ak', 'pump', 'rifle', 'smg', 'bull', 'uzi'] : ['pistol', 'shotgun', 'revolver', 'uzi']), hp: 70 + S.day * 3, goal, band: 1 })); if (i % 2) L[i].A.wear(pick(['cap', 'beanie', 'helm'])); } Bots.form(L, goal ? { st: 'assault', onHero: goal === X.hero, goal } : {}); return nm; }
/** Рядом с мешками пули достают вдвое слабее */
export const cover = v => X.placed.some(o => o.p.id === 'sandbags' && dist(o, X.hero) < 2.4) ? v * .5 : v;
export const free = (x, z, r) => { for (let i = 0; i < 30; i++) { const a = random() * 6.28, q = Math.sqrt(random()) * r, p = { x: x + sin(a) * q, z: z + cos(a) * q }; if (max(abs(p.x), abs(p.z)) < W.HALF - 18 && W.isFree(p.x, p.z, .4) && !W.buildingAt(p.x, p.z, 1) && !W.inLake(p.x, p.z)) return p; } return null; };

// ---------- набеги ----------
/** b — здание-цель, big — большая орда */
export const raiding = () => !!raidOn;
/** Орда идёт к точке p с одной стороны широкой рекой */
export function herd(p, n, back = 58) { const a = random() * 6.28, L = []; n = min(n, [20, 32, 46][X.q()] - X.foes.length); for (let i = 0; i < n; i++) { const c = (random() - .5) * 26, q = back + random() * 22, s = free(p.x + sin(a) * q + cos(a) * c, p.z + cos(a) * q - sin(a) * c, 5); if (!s) continue; const e = X.spawn(s.x, s.z, random() < .07 ? 'zombie_b' : random() < .4 ? 'zombie_f' : 'zombie_m'); e.go = { x: p.x - sin(a) * 20 + random() * 10 - 5, z: p.z - cos(a) * 20 + random() * 10 - 5 }; e.st = 'roam'; e.t = 90; L.push(e); } X.snd('groan'); return L; }
export function raid(b, n, big) { const at = S.d.town && S.d.rim > .15 && S.d.rim < .97 && random() < .75 ? S.d.gap : random() * 6.28; raidOn = { n, k: 0, b, big, t: 0 }; for (let i = 0; i < n; i++) { const a = at + (random() - .5) * 1.8, q = 36 + random() * 12, p = free(b.x + sin(a) * q, b.z + cos(a) * q, 6) || { x: b.x + sin(a) * q, z: b.z + cos(a) * q }; X.spawn(p.x, p.z, random() < .1 ? 'zombie_b' : random() < .4 ? 'zombie_f' : 'zombie_m', b); } X.snd('siren'); ui.banner([big ? 'Большая орда' : 'Набег', b.name || S.d.name, `Мертвецов: ${n}. Держи оборону`, '#e0503c']); }
function raidStep(dt) { if (!raidOn) return; raidOn.t += dt; if (raidOn.k >= raidOn.n || raidOn.t > 3 && !X.foes.some(e => e.raid)) { const q = raidOn; raidOn = null; S.morale = min(100, S.morale + (q.big ? 12 : 6)); d.raids = (d.raids || 0) + 1; R.give([['tokens', q.n], ...(q.big ? [['metal', 8], ['sample', 2]] : [['cloth', 3]])]); R.xp(q.n * 6); ui.banner(['Набег отбит', S.d.name, q.big ? 'О твоих стенах заговорят по всему краю' : 'Люди выдыхают', '#84a857']); for (const id of ['zar', 'vok']) if (q.big) S.rel[id] = min(100, S.rel[id] + 5); } }

// ---------- события на карте ----------
const objs = new Map(); const act = (k, x, z, h, o = {}) => { const a = { k, x: +x.toFixed(1), z: +z.toFixed(1), until: now() + h, ...o }; d.acts.push(a); return a; }, end = a => { d.acts.splice(d.acts.indexOf(a), 1); objs.get(a)?.removeFromParent(); objs.delete(a); };
export const TITLE = { drop: 'Груз с вертолёта', post: 'Атака на аванпост', fire: 'Пожар', trade: 'Бродячий торговец', horde: 'Стая мертвецов' };
const away = (a, b) => { for (let i = 0; i < 12; i++) { const h = X.hero, q = random() * 6.28, r = a + random() * (b - a), p = free(clamp(h.x + sin(q) * r, -430, 430), clamp(h.z + cos(q) * r, -430, 430), 12); if (p && !X.zoneAt(p.x, p.z)) return p; } return null; };
export const EVENTS = {
  drop() { const p = away(55, 130); if (!p) return; act('drop', p.x, p.z, 16, { y: 46, g: random() < .5 ? 'band' : 'dead' }); ui.msg('Гул в небе: вертолёт сбросил груз. Место на карте', 'good'); X.snd('heli'); },
  ambush() { const h = X.hero; if (X.zoneAt(h.x, h.z) || W.inTown(h.x, h.z)) return EVENTS.story(); const a = h.a + (random() - .5) * .8, p = free(h.x + sin(a) * 17, h.z + cos(a) * 17, 6); if (!p) return; const toll = 10 + S.day * 2, go = () => { const n = band(p.x, p.z, 2 + min(4, floor(S.day / 4)), h); ui.banner(['Засада', n, 'Укройся и стреляй первым', '#e0503c']); }; ui.dialog('Засада', `«Стой! Дорога платная», — кричат из-за деревьев. Просят ${toll} жетонов.`, [['Драться', go], [`Отдать ${toll}`, () => { if (R.pay({ tokens: toll })) ui.msg('Пропустили. Запомнили в лицо', ''); else { ui.msg('Жетонов нет, и это никому не нравится', 'bad'); go(); } }], ['Бежать', () => { if (random() < .5) { X.hero.quiet = 5; ui.msg('Кусты спасли', 'good'); } else go(); }]]); },
  post() { const L = R.mine().map(s => X.building(s[0])).filter(b => b && dist(b, X.hero) > 70); if (!L.length) return EVENTS.drop(); const b = pick(L); if (d.acts.some(a => a.k === 'post')) return; act('post', b.x, b.z, 5, { b: b.id }); ui.msg(`Атака! ${b.name}: продержатся пять часов`, 'bad'); X.snd('siren'); },
  fire() { if (!Blaze.event()) EVENTS.story(); },
  trade() { const p = away(26, 60); if (!p) return; act('trade', p.x, p.z, 9); ui.msg('Неподалёку встал бродячий торговец', 'good'); },
  horde() { const h = X.hero, a = random() * 6.28, n = 9 + min(12, S.day), to = { x: h.x - sin(a) * 60, z: h.z - cos(a) * 60 }; for (let i = 0; i < n; i++) { const p = free(h.x + sin(a) * 40, h.z + cos(a) * 40, 8); if (p) { const e = X.spawn(p.x, p.z, random() < .4 ? 'zombie_f' : 'zombie_m'); e.go = { x: to.x + random() * 6, z: to.z + random() * 6 }; e.st = 'roam'; e.t = 60; } } ui.msg(`Мимо идёт стая: ${n}. Замри или уходи в сторону`, 'bad'); X.snd('groan'); },
  pack() { const p = away(34, 60); if (p) Dead.pack(p.x, p.z); },
  river() { const h = X.hero, n = herd(h, 24 + S.day, 62).length; if (n) { ui.banner(['Река мёртвых', `Голов: ${n}`, 'Идут мимо, если не шуметь. Очень большой «если»', '#e0503c']); X.hero.quiet = max(X.hero.quiet || 0, 6); } },
  ...More.EVENTS,
  story() { const L = D.STORIES.map((_, i) => i).filter(i => !d.told.includes(i)); if (!L.length) { d.told = []; return EVENTS.trade(); } const i = pick(L), q = D.STORIES[i]; d.told.push(i); ui.dialog(q.n, q.t, q.a.map(([b, t, f]) => [f?.pay ? `${b} (${R.costText(f.pay)})` : b, () => fate(q.n, t, f || {})]), 'road'); },
};
function fate(n, t, f) {
  if (f.pay && !R.pay(f.pay)) return ui.msg('Этого у тебя нет', 'bad'); if (f.p && random() > f.p) return f.no ? fate(n, f.no.t, f.no) : 0; if (f.give) R.give(f.give); if (f.mor) S.morale = clamp(S.morale + f.mor, 0, 100); if (f.know) d.know += f.know; if (f.xp) R.xp(f.xp); if (f.heal) S.h.hp = min(R.maxHp(), S.h.hp + f.heal); if (f.hurt) X.hurt(f.hurt); if (f.quiet) X.hero.quiet = 120; if (f.time) R.time(f.time); for (const k in f.rel || {}) S.rel[k] = clamp(S.rel[k] + f.rel[k], -100, 100);
  if (f.spawn) for (let i = 0; i < f.spawn; i++) { const p = free(X.hero.x, X.hero.z, 14); if (p && dist(p, X.hero) > 4) X.spawn(p.x, p.z, i % 2 ? 'zombie_m' : 'zombie_f').seen = 10; } const eff = [f.mor && `настроение ${f.mor > 0 ? '+' : ''}${f.mor}`, f.know && `знания +${f.know}`, f.heal && `здоровье +${f.heal}`].filter(Boolean).join(', '); ui.dialog(n, t + (eff ? `\n\n${eff[0].toUpperCase() + eff.slice(1)}.` : ''), [['Дальше', () => f.join && R.join(R.newcomers(1))]]);
}
function schedule() { if (W.cell.on) return;
  if (!d.evn) d.evn = now() + 7; if (now() < d.evn || Drama.rest() || Drama.wave() || raidOn || bossOn || X.hero.ride || ui.isOpen()) return; d.evn = now() + 7 + random() * 9; const base = R.hasBase(), W8 = { story: 3, drop: 2, trade: 1.5, pack: S.day > 2 ? 1.6 : 0, river: S.day > 5 ? .9 : 0, ...More.weights(S), ...Capers.weights(S), ...Wild.weights(S), horde: S.day > 1 ? 2 : 0, ambush: S.day > 1 ? 2 : 0, post: base && S.day > 3 ? 1.6 : 0, fire: base && S.day > 4 ? Blaze.weight() : 0 }; const past = d.lastEv ||= []; for (const k of past) if (k !== 'echo') W8[k] = 0; let q = random() * Object.values(W8).reduce((a, b) => a + b); for (const [k, v] of Object.entries(W8)) if (v && (q -= v) <= 0) return past.unshift(k), past.splice(4), (EVENTS[k] || Wild.EVENTS[k] || Capers.EVENTS[k])();
}
function acts(dt) {
  for (const a of [...d.acts]) {
    const q = dist(a, X.hero); if (a.k === 'drop') { if (!objs.has(a)) { const m = part('airdrop', mat('prop')); X.scene.add(m); objs.set(a, m); } a.y = max(0, a.y - dt * 4.5); const m = objs.get(a); m.position.set(a.x + sin(a.y * .3) * a.y * .06, W.heightAt(a.x, a.z) + a.y, a.z); m.rotation.y += dt * .3 * (a.y > 0); if (random() < dt * 9 && q < 90) X.puff(a.x, W.heightAt(a.x, a.z) + a.y + .5, a.z, { life: 3, size: .5, grow: 1.6, vy: 1.6, a: .4, col: [.85, .35, .2] }); if (q < 34 && !a.on) { a.on = 1; if (a.g === 'band') band(a.x, a.z, 2 + min(3, floor(S.day / 5))); else for (let i = 0; i < 6 + min(6, S.day / 2); i++) { const p = free(a.x, a.z, 8); if (p) X.spawn(p.x, p.z, pick(['zombie_m', 'zombie_f'])); } } }
    if (a.k === 'post' && q < 48 && !a.on) { a.on = 1; raid(X.building(a.b), 5 + min(12, floor(S.day * .8))); end(a); continue; }
    if (a.k === 'fire') { end(a); Blaze.start(a.b); continue; }   // из старых сохранений
    if (a.k === 'trade' && q < 70 && !a.m) { a.m = 1; X.man({ model: 'trader', look: {}, x: a.x, z: a.z, f: 'free', n: 'Бродячий торговец', shop: pick(['gas', 'bar', 'vok']), stay: 1, safe: 1, gone: a.until }); }
    if (now() > a.until) { if (a.k === 'post') { const s = S.b[a.b], n = X.building(a.b).name; s.c = max(10, s.c - 40); if (random() < .4 && R.mine().length > 1) { s.o = null; ui.dialog('Аванпост потерян', `${n}: помощь не пришла. Здание снова ничьё, но его можно вернуть.`); } else ui.msg(`${n}: отбились, но здание сильно повреждено`, 'bad'); S.morale = max(0, S.morale - 5); R.H.sync(); } end(a); }
  }
}
export function near(cand) { const h = X.hero; for (const a of d.acts) { const q = dist(a, h); if (a.k === 'drop' && a.y <= 0 && q < 2.8) cand(.1, { t: 'Вскрыть груз', x: a.x, z: a.z, do: () => { X.busy(1.2, 'Gather', a.x, a.z); end(a); X.after(1, () => { R.give(R.roll(D.LOOT.drop)); R.xp(40); }); } }); } }

// ---------- полоски здоровья над ранеными и особыми ----------
const BN = 40, HB = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ transparent: true, opacity: .92, depthTest: false, depthWrite: false }), BN * 2), bq = new THREE.Quaternion().setFromEuler(new THREE.Euler(-41 * PI / 180, PI / 4, 0, 'YXZ')), bm = new THREE.Matrix4(), bp = new THREE.Vector3(), bs = new THREE.Vector3(), bc = new THREE.Color(); HB.frustumCulled = false; HB.renderOrder = 9; HB.count = 0;
function bars() { if (!HB.parent) X.scene.add(HB); let n = 0; const put = (x, y, z, w, h, c) => { bm.compose(bp.set(x, y, z), bq, bs.set(w, h, 1)); HB.setMatrixAt(n, bm); HB.setColorAt(n++, bc.set(c)); }; for (const e of [...X.foes, ...X.men]) { if (n > BN * 2 - 2) break; const M = e.max ||= e.hp; if (e.boss || !e.A.obj.visible || e.hp >= M && !(e.V && e.seen > 0)) continue; const k = clamp(e.hp / M, 0, 1), w = .9, y = X.floorY(e.x, e.z) + (e.k?.s ? 2.35 : 2.08), q = w * (1 - k) / 2 * .707; put(e.x, y, e.z, w + .08, .15, '#0c1012'); put(e.x - q, y, e.z + q, w * k, .085, e.man ? (e.f === 'band' ? '#e0705c' : '#84a857') : e.V?.tint || '#d2503c'); } HB.count = n; HB.instanceMatrix.needsUpdate = true; if (HB.instanceColor) HB.instanceColor.needsUpdate = true; }

// ---------- ловушки, турели, движение механизмов ----------
const spun = []; let tick0 = 0;
function machines(dt) {
  for (const q of W.spins) { let m = q.m; const on = abs(q.x - X.focus.x) + abs(q.z - X.focus.z) < 110; if (on && !m) { const s = KIT[q.n].spin; m = q.m = new THREE.Group(); q.w = part(s[0], mat('lit')); m.position.set(q.x, q.y, q.z); m.rotation.y = q.a || 0; q.w.position.set(...s.slice(1)); m.add(q.w); if (q.n === 'ferris') { q.cab = []; const n = 10, r = KIT.ferris_v.sz[1] / 2 - .4; for (let i = 0; i < n; i++) { const c = part('ferris_c', mat('lit')); m.add(c); q.cab.push({ c, a: i / n * 2 * PI, r }); } } X.scene.add(m); } if (!m) continue; m.visible = on; if (on) { if (KIT[q.n].axis) q.w.rotation[KIT[q.n].axis] += dt * .35; else q.w.rotation.z += dt * .12; if (q.cab) for (const { c, a, r } of q.cab) c.position.set(-sin(a + q.w.rotation.z) * r, KIT[q.n].spin[2] + cos(a + q.w.rotation.z) * r, KIT[q.n].spin[3]); } }
  tick0 += dt; for (const o of X.placed) {
    const id = o.p.id, B = D.BUILD[id]; if (o.spin && dist(o, X.focus) < 60) o.spin.rotation.z += dt * .8; if (KIT[id]?.smoke && !o.p.off && random() < dt * 5 && dist(o, X.focus) < 45) { const s = KIT[id].smoke; X.puff(o.x + s[0] * cos(o.p.a) + s[2] * sin(o.p.a), o.y + s[1], o.z - s[0] * sin(o.p.a) + s[2] * cos(o.p.a), { life: 3, size: .35, grow: 1.7, vy: 1.3, vx: .4, a: .35, col: [.4, .39, .38] }); } if (id === 'fountain' && dist(o, X.focus) < 40) for (let i = 0; i < 2; i++) X.puff(o.x, o.y + 2, o.z, { life: .8, size: .1, vy: 2.6, spread: 2, g: 7, a: .8, col: [.7, .85, .95] });
    if (id === 'turret' && o.pw !== false) { o.cd = (o.cd || 0) - dt; let e = null, q = 21; for (const f of X.foes) { const k = dist(f, o); if (k < q && W.clear(o.x, o.z, f.x, f.z, -1)) { q = k; e = f; } } if (!e) for (const m of X.men) if (m.f === 'band' && dist(m, o) < q) { q = dist(m, o); e = m; } if (e && o.top) { const w = atan2(e.x - o.x, e.z - o.z) - o.p.a; o.top.rotation.y += clamp(wrap(w - o.top.rotation.y), -5 * dt, 5 * dt); if (o.cd <= 0 && abs(wrap(w - o.top.rotation.y)) < .25) { if ((S.stock.ammo9 || 0) < 1) { o.cd = 3; if (!o.dry) { o.dry = 1; ui.msg('Турель молчит: на складе нет патронов 9 мм', 'bad'); } } else { o.dry = 0; o.cd = .32; o.n = (o.n || 0) + 1; if (o.n % 4 === 0) S.stock.ammo9--; const a = o.p.a + o.top.rotation.y; X.tracer(new THREE.Vector3(o.x + sin(a) * .9, o.y + 1.15, o.z + cos(a) * .9), new THREE.Vector3(e.x, X.floorY(e.x, e.z) + 1.1, e.z)); X.snd('shot', .25); e.man ? X.hitMan(e, 12) : X.hitFoe2(e, R.perk('engineer') ? 24 : 17); } } } else if (o.top) o.top.rotation.y += dt * .3; }
    if (B.hurt) { o.cd = (o.cd || 0) - dt; if (o.cd <= 0) { const e = X.foes.find(f => dist(f, o) < o.half + .9); if (e) { o.cd = .7; X.hitFoe2(e, B.hurt); e.slow = 1; X.hitPlaced(o, 2); } } } if (id === 'mine') { const e = X.foes.find(f => dist(f, o) < 1.3) || X.men.find(m => m.f === 'band' && dist(m, o) < 1.3); if (e) { X.removePlaced(o); boom(o.x, o.z, 3.8, 170, 1); break; } } if (id === 'flame') { o.cd = (o.cd || 0) - dt; if (o.cd <= 0 && X.foes.some(f => dist(f, o) < 3)) { o.cd = 8; deep.ignite(o.x + sin(o.p.a), o.z + cos(o.p.a), 3, 3); } }
  }
}
/** Метки: события, слухи и главари рядом */
export const marks = () => d ? [...d.acts.map(a => ({ x: a.x, z: a.z, t: TITLE[a.k], c: /post|fire/.test(a.k) ? '#e0503c' : '#5fd0c5' })), ...LORDS.filter(([k, b]) => S.seen.length && !(d.bosses[k] && S.day - d.bosses[k] < 12) && dist(b, X.hero) < 130).map(([, b]) => ({ x: b.x, z: b.z, t: b.n, c: '#e0503c' }))] : [];
export function enter() { S = R.S; d = S.d; raidOn = bossOn = null; for (const m of objs.values()) m.removeFromParent(); objs.clear(); }
export function step(dt) { bars(); Arms.step(dt); More.step(dt); warnStep(dt); cloudStep(dt); flyStep(dt); raidStep(dt); acts(dt); machines(dt); bosses(dt); schedule(); if (X.hero.quiet > 0) X.hero.quiet -= dt; for (const m of [...X.men]) if (m.gone && now() > m.gone || m.band && !m.sq && dist(m, X.hero) > 90) { m.A.dispose(); X.men.splice(X.men.indexOf(m), 1); } ui.boss(bossOn ? [bossOn.V.n, bossOn.hp / bossOn.max] : raidOn ? [`${raidOn.big ? 'Большая орда' : 'Набег'}: осталось ${max(0, raidOn.n - raidOn.k)}`, 1 - raidOn.k / raidOn.n] : null); }

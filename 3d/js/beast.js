// Звери: косули и зайцы пугаются, кабан защищается, волки ночью ходят стаей и боятся огня. Живут только вокруг героя и в сохранение не попадают
import * as Gore from './gore.js';
import * as THREE from 'three';
import { KIT, FAST, part, worldMat } from './gfx.js';
import * as W from './world.js';
import * as R from './game.js';
import * as Season from './season.js';

const { sin, cos, PI, abs, hypot, random, min, max, atan2 } = Math, dist = (a, b) => hypot(a.x - b.x, a.z - b.z), wrap = a => ((a + PI) % (2 * PI) + 2 * PI) % (2 * PI) - PI;
const KIND = {
  deer: { n: 'Косуля', hp: 42, v: 9, shy: 15, r: .4, leg: 1, pack: [1, 3], loot: { meat: 3, hide: 2 }, xp: 16 },
  hare: { n: 'Заяц', hp: 8, v: 8, shy: 8, r: .2, leg: 1.5, pack: [1, 1], loot: { meat: 1, hide: 1 }, xp: 8 },
  boar: { n: 'Кабан', hp: 95, v: 7, shy: 0, r: .45, leg: 1.4, pack: [1, 2], bite: 15, loot: { meat: 4, hide: 1 }, xp: 26 },
  wolf: { n: 'Волк', hp: 48, v: 7.4, shy: 0, r: .4, leg: 1.2, pack: [2, 3], bite: 10, loot: { meat: 1, hide: 2 }, xp: 22 },
};
KIND.dog = { ...KIND.wolf, n: 'Пёс', hp: 1e9, leg: 1.35, v: 8.4 }; KIND.tame = { ...KIND.dog, kit: 'wolf', n: 'Волк' }; KIND.stray = { ...KIND.dog, kit: 'dog', n: 'Бродячий пёс', hp: 40, v: 7, shy: 5, bite: 0, pack: [1, 1], loot: { meat: 1 } };
KIND.fox = { n: 'Лиса', hp: 26, v: 9, shy: 12, r: .25, leg: 1.5, pack: [1, 2], loot: { meat: 1, hide: 2 }, xp: 14 }; KIND.bear = { n: 'Медведь', hp: 330, v: 6.6, shy: 0, r: .7, leg: .9, pack: [1, 1], bite: 27, loot: { meat: 8, hide: 5 }, xp: 90 };
Object.assign(KIND, { cat: { n: 'Кот', hp: 1e9, v: 3.4, r: .15, leg: 2.6 }, goat: { n: 'Коза', hp: 1e9, v: 2.6, r: .3, leg: 1.5 }, hen: { n: 'Курица', hp: 1e9, v: 1.8, r: .14, leg: 4 } });
/* sz — рост в игре: мелких с высоты камеры иначе не видно. snd — голос, eat — на кого охотится, coat — зимняя шуба */
const MORE = { deer: { snd: 'deer', sz: 1.06 }, hare: { snd: 'hare', sz: 1.45, coat: [2.1, 2.3, 2.9] }, boar: { snd: 'grunt', sz: 1.05 }, wolf: { snd: 'howl', sz: 1.08, eat: ['deer', 'hare'] }, dog: { sz: 1.1 }, tame: { sz: 1.08 }, stray: { sz: 1.08, snd: 'bark' }, fox: { snd: 'yip', sz: 1.2, eat: ['hare', 'hen'] }, bear: { snd: 'bear', sz: 1.25 }, cat: { snd: 'meow', sz: 1.55 }, goat: { snd: 'bleat', sz: 1.15 }, hen: { snd: 'cluck', sz: 1.05 } }; for (const k in MORE) Object.assign(KIND[k], MORE[k]);
Object.assign(KIND, { moose: { n: 'Лось', hp: 170, v: 7.5, shy: 6, r: .6, leg: 1, pack: [1, 1], bite: 24, loot: { meat: 8, hide: 4 }, xp: 48, snd: 'moose', sz: 1 }, squirrel: { n: 'Белка', hp: 3, v: 4.5, shy: 6, r: .06, leg: 1, pack: [1, 2], loot: { meat: 1 }, xp: 3, snd: 'chit', sz: 2.4, coat: [.9, 1.4, 2.2] }, hedgehog: { n: 'Ёж', hp: 1e9, v: .7, shy: 0, r: .1, leg: 1, pack: [1, 1], snd: 'snuff', sz: 2.3 }, cow: { n: 'Корова', hp: 1e9, v: 3, shy: 0, r: .6, leg: 1, snd: 'moo', sz: 1 }, horse: { n: 'Лошадь', hp: 1e9, v: 9, shy: 0, r: .5, leg: 1, snd: 'neigh', sz: 1 }, pig: { n: 'Свинья', hp: 1e9, v: 3, shy: 0, r: .35, leg: 1, snd: 'squeal', sz: 1.05 } });
let X, wait = 4, eco = 1; export const list = []; export const init = ctx => { X = ctx; }; export const count = k => list.filter(b => b.hp > 0 && (!k || b.k === k)).length;
/** Дикие звери держатся леса: ни домов, ни воды, ни чужих участков */
const wild = (x, z) => abs(x) < W.HALF - 12 && abs(z) < W.HALF - 12 && !W.inTown(x, z) && !W.inLake(x, z) && !W.buildings.some(b => hypot(b.x - x, b.z - z) < b.R + 7) && !X.zoneAt(x, z);
/** Нога из двух частей: треугольники делим по колену, полоса у сустава остаётся в обеих, поэтому при сгибе нет щели */
const joints = {}, joint = id => joints[id] ||= (() => { const g = KIT[id].g, p = g.attributes.position, I = g.index.array; let lo = 0; for (let i = 0; i < p.count; i++) lo = min(lo, p.getY(i)); const y = lo * (id.endsWith('_f') ? .5 : .47), pad = -lo * .035, up = [], dn = []; let z = 0, n = 0;
    for (let i = 0; i < p.count; i++) if (abs(p.getY(i) - y) < pad * 1.5) { z += p.getZ(i); n++; } for (let i = 0; i < I.length; i += 3) { const a = I[i], b = I[i + 1], c = I[i + 2], A = p.getY(a), B = p.getY(b), C = p.getY(c); if (max(A, B, C) > y - pad) up.push(a, b, c); if (min(A, B, C) < y + pad) dn.push(a, b, c); }
    const cut = L => { const q = g.clone(); q.setIndex(L); return q; }; return { y, z: n ? z / n : 0, up: cut(up), dn: cut(dn) }; })();
function shin(id, m) {
  const J = joint(id), l = part(id, m), k = new THREE.Group(), d = l.clone(); l.geometry = J.up; d.geometry = J.dn; d.position.set(0, -J.y, -J.z); d.rotation.set(0, 0, 0); k.position.set(0, J.y, J.z); k.add(d); l.add(k); l.knee = k; l.calf = d; l.id2 = id; return l;
}
/** Шубы: один материал на окрас. Зимой заяц белый, белка серая, больной зверь зелёный */
const coats = {}; function coat(key, rgb) { return coats[key] ||= (() => { const m = worldMat({ see: false, studio: 1 }); if (rgb) typeof rgb === 'string' ? m.color.set(rgb) : m.color.setRGB(...rgb); return m; })(); }
export function add(k, x, z, o1 = {}) {
  const K = KIND[k], w = Season.snow() > .5 && K.coat, m = K.kit === 'wolf' ? coat('tame', '#cfd8e4') : o1.sick ? coat('sick', [.62, 1.05, .5]) : w ? coat('w' + k, w) : coat('all'), o = new THREE.Group(), body = new THREE.Group(), b = { beast: 1, k, K, x, z, a: random() * 7, hp: K.hp, max: K.hp, r: K.r, v: 0, ph: random() * 6, st: 'idle', t: random() * 3, cd: 0, act: 0, legs: [], o, body, c: 6 + random() * 20, ...o1 }; b.sz = (K.kit === 'wolf' ? 1 : .92 + random() * .16) * (K.sz || 1) * (b.kid ? .52 : 1);
  k = K.kit || k; b.kit = k; const j = KIT[k + '_b'].j; b.L = j[1][1]; b.main = part(k + '_b', m); body.add(b.main); b.head = part(k + '_h', m); b.head.position.set(...j[0]); if (b.kid) b.head.scale.setScalar(1.22); body.add(b.head); for (const [i, s, f] of [[1, 1, 'f'], [1, -1, 'f'], [2, 1, 'r'], [2, -1, 'r']]) { const l = k === 'hen' ? part(`${k}_${f}`, m) : shin(`${k}_${f}`, m); l.position.set(j[i][0] * s, j[i][1], j[i][2]); body.add(l); b.legs.push(l); } o.add(body); o.scale.setScalar(b.sz); X.scene.add(o); list.push(b); detail(b, far); return b;
}
/** Издалека и на телефоне зверь рисуется лёгкой сеткой */
let far = 1; function detail(b, lo) { const s = lo ? '_lo' : ''; if (!KIT[b.kit + '_b' + s]) return; b.lo = lo; b.main.geometry = KIT[b.kit + '_b' + s].g; b.head.geometry = KIT[b.kit + '_h' + s].g; for (const l of b.legs) { if (!l.calf) { l.geometry = KIT[(l === b.legs[0] || l === b.legs[1] ? 'hen_f' : 'hen_r') + s].g; continue; } const J = joint(l.id2 + s); l.geometry = J.up; l.calf.geometry = J.dn; } }
const drop = b => { b.o.removeFromParent(); list.splice(list.indexOf(b), 1); };
export function enter() { pet = null; for (const b of [...list]) drop(b); wait = 3; }
function spawn() {
  const h = X.hero, S = R.S, night = X.night() > .6; if (X.ash() || list.filter(b => !b.farm && !b.pet).length > 8) return; const a = random() * 2 * PI, d = 38 + random() * 18, x = h.x + sin(a) * d, z = h.z + cos(a) * d; if (!X.dog() && !count('stray') && random() < .12 && W.inTown(x, z) && W.isFree(x, z, 1) && !X.zoneAt(x, z)) return void add('stray', x, z); if (!wild(x, z)) return;
  const lakes = W.LAKES.some(([a, b, q]) => hypot(a - x, b - z) < q + 45), k = S.day > 4 && random() < .05 ? 'bear' : night ? S.day > 1 && random() < .5 ? 'wolf' : random() < .45 ? 'fox' : random() < .5 ? 'hedgehog' : 'hare' : lakes && random() < .25 ? 'moose' : ['deer', 'deer', 'hare', 'hare', 'boar', 'fox', 'squirrel', 'squirrel'][random() * 8 | 0]; if (count(k) || k === 'hedgehog' && Season.winter()) return; const [p, q] = KIND[k].pack, n = p + (random() * (q - p + 1) | 0), young = /deer|boar|moose/.test(k) && (Season.now() === 3 || Season.now() === 0) && random() < .6; let lead = null;
  for (let i = 0; i < n + (young ? 1 : 0); i++) { const X2 = x + (random() - .5) * 5, Z2 = z + (random() - .5) * 5; if (!wild(X2, Z2)) continue; const b = add(k, X2, Z2, { kid: young && i === n ? 1 : 0, sick: S.day > 6 && /deer|boar|hare|moose/.test(k) && random() < .07 ? 1 : 0 }); b.lead = lead; lead ||= b; if (k === 'squirrel') b.tree = tree(b); }
}
const TREE = /^(pine|sosna|larch|birch|aspen|oak|maple|rowan|willow|apple)\d$/; function tree(b) { let t = null, d = 1e9; W.entries(b.x, b.z, 16, e => { if (!TREE.test(e.b.name) || (e.k ?? 1) <= 0) return; const q = hypot(e.x - b.x, e.z - b.z); if (q < d) { d = q; t = e; } }); return t; }
const say = (b, v = 1) => { b.c = 9 + random() * 22; if (b.K.snd) X.snd(b.K.snd, v, b); };
const near = (b, r) => list.filter(q => q.k === b.k && q.hp > 0 && dist(q, b) < r);
/** Стадо срывается в одну сторону, за вожаком */
function scare(b, x, z, t = 4) { const a = atan2(b.x - x, b.z - z) + (random() - .5) * .7; for (const q of near(b, 14)) { q.st = 'run'; q.t = t + random() * 2; q.to = a + (random() - .5) * .25; q.act = 0; } }
/** Ветер от тебя к зверю несёт запах: чует издалека. Ветер в лицо: можно подойти */
function scent(b) { const w = X.wind(), h = X.hero, d = dist(b, h) || 1; if (!(w.v > .05)) return 1; const c = ((b.x - h.x) * w.x + (b.z - h.z) * w.z) / d / w.v; return c > .5 ? 1.45 : c < -.4 ? .72 : 1; }
/** Попали: косуля бежит, кабан и волк бросаются всей стаей */
export function hit(b, dmg, from) {
  if (b.pet || b.kid || b.hp <= 0 || b.K.hp > 1e8) return; if (/shot|pump|sawed|junk/.test(R.weapon?.()?.id || '')) b.holes = 1; const calm = b.st !== 'run' && b.st !== 'hunt'; if (calm) dmg *= 2; b.hp -= dmg; const y = X.floorY(b.x, b.z); X.blood(b.x, y + .7, b.z, 9, from); if (b.hp <= 0) X.after(.8, () => Gore.pool(b.x, b.z, 1.4)); X.float(b.x, y + 1.5, b.z, Math.round(dmg), calm ? '#ffb84d' : '#fff'); if (b.hp > 0) { if (b.K.bite && !(b.k === 'wolf' && b.hp < b.max * .3)) for (const q of near(b, 16)) { q.st = 'hunt'; q.t = 14; } else scare(b, X.hero.x, X.hero.z, 6); return; }
  b.st = 'dead'; b.t = 90; b.v = 0; b.fall = 0; b.x += sin(from) * .2; b.z += cos(from) * .2; R.xp(b.K.xp); R.S.d.hunted++; if (b.k !== 'wolf') scare(b, X.hero.x, X.hero.z);
}
/** Добыча: разделать тушу */
export function take(cand, f) { for (const b of list) if (b.hp <= 0 && !b.gone) { const d = dist(b, f); if (d < 1.9) cand(d - .4, { t: 'Разделать', x: b.x, z: b.z, do: () => { X.busy(1.3, 'Gather', b.x, b.z); X.after(1.2, () => { if (!list.includes(b)) return; drop(b); const k = 1 + (R.S.sk.survival >= 3); if (b.sick) { R.give([['sample', 1]]); return X.msg('Мясо зелёное и шевелится. Взял только образец'); } if (b.holes && b.K.loot.hide) X.msg('Дробь превратила шкуру в решето: одной меньше'); R.give(Object.entries(b.K.loot).map(([i, n]) => [i, i === 'meat' ? max(1, n + k - 1 - (b.eaten || 0)) : max(0, n - (b.holes ? 1 : 0))]).filter(q => q[1] > 0)); }); } }); } }
/** Ручной пёс: ходит рядом, бросается на мертвецов, не умирает */
export let pet = null; export function adopt(x, z, k = 'dog') { if (pet && list.includes(pet)) drop(pet); pet = add(k === 'wolf' ? 'tame' : 'dog', x, z); pet.pet = 1; return pet; }
export const remove = b => { if (list.includes(b)) drop(b); }, lose = () => { pet = null; }, lie = () => { if (!pet) return; pet.pet = 0; pet.st = 'dead'; pet.t = 60; pet.fall = 0; pet.hp = 0; pet.gone = 1; pet = null; };
function heel(b, d, dt) {
  const h = X.hero; b.o.visible = b.stay || b.down || !h.car && !h.ride && !X.inside(); if (b.down) { b.act = 0; return 0; } if (b.stay) { const r = hypot(b.stay.x - b.x, b.stay.z - b.z); if (r > 1.4) { turn(b, atan2(b.stay.x - b.x, b.stay.z - b.z), dt, 5); return r > 6 ? 5 : 1.4; } return 0; } if (d > 26 || !b.o.visible) { b.x = h.x - sin(h.a) * 1.6; b.z = h.z - cos(h.a) * 1.6; W.collide(b, b.r); return 0; }
  let e = null, q = 11; for (const f of [...X.foes, ...X.men.filter(X.hostile), ...list.filter(w => w.st === 'hunt')]) { const r = dist(f, h); if (r < q && f.hp > 0 && W.clear(b.x, b.z, f.x, f.z)) { q = r; e = f; } }
  if (e) { b.act = 0; turn(b, atan2(e.x - b.x, e.z - b.z), dt, 9); const r = dist(e, b); if (r < 1.5 && b.cd <= 0) { b.cd = 1; b.lunge = 1; const n = X.bite(), was = e.hp; X.hitFoe(e, n, b.a, .15, 'dog'); e.slow = 1; X.gain(e.hp <= 0 ? 3 : was > e.hp ? .4 : 0); } return r < 1.2 ? 0 : b.K.v; }
  if (d > 2.6) { b.act = 0; turn(b, atan2(h.x - b.x, h.z - b.z), dt, 7); return d > 6 ? b.K.v : d > 3.4 ? 4.2 : 1.6; } if (b.t < 0) { b.act = random() < .4 ? 1 : 0; b.t = 2 + random() * 4; } return 0;
}
/** Живность из уголка: бродит у дома, не дерётся и не умирает */
export function keep(k, x, z, tame) { const b = add(k, x, z); b.pet = b.farm = 1; b.hx = x; b.hz = z; b.data = tame; b.sz = b.K.sz || 1; b.o.scale.setScalar(b.sz); return b; }
export const release = b => { if (list.includes(b)) drop(b); };
function ramble(b, dt) { if (b.t < 0) { b.act = random() < .55 ? 1 : 0; b.t = 2 + random() * 5; const a = random() * 7, r = random() * 1.8; b.to = atan2(b.hx + sin(a) * r - b.x, b.hz + cos(a) * r - b.z); } if (hypot(b.x - b.hx, b.z - b.hz) > (b.data?.own ? 5 : b.data?.far || 2.1)) { b.to = atan2(b.hx - b.x, b.hz - b.z); b.act = 0; } if (b.act) return 0; turn(b, b.to || 0, dt, 4); return b.t > 1 ? b.k === 'hen' ? .5 : .8 : 0; }
export const angry = () => list.some(b => b.st === 'hunt' && b.hp > 0 && dist(b, X.hero) < 24);
const turn = (b, a, dt, k = 6) => { b.a += wrap(a - b.a) * min(1, dt * k); };
const GAIT = [[.25, .75, 0, .5], [0, .5, .5, 0], [.45, .57, 0, .12]], sqrt = Math.sqrt;   /* доли шага для ног: левая и правая передние, левая и правая задние */ const STAND = [.62, .47, .33];   /* какую часть шага нога стоит на земле и едет назад вместе с ней */
const DOWN = { deer: 1.55, moose: .95, cow: .85, horse: 1.45, donkey: 1.3, goat: 1.35, hen: 1.1, hare: .4, squirrel: .4, hedgehog: .15, pig: .5, boar: .5 };   /* насколько опустить голову, чтобы достать до травы */
/** Белка живёт на дереве: к человеку спускается, от человека взлетает по стволу */
function climb(b, d, y, dt) {
  const t = b.tree; if (b.up == null) { if (d > 5.5) return false; b.a = atan2(t.x - b.x, t.z - b.z); const q = hypot(t.x - b.x, t.z - b.z); if (q > .6) { b.v = 5; b.x += sin(b.a) * 5 * dt; b.z += cos(b.a) * 5 * dt; b.st = 'idle'; b.act = 0; b.t = 1; pose(b, y, dt); return true; } b.up = 0; b.tu = 7 + random() * 8; say(b, 1.4); }
  b.tu -= dt; const back = b.tu < 0 && d > 6.5, to = back ? 0 : 3.4; b.up += max(-2.4 * dt, min(3.4 * dt, to - b.up)); const go = abs(to - b.up) > .05; if (back && b.up <= .02) { b.up = null; b.o.rotation.set(0, b.a, 0); b.t = 4; return false; } const a = .785 + b.up * .5; b.ph += dt * (go ? 26 : 0); b.o.position.set(t.x + sin(a) * .3 * t.s, t.y + .15 + b.up, t.z + cos(a) * .3 * t.s); b.o.rotation.set(back ? PI / 2 : -PI / 2, a + PI, 0, 'YXZ'); b.legs.forEach((l, i) => { l.rotation.x = sin(b.ph + i * 1.6) * (go ? .5 : .1); }); return true;
}
function pose(b, y, dt) { b.ph += dt * 24; b.legs.forEach((l, i) => { l.rotation.x = sin(b.ph + (i > 1 ? 2.4 : 0)) * .7; }); b.o.position.set(b.x, y + abs(sin(b.ph * .5)) * .1, b.z); b.o.rotation.set(0, b.a, 0); }
/** Хищник и добыча: волки гонят оленя, лиса зайца. Человек им в эту минуту не интересен */
function prowl(b, d, dt) {
  const p = b.prey; if (b.st === 'feast') { b.act = 1; if (b.t < 0 || !list.includes(p)) { b.st = 'idle'; b.prey = null; b.t = 2; } else if (random() < dt * .6) p.eaten = min(3, (p.eaten || 0) + 1); return dist(p, b) > 1.3 * b.sz ? (turn(b, atan2(p.x - b.x, p.z - b.z), dt), 1.4) : 0; }
  if (!p || !list.includes(p) || b.t < 0 || d < 7) { b.st = 'idle'; b.prey = null; return 0; } if (p.hp <= 0) { b.st = 'feast'; b.t = 14 + random() * 14; return 0; } const q = dist(p, b); turn(b, atan2(p.x - b.x, p.z - b.z) + (q > 5 ? sin(b.ph * .1 + b.x) * .25 : 0), dt, 7); if (p.st !== 'run' && q < 11) scare(p, b.x, b.z, 7);
  if (q < 1.25) { b.lunge = 1; p.hp = 0; p.st = 'dead'; p.t = 150; p.v = 0; p.fall = 0; p.eaten = 0; X.blood(p.x, X.floorY(p.x, p.z) + .5, p.z, 8, b.a); X.after(.8, () => Gore.pool(p.x, p.z, 1.2)); say(b, 1); X.carrion(p.x, p.z); b.st = 'feast'; b.t = 16; } return b.K.v * 1.34;
}
function nature() { for (const b of list) if (b.K.eat && b.hp > 0 && !b.pet && b.st === 'idle' && dist(b, X.hero) > 11 && random() < .3) { const p = list.find(q => b.K.eat.includes(q.k) && q.hp > 0 && !q.kid && !q.pet && dist(q, b) < 30); if (p) for (const q of near(b, 16)) if (q.st === 'idle') { q.st = 'chase'; q.prey = p; q.t = 13; } } }
export function step(dt) {
  const h = X.hero; if ((eco -= dt) < 0) { eco = 1; nature(); const lo = FAST && X.view.h > 7 || X.view.h > 13 ? 1 : 0; if (lo !== far) { far = lo; for (const b of list) detail(b, lo); } } wait -= dt; if (wait <= 0) { wait = 5 + random() * 6; spawn(); }
  for (const b of [...list]) {
    const d = dist(b, h); if (!b.pet && d > 90 || (b.st === 'dead' && (b.t -= dt) < 0)) { drop(b); continue; } const y = X.floorY(b.x, b.z);
    if (b.st === 'dead') { b.head.visible = true; b.fall = min(1, b.fall + dt * 2.6); b.o.position.set(b.x, y + b.L * b.sz * .22 * b.fall, b.z); b.o.rotation.set(0, b.a, 0); b.body.rotation.z = b.fall * 1.5; b.legs.forEach((l, i) => { l.rotation.x = (i < 2 ? -.5 : .5) * b.fall; if (l.knee) l.knee.rotation.x = (i < 2 ? .7 : -.6) * b.fall; }); b.head.rotation.x = .3 * b.fall; continue; }
    if (b.ridden) { const v = hypot(h.x - b.x, h.z - b.z) / max(dt, 1e-3); b.x = h.x; b.z = h.z; b.a = h.a; b.v += (min(12, v) - b.v) * min(1, dt * 9); b.st = 'idle'; b.act = 0; b.t = 1; }
    b.t -= dt; b.cd -= dt; if (b.calm > 0) b.calm -= dt; let want = 0; const own = X.zoneAt(h.x, h.z) === 'me', safe = own || h.car || h.ride || X.inside();
    if ((b.c -= dt) < 0) { b.c = 9 + random() * 22; if (d < 45 && !(b.k === 'wolf' && X.night() < .5) && b.st === 'idle') say(b); } if (Season.snow() > .5 && d < 20 && b.k !== 'hen' && (b.br = (b.br || random() * 3) - dt) < 0) { b.br = 2.4; const q = b.L * b.sz; X.puff(b.x + sin(b.a) * q * 1.3, y + q * 1.35, b.z + cos(b.a) * q * 1.3, { life: 1.3, size: .12 + q * .1, grow: .5, vy: .35, spread: .1, a: .3, col: [.9, .94, 1] }); }
    if (b.tree && b.st !== 'dead') { if (climb(b, d, y, dt)) continue; } if (b.k === 'hedgehog') { b.ball = d < 2.6 ? 1 : max(0, (b.ball || 0) - dt * .4); const up = b.ball < .5; b.head.visible = up; for (const l of b.legs) l.visible = up; if (!up) { b.v = 0; b.t = max(b.t, 1); } }
    const air = b.K.shy ? scent(b) : 1, shy = b.K.shy * (h.quiet > 0 ? .45 : 1) * air;
    if (b.st === 'alert') { if ((b.al -= dt) < 0) { b.st = 'idle'; b.wary = 6; if (d < shy * 1.25) scare(b, h.x, h.z); } } else if (b.K.shy && b.st === 'idle' && !b.wary && /deer|hare|moose/.test(b.k) && d < shy * 1.45 && d > shy * .8) { b.st = 'alert'; b.al = .9 + random() * .9; b.act = 0; } if (b.wary > 0 && (b.wary -= dt) <= 0) b.wary = 0;
    if (b.K.shy && !(b.calm > 0) && !(b.k === 'stray' && h.quiet > 0) && b.st !== 'run' && d < max(shy * (b.st === 'alert' ? .85 : 1), min(34, h.noise || 0))) scare(b, h.x, h.z);
    if (b.st === 'idle' && !b.pet && b.K.shy && X.foes.length) { const z = X.foes.find(z => dist(z, b) < 5); if (z) { scare(b, z.x, z.z); if (!z.boss && !(z.seen > 0)) z.go = { x: b.x, z: b.z }; } }   /* мертвец увязывается за убежавшим */
    if (b.k === 'wolf' && !(b.calm > 0) && b.st !== 'run' && b.st !== 'hunt' && d < 24 && !safe && X.night() > .5) for (const q of near(b, 16)) { q.st = 'hunt'; q.t = 20; }
    if ((b.k === 'boar' && d < 3.6 || b.k === 'bear' && d < 8) && b.st === 'idle' && !safe) { b.st = 'hunt'; b.t = 9; }
    if (b.ridden) want = b.v; else if (b.st === 'chase' || b.st === 'feast') want = prowl(b, d, dt); else if (b.st === 'alert') { turn(b, atan2(h.x - b.x, h.z - b.z), dt, 4); } else if (b.farm) want = ramble(b, dt); else if (b.pet) want = heel(b, d, dt); else if (b.st === 'run') { want = b.K.v * (b.k === 'hare' && sin(b.t * 5) > .6 ? .7 : 1); turn(b, b.to + (b.k === 'hare' ? sin(b.t * 4.2) * .9 : 0), dt); if (b.t < 0) { b.st = 'idle'; b.t = 2; b.act = 0; } }
    else if (b.st === 'hunt') {
      if (b.t < 0 || safe || X.fires.some(q => hypot(q.x - b.x, q.z - b.z) < 9)) { scare(b, h.x, h.z, 5); continue; } const i = near(b, 30).indexOf(b), side = (i % 2 ? 1 : -1) * (i > 0 ? .7 : 0) * min(1, d / 9); turn(b, atan2(h.x - b.x, h.z - b.z) + side, dt, 7); want = d < 1.5 ? 0 : b.K.v * (d > 9 ? .82 : 1);
      if (d < 1.75 && b.cd <= 0) { b.cd = 1.35; b.lunge = 1; X.after(.18, () => { if (b.hp > 0 && dist(b, h) < 2.2 && W.clear(b.x, b.z, h.x, h.z, 1)) X.hurt(b.K.bite); }); } }
    else { if (b.t < 0) { b.act = random() < .6 ? 1 : 0; b.t = 3 + random() * 5; const L = b.lead && list.includes(b.lead) && b.lead.hp > 0 ? b.lead : null; if (L && dist(L, b) > (b.kid ? 2 : 4.5)) { b.act = 0; b.to = atan2(L.x - b.x, L.z - b.z); } else if (!b.act) b.to = b.a + (random() - .5) * 2.4; if (b.k === 'bear' && d < 15 && !b.rose) { b.rose = 1; b.rear = 1.9; say(b, 2); } if (b.k === 'fox' && b.act && random() < .5) { b.jump = .55; X.snd('squeak', .5, b); } }
      if (!b.act && b.t > 1.5) { want = b.K.v < 1 ? b.K.v : 1.1; turn(b, b.to ?? b.a, dt, 2); } if (b.act && b.k === 'boar' && random() < dt * 7) X.puff(b.x + sin(b.a) * .75, y + .08, b.z + cos(b.a) * .75, { life: .6, size: .1, vy: 1.6, g: 6, spread: 1.2, a: .8, col: [.3, .22, .15] }); if (b.act && W.inLake(b.x + sin(b.a) * 1.3, b.z + cos(b.a) * 1.3) && random() < dt * 2) X.puff(b.x + sin(b.a) * 1.1, W.WATER_Y + .05, b.z + cos(b.a) * 1.1, { life: 1.2, size: .12, grow: .8, vy: 0, spread: .1, a: .4, col: [.8, .9, .95] }); }
    if (b.hp < b.max * .55 && !b.pet) { want *= .7; if (b.v > .5 && (b.dr = (b.dr || 0) - dt) < 0) { b.dr = .9; Gore.pool(b.x, b.z, .28); } }   /* подранок хромает и оставляет след */ if (b.sick) want *= .75;
    b.v += (want - b.v) * min(1, dt * 5); if (b.v > .05 && !b.ridden) { const ox = b.x, oz = b.z; b.x += sin(b.a) * b.v * dt; b.z += cos(b.a) * b.v * dt; W.collide(b, b.r); if (W.inLake(b.x, b.z)) { b.x = ox; b.z = oz; b.to = b.a = b.a + 2; } else if (hypot(b.x - ox, b.z - oz) < b.v * dt * .4) b.to = b.a + 1.3; }
    // походка: шаг, рысь и галоп выбирает скорость, а частоту шага — длина ноги: стопа стоит на земле и не едет
    const LG = b.L * b.sz, Fr = b.v * b.v / (9.8 * LG), gait = Fr < .45 ? 0 : Fr < 2.4 ? 1 : 2, A = b.v < .06 ? 0 : min(.72, .2 + .3 * sqrt(Fr)), fast = gait === 2; b.am = (b.am || 0) + (A - (b.am || 0)) * min(1, dt * 8); const on = STAND[gait]; if (A) b.ph += dt * PI * on * b.v / (LG * max(.16, b.am)); const off = GAIT[gait]; b.of ||= [...off]; let low = 0; const s = sin(b.ph);
    b.legs.forEach((l, i) => { b.of[i] += (off[i] - b.of[i]) * min(1, dt * 6); if (b.kit === 'hen') { l.rotation.x = i < 2 ? sin(b.ph + i * PI) * b.am : 0; return; } const lame = i === 1 && b.hp < b.max * .55 && b.max < 1e8 ? .45 : 1, u = ((b.ph / (2 * PI) + b.of[i]) % 1 + 1) % 1, am = b.am * lame; let t, up = 0; if (u < on) { t = am * (2 * u / on - 1); low += (1 - cos(t)) / 4 / on; } else { const w = (u - on) / (1 - on); t = am * (1 - 2 * w * w * (3 - 2 * w)); up = sin(w * PI); }
      l.rotation.x = t; l.knee.rotation.x = up * (b.am + .12 * (b.am > .1 ? 1 : 0)) * (i < 2 ? 1.7 : -1.35); });
    b.lunge = max(0, (b.lunge || 0) - dt * 3.4); const eat = b.st === 'idle' && b.act && b.v < .2 ? 1 : 0; b.hd = (b.hd || 0) + (eat - (b.hd || 0)) * min(1, dt * 3); b.head.rotation.x = b.hd * (DOWN[b.kit] ?? .75) + (b.st === 'alert' ? -.18 : 0) + (fast ? .25 : 0) + sin(b.ph * 2) * b.am * .1 + sin(b.ph * .3 + b.t * 5) * .05 * b.hd - b.lunge * .5; b.head.rotation.y = b.hd < .3 && b.v < .2 ? sin(b.t * 1.7) * .5 : 0;
    if (b.down || b.dl) { b.dl = max(0, min(1, (b.dl || 0) + (b.down ? dt * 3 : -dt * 3))); b.body.rotation.z = b.dl * 1.35; } b.jump = max(0, (b.jump || 0) - dt); b.rear = max(0, (b.rear || 0) - dt); const hop = fast ? max(0, sin(b.ph * 2 + 1.2)) * b.L * (b.k === 'hare' ? .55 : .16) : gait === 1 ? abs(s) * b.L * .035 : 0, up = b.rear > 0 ? min(1, b.rear * 2.4, (1.9 - b.rear) * 3) : 0; b.body.position.y = b.dl ? .12 * b.dl : hop - low * b.L + (b.jump > 0 ? sin(b.jump / .55 * PI) * .9 : 0) + up * b.L * .55; b.body.rotation.x = (fast ? sin(b.ph * 1 + 1) * .11 : 0) - up * 1.15 + (b.jump > 0 ? (.27 - b.jump) * 2.4 : 0); b.body.position.z = b.lunge * .45; const q = .35 * b.sz, fy = X.floorY(b.x + sin(b.a) * q, b.z + cos(b.a) * q), by = X.floorY(b.x - sin(b.a) * q, b.z - cos(b.a) * q); b.o.position.set(b.x, y, b.z); b.o.rotation.set(-atan2(fy - by, q * 2), b.a, 0, 'YXZ');
  }
}

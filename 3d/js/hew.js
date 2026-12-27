// Рубить можно всё: ветки, заборы, лавки, фонари, чужую мебель, пни. Срубленные деревья и разбитые камни отрастают сами за несколько дней.
// Сломанное хранится в S.gone рядом с узлами: ключ узла — номер, ключ вещи — «клетка|место», поэтому при переезде оно остаётся на своём участке.
import * as THREE from 'three';
import { KIT, mat, LITE, depthOf } from './gfx.js';
import * as D from './data.js';
import * as R from './game.js';
import * as W from './world.js';
import * as ui from './ui.js';
import * as Gore from './gore.js';
import * as Phys from './physics.js';
import { placed, myDyn, PAVED } from './place.js';

const { hypot, sin, cos, atan2, abs, min, max, random, PI, floor } = Math, wrap = a => atan2(sin(a), cos(a)), pick = L => L[random() * L.length | 0];
/** Убрано под стройку: вернётся, если место освободят. NEVER не вернётся никогда */
export const CLEAR = 999999, NEVER = 1e6;
/** То, что руками не свалить, и то, на чём держится игра */
const KEEP = /^(tram|rail|crater|manhole|minehead|pylon|ferris|coaster|carousel|lighthouse|pier|plane|heli|crane|watertower|silo|debris|garages|trafo|tank|mast|radar|wagon|grass|stump|pebble|lily|wr_tank|wr_bus|car_bus|bloom_|yard_|lane)/;
/** Что это и сколько выдержит. drop — что выпадет */
const KIND = {
  soft: { re: /^(fern|weed|bloom|rosebush|cattail|twigs|sapling|flowers|bush|planter|tub|anthill|mushroom)/, hp: 6, col: [.2, .3, .1], n: 5, snd: 'swing', drop: [['wood', .12, 1, 1]] },
  flesh: { re: /^(body|skelet|bodybag|scare)/, hp: 45, col: [.3, .03, .03], n: 10, snd: 'hit', drop: [['cloth', .6, 1, 2], ['tokens', .3, 1, 3]] },
  cloth: { re: /^(mattress|bags|camp|laundry|hay|garbage|sandbags|case|tent)/, hp: 40, col: [.55, .5, .42], n: 12, snd: 'swing', drop: [['cloth', .9, 1, 3]] },
  stone: { re: /^(grave|statue|fountain|jersey|rubble|derel|bollard|tumba|monument)/, hp: 260, col: [.5, .5, .48], n: 20, snd: 'chop', drop: [['stone', 1, 2, 6]] },
  metal: { re: /^(car_|wr_|wheel|lamp|lantern|signal|dumpster|barrels|bin|hydrant|powerbox|container|guard|sign|billboard|busstop|vending|phonebox|adbox|clock|mailbox|fence_net|bikes|cart|pram|tires|stand|spikes|swing|kiosk|roadjunk)/, hp: 130, col: [.42, .43, .45], n: 14, snd: 'crash', drop: [['scrap', 1, 2, 5], ['parts', .15, 1, 1]] },
  wood: { re: /./, hp: 70, col: [.45, .32, .2], n: 14, snd: 'chop', drop: [['wood', 1, 1, 4]] },
}, kinds = {}, kindOf = n => kinds[n] ||= Object.values(KIND).find(k => k.re.test(n));
/** Чем полезна трава: [что, шанс, от, до]. Остальное мягкое даёт только хворост */
const HERB = { weed3: [['cloth', .3, 1, 1], ['herb', .1, 1, 1]], weed5: [['herb', .14, 1, 1]], bloom4: [['herb', .08, 1, 1]], bloom5: [['herb', .06, 1, 1]], bush1: [['berry', .5, 1, 2]], cactus1: [['water', 1, 1, 2]], cactus2: [['water', .7, 1, 1]] };
/** Что кусается: [урон, слова]. До смерти трава не доводит */
const STING = { weed3: [1, 'Крапива!'], weed4: [4, 'Борщевик! Жжёт'], cactus1: [2, 'Колется!'], cactus2: [2, 'Колется!'] }; let itch = 0, crunch = 0;
export function sting(dt) {
  const h = X.hero; if ((crunch -= dt) < 0 && h.v > .8 && !h.car && !h.ride && !(h.hy > .4)) { crunch = .12; let on = 0; W.entries(h.x, h.z, .8, e => { if (e.k !== 0 && e.b.name === 'twigs' && hypot(e.x - h.x, e.z - h.z) < .6 * e.s) on = 1; }); if (on) { crunch = .55; const run = h.v > 3; X.snd('crunch', run ? .8 : .4); h.noise = max(h.noise, run ? 18 : 9); const d = R.S.d.tut; if (d && !d.twig) { d.twig = 1; ui.msg('Ветки хрустят, и мертвецы это слышат. Обходи их, если крадёшься', ''); } } }
  if ((itch -= dt) > 0 || h.ride || h.car || h.hy > .4) return; itch = .35; let s = 0; W.entries(h.x, h.z, 1.2, e => { if (e.k !== 0 && STING[e.b.name] && hypot(e.x - h.x, e.z - h.z) < .32 + .3 * e.s) s = e.b.name; }); if (!s) return; itch = 3.5; S = R.S;
  const [n, t] = STING[s]; S.h.hp = max(min(S.h.hp, 12), S.h.hp - n); X.float(h.x, W.heightAt(h.x, h.z) + 1.9, h.z, t, '#c8e07a'); const d = S.d.tut; if (d && !d.sting) { d.sting = 1; ui.msg('Крапива и борщевик жгут. Обойди или сруби: из крапивы выйдет волокно на ткань', ''); }
}
const GROW = { tree: 1, rock: 1 }, key = e => `${e.b.id}|${e.i}`;
let X, stumps, S, t0 = 0, told = 0, sprout = [];
export function init(ctx) { X = ctx; }

// ---------- рост ----------
/** Лет дереву от пня: 0 — только пень, 1 — взрослое */
export const age = n => { const d = S.gone[n.id]; return d == null ? 1 : max(0, min(1, (S.day + S.t / 24 - d - 1) / (D.NODES[n.kind].back - 1))); };
const covered = n => W.buildings.some(b => hypot(b.x - n.x, b.z - n.z) < b.R && W.buildingAt(n.x, n.z, 1.2) === b) || placed.some(o => hypot(o.x - n.x, o.z - n.z) < (PAVED[o.p.id] ? 1.9 : o.half + n.r + .3));
function size(n) { const k = age(n), e = n.e; W.transformNode(n, k <= 0 ? 0 : .12 + .88 * k); if (e.c) e.c.off = k < .5; n.gone = true; }
/** После стройки и сноса: под домом ничего не лезет, на пустыре зарастает снова. На своей расчищенной земле лес не возвращается */
export function sync() {
  S = R.S; sprout = []; for (const id in S.gone) { const n = W.nodes.get(+id); if (!n || !GROW[n.kind]) continue; const d = S.gone[id]; if (d >= NEVER) continue; const c = covered(n); if (d < CLEAR && c) { S.gone[id] = CLEAR; W.hideNode(n); } else if (d === CLEAR && !c && X.zoneAt(n.x, n.z) !== 'me') S.gone[id] = S.day; if (S.gone[id] < CLEAR) sprout.push(n); } t0 = 0;
}
function draw() {
  const h = X.focus || X.hero, N = LITE ? 24 : 70; if (!stumps) { stumps = new THREE.InstancedMesh(KIT.stump.g, mat('low#i'), N); stumps.frustumCulled = false; stumps.castShadow = !LITE; stumps.customDepthMaterial = depthOf('low#i'); stumps.receiveShadow = true; X.scene.add(stumps); }
  let i = 0; const M = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), v = new THREE.Vector3(), s = new THREE.Vector3(); stumps.userData.at = []; for (const n of sprout) { if (S.gone[n.id] == null || n.fall || abs(n.x - h.x) > 60 || abs(n.z - h.z) > 60) continue; const k = age(n); if (S.gone[n.id] < CLEAR) size(n); if (n.kind === 'tree' && k < .8 && i < N) { stumps.setMatrixAt(i++, M.compose(v.set(n.x, n.e.y - k * .25, n.z), q.setFromAxisAngle(up, n.e.a), s.setScalar(.75 + n.r * .9))); stumps.userData.at.push(n); } }
  stumps.count = i; stumps.instanceMatrix.needsUpdate = true;
}
export function felled(n) { n.fall = 0; if (GROW[n.kind] && !sprout.includes(n)) sprout.push(n); t0 = 0; }
export function step(dt) { sting(dt); if ((t0 -= dt) > 0) return; t0 = 2.5; draw(); }
const stumpNear = (x, z, r) => stumps?.userData.at?.find(n => hypot(n.x - x, n.z - z) < r + .4);
/** Выкорчевать пень: дрова сейчас, дерева здесь больше не будет */
function uproot(n, hit) { n.stump = (n.stump ?? 60) - hit; Phys.burst(n.x, n.e.y + .3, n.z, 5, [.4, .28, .16], 2.4); X.snd('chop'); if (n.stump > 0) return; n.stump = 60; S.gone[n.id] = NEVER; sprout.splice(sprout.indexOf(n), 1); W.hideNode(n); R.give([['wood', 2]]); X.puff(n.x, n.e.y + .2, n.z, { life: 1, size: .5, grow: 1, a: .35, col: [.35, .27, .18] }); X.float(n.x, n.e.y + 1, n.z, 'С корнем', '#d8c08a'); t0 = 0; }
export function near(cand, f) { const n = stumpNear(f.x, f.z, .9); if (n && X.zoneAt(n.x, n.z) === 'me') cand(1.6, { t: 'Выкорчевать пень', x: n.x, z: n.z, do: () => { X.busy(1.1, 'Chop', n.x, n.z); X.after(.6, () => uproot(n, 99)); } }); }

// ---------- вход на участок ----------
const entry = k => { const i = k.lastIndexOf('|'); return W.batch.get(k.slice(0, i))?.L[+k.slice(i + 1)]; };
function vanish(e) { Phys.forget(e); W.transformNode({ e }, 0); if (e.c) { W.removeCollider(e.c); e.c = null; } if (e.node) e.node.gone = true; for (const l of W.lamps) if (hypot(l.x - e.x, l.z - e.z) < 2.4) l.on = false; }
export function enter() { S = R.S; for (const k in S.gone) if (k.includes('|')) { const e = entry(k); if (e) vanish(e); } for (const b of W.buildings) b.br = S.b[b.id]?.br; sync(); }
/** Записей не больше трёхсот: старый хлам кто-нибудь да притащит обратно */
function note(e) { S.gone[key(e)] = S.day; const L = Object.keys(S.gone).filter(k => k.includes('|')); if (L.length > 300) delete S.gone[L.sort((a, b) => S.gone[a] - S.gone[b])[0]]; }

// ---------- удар ----------
/** Прочность вещи: от вида и размера */
const full = (n, K) => { const z = KIT[n].sz; return K.hp * max(.5, min(3.2, Math.cbrt(z[0] * z[1] * z[2]) / 1.1)); };
function smash(e, K, a, hit) {
  const n = e.b.name, y = e.y + min(1.1, KIT[n].sz[1] * .5); e.hp = (e.hp ?? full(n, K)) - hit; const dead = e.hp <= 0; Phys.burst(e.x, y, e.z, dead ? K.n : 3, K.col, dead ? 4 : 2.2, dead ? .14 : .08); X.snd(K.snd, dead ? 1 : .6); if (K === KIND.flesh) { Gore.hit(e.x, y, e.z, dead ? 16 : 7, a, dead && !/skelet|scare/.test(n)); if (dead && /^body\d/.test(n)) Gore.pool(e.x, e.z, 1.5); }
  if (!dead) return e.c && !e.v && !e.fall ? W.transformNode({ e }, 1, .0001 + (random() - .5) * .08) : 0; vanish(e); if (K !== KIND.soft) { note(e); X.puff(e.x, y, e.z, { life: 1.1, size: .5, grow: 1.4, spread: 1.2, vy: .5, a: .35, col: K.col.map(v => v * 1.2) }); R.xp(1); }
  const L = R.roll(HERB[n] || K.drop); if (L.length) R.give(L); const d = S.d.tut; if (!told && d && !d.hew && K !== KIND.soft) { told = d.hew = 1; ui.msg('Ломать можно почти всё: мебель, заборы, фонари. Шум при этом тоже настоящий', ''); }
}
/** Чужая мебель в доме, где стоит герой */
function furniture(x, z, a, reach, arc, hit) {
  const b = W.buildingAt(x, z); if (!b || b.owner === 'me' || b.at || !b.fur?.visible || !S.b[b.id]) return 0; for (const m of b.fur.children) { const p = b.toWorld(m.position.x, m.position.z, {}), d = hypot(p.x - x, p.z - z); if (d > reach + .5 || d > .7 && abs(wrap(atan2(p.x - x, p.z - z) - a)) > arc) continue; if (m.userData.i == null) continue;
    m.userData.hp = (m.userData.hp ?? 55) - hit; const y = b.y + .7; Phys.burst(p.x, y, p.z, m.userData.hp > 0 ? 4 : 16, [.45, .32, .2], m.userData.hp > 0 ? 2.2 : 3.6, .12); X.snd('chop'); if (m.userData.hp > 0) { m.rotation.y += (random() - .5) * .12; m.updateMatrixWorld(true); return 1; }
    (S.b[b.id].br ||= []).push(m.userData.i); b.br = S.b[b.id].br; b.furKey = null; b.furnish(); R.give(R.roll([['wood', .9, 1, 3], ['cloth', .3, 1, 1], ['scrap', .3, 1, 1]])); return 1; } return 0;
}
/** Взмах героя: что попало под руку. Возвращает 1, если попал. Своё в посёлке не ломается: для сноса есть «Деревня» */
export function swing(w, a, hit, foe) {
  const h = X.hero, reach = w.reach, arc = w.arc || .9, tool = w.chop || (w.dmg > 25 ? .7 : .35); S = R.S; let done = furniture(h.x, h.z, a, reach, arc, hit), best = null, bd = 1e9;
  const inArc = (x, z, r) => { const d = hypot(x - h.x, z - h.z); return d < reach + r && (d < .6 || abs(wrap(atan2(x - h.x, z - h.z) - a)) < arc) ? d - r : 1e9; };
  W.entries(h.x, h.z, reach + 3.5, e => { const n = e.b.name; if (e.k === 0 || KEEP.test(n)) return; const node = e.node && !e.node.gone && S.gone[e.node.id] == null && e.node, r = e.c?.R ? min(3.2, e.c.R) : min(1.2, KIT[n].sz[0] * .4), d = inArc(e.x, e.z, r); if (d > 1e8) return; if (node && /^(tree|rock|log|wreck)$/.test(node.kind)) { if (d < bd) { bd = d; best = node; } return; } if (e.node && GROW[e.node.kind]) return; const K = kindOf(n); if (K === KIND.soft) return void (smash(e, K, a, hit), done ||= 1); if (!foe && W.clear(h.x, h.z, e.x + (h.x - e.x) * .5, e.z + (h.z - e.z) * .5, -1)) { smash(e, K, a, hit * (K === KIND.wood ? max(.8, tool) : 1)); done = 1; } });
  if (!foe && best) { X.chop(best, tool); done = 1; } const s = !foe && !best && stumpNear(h.x + sin(a) * .9, h.z + cos(a) * .9, .7); if (s) { uproot(s, 14 * tool); done = 1; } return done;
}

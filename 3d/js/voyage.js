// Дорога между участками мира: карта мира, переезды, метро, знамя над захваченной землёй, походы гарнизона и дипломатия. Состояние в S.d.w, расчёт войн в globe.js.
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as W from './world.js';
import * as ui from './ui.js';
import * as Globe from './globe.js';
import * as States from './states.js';
import * as Bots from './bots.js';
import { GW, STATES, BIOMES, KINDS, cellOf, idAt, isSea, biome, kind, nameOf, nextTo, far, who, ALL } from './lands.js';
import { REGIONS } from './regions.js';

const { hypot, sin, cos, PI, max, min, abs, round, floor, random } = Math, pick = a => a[floor(random() * a.length)], clamp = (v, a, b) => max(a, min(b, v)), OPP = { W: 'E', E: 'W', N: 'S', S: 'N' }, SIDE = { W: [-1, 0], E: [1, 0], N: [0, -1], S: [0, 1] };
let X, S, w, k0 = 0, asked = 0; export function init(ctx) { X = ctx; }
export const title = id => id < 100 ? REGIONS[id].n : nameOf(id), known = id => w.seen.includes(id) || Globe.near4(id).some(n => w.seen.includes(n));
/** Выезды: у ручных участков сторона считается по месту */
export const exits = W.EXITS.map(([x, z, n, to, side]) => { const s = side || (/Причал|причал|Пирс|Порт/.test(n) ? 'sea' : /поле|Аэро/.test(n) ? 'air' : abs(x) > abs(z) ? x > 0 ? 'E' : 'W' : z > 0 ? 'S' : 'N'); return { x, z, n, side: s, to: to ?? (SIDE[s] ? nextTo(W.REG, s) : -1) }; });

// ---------- переезд ----------
const free = (x, z) => { for (let i = 0; i < 60; i++) { const a = i * 2.4, q = i * .45, p = { x: x + sin(a) * q, z: z + cos(a) * q }; if (abs(p.x) < 470 && abs(p.z) < 470 && !W.inLake(p.x, p.z) && W.isFree(p.x, p.z, .6) && !W.buildingAt(p.x, p.z, 1)) return p; } return null; };
/** Встать у того края, с которого приехали */
export function arrive() {
  S = R.S; const a = S.arr; if (!a) return; delete S.arr; const s = OPP[a.side], road = exits.find(e => e.side === (s || a.side)) || exits.find(e => /sea|boat/.test(e.side) && a.side === 'sea'); let p = null;
  if (s) { const [dx, dz] = SIDE[s]; p = road && abs((dx ? road.z : road.x) - a.t) < 60 ? free(dx ? dx * 456 : road.x, dz ? dz * 456 : road.z) : free(dx ? dx * 456 : clamp(a.t, -430, 430), dz ? dz * 456 : clamp(a.t, -430, 430)); } p ||= road && free(road.x, road.z) || free(W.SPAWN.x, W.SPAWN.z) || W.SPAWN;
  Object.assign(S.h, { x: p.x, z: p.z, a: Math.atan2(-p.x, -p.z) }); if (a.car) { const c = S.cars.at(-1); if (c) { c.x = p.x + 3; c.z = p.z; c.a = S.h.a; } } S.late = a.h || 0;
}
export function enter() {
  S = R.S; w = S.d.w ||= Globe.fresh(); for (const k in STATES) S.rel[k] ??= STATES[k].rel; k0 = S.kills - (w.kill[W.REG] || 0); asked = 0; const first = !w.seen.includes(W.REG); if (first) { w.seen.push(W.REG); if (W.FAR) { R.xp(40); S.d.know += 3; } }
  if (w.goal === W.REG) w.goal = null; if (W.FAR && first && !S.cars.length) for (let i = 0; i < 2; i++) { const L = Object.values(W.PLACES), q = pick(L), p = q && free(q[0] + 9, q[1] + 6 + i * 7); if (p) S.cars.push({ t: pick(['sedan', 'wagon', 'pickup', 'van', 'moto']), x: p.x, z: p.z, a: random() * 6, col: pick(['#a86a3a', '#3f6a94', '#c9a13a', '#6a7a5a', '#8a3f34']), hp: 15 + random() * 45, fuel: random() * 6 }); }
  Bots.enter(); if (S.late) { const h = S.late; delete S.late; X.after(.6, () => { R.time(h); trouble(); }); }
  if (W.FAR) X.after(1.2, () => { const o = Globe.own(w, W.REG), F = who(o); ui.banner([`${KINDS[kind(W.REG)]}, ${BIOMES[biome(W.REG)].toLowerCase()}`, title(W.REG), o === 'me' ? 'Твоя земля. Местные делают вид, что рады' : o ? `${F.n}. ${F.t}` : 'Ничья земля. Хочешь — бери, хочешь — помирай', F.c]); });
}
/** По приезде иногда встречают */
function trouble() { if (!W.FAR || random() > .3 || S.day < 3) return; const h = X.hero; Bots.raid(pick(['band', 'band', 'reb']), h, 3 + min(3, floor(S.day / 6))); }
const inCar = () => X.hero.car, boat = to => isSea(to) || isSea(W.REG) && W.REG !== 0 && !exits.some(e => e.to === to && SIDE[e.side]);
/** Цена пути: топливо и часы */
export const fare = to => { const d = max(1, far(W.REG, to)), c = inCar(), b = boat(to); return { fuel: b ? round(3 + d * 2) : c ? round(1 + d * 2 * D.CARS[c.t].use) : 0, h: b ? 1 + d * 1.2 : c ? .5 + d * .8 : 2 + d * 4 }; };
/** Можно ли туда ехать: null или причина отказа */
export function why(to) {
  if (to < 0) return 'Дальше только край карты'; if (X.raiding()) return 'Сначала отбей набег'; if (X.foes.some(e => e.seen > 0 && hypot(e.x - X.hero.x, e.z - X.hero.z) < 18)) return 'Оторвись от погони'; if (!known(to)) return 'Дороги туда ты пока не знаешь'; const h = X.hero, f = fare(to);
  if (boat(to)) { if (h.car) return 'Машину на лодку не погрузить. Пробовали. Утонули'; if (!exits.some(e => /sea|boat/.test(e.side) && hypot(e.x - h.x, e.z - h.z) < 30)) return 'Нужна лодка: дойди до причала'; if (R.avail('fuel') < f.fuel) return `Мотору нужно топлива: ${f.fuel}`; } else if (h.car) { if (h.car.fuel < f.fuel) return `В баке мало топлива, нужно ${f.fuel} л`; } else if (far(W.REG, to) > 1.5) return 'Пешком так далеко не дойти. Нужна машина'; return null;
}
export function go(to, side) {
  const e = why(to); if (e) return ui.msg(e, 'bad'); const h = X.hero, f = fare(to), b = boat(to), car = h.car; if (b) R.pay({ fuel: f.fuel }); else if (car) car.fuel -= f.fuel; const [x, y] = cellOf(W.REG), [u, v] = cellOf(to); side ||= b ? 'sea' : abs(u - x) > abs(v - y) ? u > x ? 'E' : 'W' : v > y ? 'S' : 'N';
  ui.close(); S.h.x = h.x; S.h.z = h.z; sessionStorage.setItem('pepel-go', JSON.stringify({ n: title(to), o: who(Globe.own(w, to)).n, k: b ? 'sea' : car ? 'car' : 'foot', to })); R.travel(to, { side, t: /[WE]/.test(side) ? h.z : h.x, h: f.h, car: !!car && !b }, b ? null : car); document.body.classList.add('leave'); setTimeout(() => location.reload(), 420);
}
/** Край участка: спросить, ехать ли дальше */
function edge() {
  const h = X.hero, s = h.x < -465 ? 'W' : h.x > 465 ? 'E' : h.z < -465 ? 'N' : h.z > 465 && !W.under(h.z) ? 'S' : ''; if (!s) { if (max(abs(h.x), abs(h.z)) < 440) asked = 0; return; } if (asked) return; asked = 1; if (h.car && X.Car.car) X.Car.car.v = 0; const to = nextTo(W.REG, s); if (to < 0) return ui.msg('Дальше край карты. Там драконы и дедлайны', ''); if (isSea(to)) return ui.msg('Дальше море. Нужен причал', ''); ask(to, s);
}
function ask(to, s) { const o = Globe.own(w, to), F = who(o), f = fare(to), e = why(to); ui.dialog(`Впереди: ${title(to)}`, `${KINDS[kind(to)]}, ${BIOMES[biome(to)].toLowerCase()}. ${F.n}. ${F.t || 'Никто не правит, никто и не поможет.'}\n\nПуть займёт ${round(f.h)} ч${f.fuel ? `, топлива уйдёт ${f.fuel}` : ''}.${e ? `\n\n${e}.` : ''}`, e ? [['Понятно']] : [[boat(to) ? 'Отчалить' : 'Поехали', () => go(to, s)], ['Ещё не время']]); }
export function near(cand, f) {
  if (!w) return; for (const e of exits) { const d = hypot(e.x - f.x, e.z - f.z); if (d < 6) cand(d - 3, { t: /sea|boat|air/.test(e.side) ? e.side === 'air' ? 'Карта мира' : 'К лодке' : 'Дальше по дороге', x: e.x, z: e.z, do: () => e.to >= 0 ? ask(e.to, SIDE[e.side] ? e.side : 'sea') : ui.open('world') }); }
  for (const [i, m] of W.METRO.entries()) { const up = X.building(m.up), dn = X.building(m.dn); if (up && hypot(up.x - f.x, up.z - f.z) < 7) cand(-.5, { t: 'Спуститься в метро', x: up.x, z: up.z, do: () => ride(dn, m.n) }); if (dn && W.under(f.z) && abs(f.x - dn.x) < dn.m.w / 2 + 2) { if (hypot(dn.x - f.x, dn.z - f.z) < 4) cand(.2, { t: 'Подняться наверх', x: dn.x, z: dn.z, do: () => { const o = up.doors[0].out; hop(o.x, o.z, 'Свежий воздух. Ну, как свежий'); } }); const nx = W.METRO[i + (f.x > dn.x ? 1 : -1)]; if (nx && abs(f.x - dn.x) > dn.m.w / 2 - 6) cand(.1, { t: `Туннель: ${nx.n}`, x: f.x, z: f.z, do: () => tunnel(X.building(nx.dn), nx.n, f.x > dn.x) }); } }
  const q = flagAt(); if (q && hypot(q.x - f.x, q.z - f.z) < 9 && ready()) cand(.4, { t: 'Поднять знамя', x: f.x, z: f.z, do: raise });
}
export const hop = (x, z, t) => { const h = X.hero; h.x = x; h.z = z; W.collide(h, h.r); X.focus.set(x, 0, z); W.stream(x, z, 96, 1); for (const e of [...X.foes]) if (hypot(e.x - x, e.z - z) > 60) e.seen = 0; X.snd('swing'); if (t) ui.msg(t); };
const ride = (b, n) => { hop(b.x, b.z, `Станция «${n}». Поездов нет, контролёры, говорят, остались`); };
/** Туннель пешком: темно, и не всегда пусто */
function tunnel(b, n, right) { R.time(.4); hop(b.x + (right ? -1 : 1) * (b.m.w / 2 - 8), b.z, pick([`Туннель вывел к станции «${n}»`, 'Шёл по шпалам, считал крыс. Крыс больше', 'В темноте кто-то дышал. Потом перестал. Это хуже'])); if (random() < .6) for (let i = 0; i < 2 + floor(random() * 4); i++) X.spawn(b.x + (random() - .5) * 20, b.z + (random() - .5) * 3).seen = 6; }

// ---------- захват участка ----------
const flagAt = Bots.center, garr = () => (W.FAR?.people || []).filter(p => p.garr || p.gun && !p.shop).length;
/** Сколько ещё сделать, чтобы земля стала твоей: [сделано, нужно, что] или null, если захватывать нечего */
export function claimState() { if (!W.FAR || !w) return null; const o = Globe.own(w, W.REG), n = w.kill[W.REG] || 0; if (o === 'me') return null; const G = garr(); return o && o !== 'roy' && G ? [min(n, G), G, 'стражи'] : [min(S.kills - k0, o === 'roy' ? 40 : 15), o === 'roy' ? 40 : 15, 'мертвецов']; }
/** Что писать в углу экрана вместо задания, пока герой не дома */
export function task() {
  if (!W.FAR || !w) return null; const q = claimState(), o = Globe.own(w, W.REG); if (w.goal != null && w.goal !== W.REG) return { n: `В путь: ${title(w.goal)}`, t: 'Стрелка ведёт к выезду с участка' }; if (!q) return { n: title(W.REG), t: 'Твоя земля. Укрепи её на карте мира, пока соседи не передумали' };
  return ready() ? { n: 'Поднять знамя', t: 'Дойди до центра поселения и нажми «Поднять знамя»' } : { n: title(W.REG), t: `${o && o !== 'roy' ? 'Можно торговать, а можно захватить' : 'Чтобы забрать участок, зачисти его'}: уложить ${q[2]} ${q[0]} из ${q[1]}` };
}
const ready = () => { const q = claimState(); return q && q[0] >= q[1]; };
export function fell(m) { if (!w || m.f === 'me') return; w.kill[W.REG] = (w.kill[W.REG] || 0) + 1; if (ready()) ui.banner(['Гарнизон разбит', title(W.REG), 'Подними знамя в центре, и земля твоя', '#ffc233']); }
function raise() {
  if (!S.d.town) return ui.msg('Чьё знамя? Сначала оснуй свой посёлок', 'bad');
  const cost = { cloth: 4, wood: 8 }, o = Globe.own(w, W.REG); if (X.men.some(m => m.garr && m.f === o)) return ui.msg('Стража ещё жива и против', 'bad'); if (!R.pay(cost)) return ui.msg('Нужно: ' + R.costText(cost), 'bad'); const h = X.hero, p = { id: 'flag', x: +(h.x + 1.6).toFixed(1), z: +h.z.toFixed(1), a: 0, hp: D.BUILD.flag.hp, r: W.REG }; X.busy(1.6, 'Build', p.x, p.z);
  X.after(1.4, () => { Globe.set(w, W.REG, 'me'); w.f[W.REG] = 1; S.put.push(p); X.Pl.addPlaced(p); if (STATES[o]) { S.rel[o] = max(-100, S.rel[o] - 25); w.pw[o] *= .85; } for (const s of W.SITES) if (S.b[s[0]].o === o) S.b[s[0]].o = null; const b = X.nearest(h); if (b && !b.owner) S.b[b.id].o = 'me'; for (const m of X.men) if (m.f === o) { m.f = 'me'; m.shop = 0; m.garr = 0; } R.xp(180); S.d.know += 12; X.sync(); X.snd('good'); R.save(); w.log.unshift([S.day, `${S.d.name} поднимает знамя над «${title(W.REG)}». Соседи проверяют замки`, 'me', W.REG]);
    ui.dialog('Земля твоя', `«${title(W.REG)}» под твоим знаменем. ${STATES[o] ? `${STATES[o].boss[0].toUpperCase() + STATES[o].boss.slice(1)} передаёт: «Ну и сука же ты». Считай, что это поздравление.` : 'Возражающих не осталось: они лежат вокруг.'}\n\nКаждый день участок приносит припасы. Соседи тоже об этом знают, так что укрепи его на карте мира.`, [['Моё']]); });
}

// ---------- день в мире ----------
/** Власть слабеет с расстоянием: укрепления и староста её держат. От неё зависит, сколько участок отдаёт */
export const hold = id => clamp(1.06 - far(0, id) * .075 + (w.f[id] || 0) * .05 + (w.rule?.[id] ? .28 : 0) + (C.tech('radio') ? .08 : 0), .1, 1);
const unrule = id => { const n = w.rule?.[id]; if (!n) return; delete w.rule[id]; const f = S.folk.find(f => f.wrl === id); if (f) { delete f.wrl; f.job = 'free'; } };
const mineCells = () => ALL.filter(id => Globe.own(w, id) === 'me');
export function dawn() {
  if (!w) return; const T = R.town(), had = Object.keys(w.war).length, L = Globe.tick(w, S.day, Math.random, { reg: W.REG, def: T.def + S.d.dip.aid.length * 25, rel: States.rel() }), got = {}; for (const id of mineCells()) { const h = hold(id); for (const [k, v] of Object.entries(Globe.YIELD[kind(id)])) { const n = round(v * h); S.stock[k] = (S.stock[k] || 0) + n; got[k] = (got[k] || 0) + n; } if (h < .35 && id !== W.REG && random() < .08) { Globe.set(w, id, null); unrule(id); w.log.unshift([S.day, `«${title(id)}» разошлись по домам: до твоей власти слишком далеко`, 'lost', id]); ui.msg(`Участок «${title(id)}» больше не твой: слишком далеко, а старосты нет`, 'bad'); } } w.got = got;
  for (const m of [...w.camp]) march(m); const mine = L.filter(e => /lost|held/.test(e.k)), big = L.filter(e => /war|fall|rise/.test(e.k)); for (const e of L) if (e.k === 'siege') Bots.siege(e.a, e.b); for (const e of mine) ui.dialog(e.k === 'lost' ? 'Участок потерян' : 'Атака отбита', e.t + '.', [['Запомню']]); if (big.length) ui.msg('Эфир: ' + pick(big).t, ''); else if (L.length && random() < .4 && had < 99) ui.msg('Эфир: ' + (pick(L).t || 'помехи'), '');
}
function march(m) {
  w.camp.splice(w.camp.indexOf(m), 1); const L = S.folk.filter(f => f.march === m.id), win = random() < Globe.odds(w, m.id, m.f), o = Globe.own(w, m.id); for (const f of L) { f.job = 'guard'; delete f.march; } const dead = L.filter(() => random() < (win ? .08 : .3)); for (const f of dead) { S.folk.splice(S.folk.indexOf(f), 1); R.H.lost(f, `Поход на «${title(m.id)}»`); }
  if (win) { Globe.set(w, m.id, 'me'); w.f[m.id] = 1; if (STATES[o]) { S.rel[o] = max(-100, S.rel[o] - 25); w.pw[o] *= .85; } R.xp(90); S.morale = min(100, S.morale + 6); } else S.morale = max(0, S.morale - 6);
  w.log.unshift([S.day, win ? `Твой отряд взял «${title(m.id)}»` : `Твой отряд обломал зубы о «${title(m.id)}»`, win ? 'me' : 'lost', m.id]); ui.dialog(win ? 'Поход удался' : 'Поход провалился', (win ? `«${title(m.id)}» теперь под твоим знаменем. Отряд вернулся довольный, пьяный и с чужим самоваром.` : `У «${title(m.id)}» вас ждали. Вернулись не все, самовар не нашли.`) + (dead.length ? `\n\nПогибли: ${dead.map(f => f.n).join(', ')}.` : '\n\nПотерь нет.'), [['Ясно']]); R.H.sync();
}
export function step(dt) { if (!w) return; if (!X.hero.ride) edge(); Bots.step(dt); }
/** Стрелка ведёт к выезду в сторону выбранного участка */
export function aim() { if (!w || w.goal == null || w.goal === W.REG) return null; const [x, y] = cellOf(W.REG), [u, v] = cellOf(w.goal), sea = isSea(w.goal), S2 = sea ? ['sea', 'boat'] : [], s1 = u > x ? 'E' : u < x ? 'W' : '', s2 = v > y ? 'S' : v < y ? 'N' : '', L = abs(u - x) >= abs(v - y) ? [s1, s2] : [s2, s1], e = (sea && exits.find(e => S2.includes(e.side))) || exits.find(e => e.side === L[0]) || exits.find(e => e.side === L[1]); return e ? [e.x, e.z] : L[0] ? [SIDE[L[0]][0] * 468 || X.hero.x, SIDE[L[0]][1] * 468 || X.hero.z] : null; }

// ---------- экран карты мира ----------
const BC = { taiga: '#3f5a3c', ash: '#4a4542', sand: '#b8925a', trop: '#4f9a5a', rock: '#3a3438', snow: '#c8d6de', green: '#6f9a48', steppe: '#9a9a58', swamp: '#4a5a44' }, G4 = { city: 'M10 38V14h8v24M20 38V8h9v30M31 38V18h7v20', town: 'M9 38V24l7-6 7 6v14M25 38V18h13v20', vill: 'M9 38V27l8-7 8 7v11M27 38v-8l6-5 6 5v8', base: 'M24 9l13 6v9q0 11-13 16-13-5-13-16v-9z', ind: 'M8 38V22l9 6v-6l9 6V10h5v28z', ruin: 'M10 38V20l5 4V12l6 8v18M26 38V16l5 6 6-4v20' }; let sel = null;
export function draw() {
  const c = document.getElementById('wmap'); if (!c) return; const g = c.getContext('2d'), Z = 48; g.fillStyle = '#16242e'; g.fillRect(0, 0, 960, 960);
  for (const id of ALL) { const [x, y] = cellOf(id), X0 = x * Z, Y0 = y * Z, k = known(id), sea = isSea(id); g.fillStyle = sea ? '#1f4a5c' : BC[biome(id)]; g.globalAlpha = k ? 1 : .42; g.fillRect(X0, Y0, Z, Z); if (sea) { g.fillStyle = BC[biome(id)]; g.beginPath(); g.ellipse(X0 + 24, Y0 + 24, 13, 10, .4, 0, 7); g.fill(); } g.globalAlpha = 1; const o = Globe.own(w, id); if (o) { g.fillStyle = who(o).c; g.globalAlpha = o === 'roy' ? .5 : k ? .5 : .34; g.fillRect(X0, Y0, Z, Z); g.globalAlpha = 1; } if (k && G4[kind(id)]) { g.save(); g.translate(X0 + 8, Y0 + 6); g.scale(.68, .68); g.strokeStyle = '#0c1214cc'; g.lineWidth = 6; const p = new Path2D(G4[kind(id)]); g.stroke(p); g.strokeStyle = '#fff'; g.lineWidth = 2.6; g.stroke(p); g.restore(); } if (!k) { g.fillStyle = '#ffffff30'; g.fillRect(X0 + 22, Y0 + 22, 4, 4); } }
  g.lineWidth = 3; for (const id of ALL) { const [x, y] = cellOf(id), o = Globe.own(w, id); for (const s of ['E', 'S']) { const n = nextTo(id, s); if (n < 0 || Globe.own(w, n) === o) continue; g.strokeStyle = '#0b0f12d0'; g.beginPath(); s === 'E' ? (g.moveTo((x + 1) * Z, y * Z), g.lineTo((x + 1) * Z, (y + 1) * Z)) : (g.moveTo(x * Z, (y + 1) * Z), g.lineTo((x + 1) * Z, (y + 1) * Z)); g.stroke(); } }
  for (const [, , k, id] of w.log.filter(l => l[0] >= S.day - 1 && l[3] >= 0 && /take|roy|lost|held|fall|war/.test(l[2]))) { const [x, y] = cellOf(id); g.strokeStyle = '#ff5a3a'; g.lineWidth = 4; g.beginPath(); g.moveTo(x * Z + 33, y * Z + 5); g.lineTo(x * Z + 43, y * Z + 15); g.moveTo(x * Z + 43, y * Z + 5); g.lineTo(x * Z + 33, y * Z + 15); g.stroke(); }
  g.textAlign = 'center'; g.font = '700 21px Game,sans-serif'; const N = Globe.count(w); for (const [k, q] of Object.entries(STATES)) { if (!N[k]) continue; const L = ALL.filter(id => Globe.own(w, id) === k), m = L.reduce((a, id) => { const p = cellOf(id); return [a[0] + p[0] / L.length, a[1] + p[1] / L.length]; }, [0, 0]), t = q.n.replace(/[«»]/g, ''); g.lineWidth = 6; g.lineJoin = 'round'; g.strokeStyle = '#0b0f12e0'; const tx = clamp((m[0] + .5) * Z, 110, 850); g.strokeText(t, tx, (m[1] + .62) * Z); g.fillStyle = '#fff'; g.fillText(t, tx, (m[1] + .62) * Z); }
  const mark = (id, col, r) => { const [x, y] = cellOf(id); g.strokeStyle = '#0b0f12'; g.lineWidth = 8; g.strokeRect(x * Z + r, y * Z + r, Z - 2 * r, Z - 2 * r); g.strokeStyle = col; g.lineWidth = 4; g.strokeRect(x * Z + r, y * Z + r, Z - 2 * r, Z - 2 * r); }; if (w.goal != null) mark(w.goal, '#5fd0c5', 3); if (sel != null && sel !== W.REG) mark(sel, '#ffffff', 2); mark(W.REG, '#ffa54a', 2); const [hx, hy] = cellOf(W.REG); g.fillStyle = '#ffa54a'; g.beginPath(); g.arc((hx + .5 + X.hero.x / 960) * Z, (hy + .5 + clamp(X.hero.z, -480, 480) / 960) * Z, 6, 0, 7); g.fill(); g.strokeStyle = '#1a1206'; g.lineWidth = 2; g.stroke();
  c.onclick = e => { const b = c.getBoundingClientRect(), id = idAt(floor((e.clientX - b.left) / b.width * 20), floor((e.clientY - b.top) / b.height * 20)); if (id >= 0) { sel = id; ui.refresh(); } };
}
const touch = id => Globe.near4(id).some(n => n === 0 || Globe.own(w, n) === 'me'), guards = () => S.folk.filter(f => f.job === 'guard' && !f.post), force = n => n * 5 + S.sk.leader * 2 + (C.tech('armor') ? 4 : 0) + min(10, R.town().def * .06);
export const PAGES = {
  world() {
    setTimeout(draw); const N = Globe.count(w), id = sel ?? W.REG, o = Globe.own(w, id), F = who(o), k = known(id), { btn, esc } = ui, G = guards().length, war = STATES[o] && S.rel[o] <= -25, f = fare(id), no = id === W.REG ? 1 : why(id), me = N.me || 0, st = STATES[o];
    const rel = st ? `<p class="note">${esc(st.t)} Главный: ${esc(st.boss)}. Отношения ${round(S.rel[o])}${war ? ', <b style="color:var(--red)">война</b>' : ''}. Сила армии ${round(w.pw[o])}, участков ${N[o]}.</p>` : `<p class="note">${o === 'me' ? `Порядок ${round(hold(id) * 100)}%: чем дальше от дома, тем слабее. Укрепления ${w.f[id] || 0} из 5${w.rule?.[id] ? `, староста ${esc(w.rule[id])}` : ''}. В день: ${R.costText(Object.fromEntries(Object.entries(Globe.YIELD[kind(id)]).map(([k, n]) => [k, round(n * hold(id))])))}.${hold(id) < .35 ? ' <b style="color:var(--red)">Люди готовы разбежаться.</b>' : ''}` : esc(F.t || 'Живут кто как. Флага нет, налогов тоже.')}</p>`;
    const B = []; if (id !== W.REG) { B.push(btn('wgo:' + id, `Ехать, ${round(f.h)} ч${f.fuel ? `, ${f.fuel} л` : ''}`, 'pri', !!no)); B.push(btn('wgoal:' + id, w.goal === id ? 'Снять метку' : 'Показать дорогу')); } if (o === 'me') B.push(btn('wrule:' + id, w.rule?.[id] ? 'Отозвать старосту' : 'Послать старосту: порядок +28%'), btn('wfort:' + id, `Укрепить: ${R.costText(FORT)}`, '', (w.f[id] || 0) > 4 || !R.has(FORT))); else if (id && id !== W.REG && touch(id)) B.push(btn('wmarch:' + id, `Отправить стражу: ${G}, шанс ${round(Globe.odds(w, id, force(G)) * 100)}%`, '', G < 2 || w.camp.length > 0));
    if (st) B.push(btn('open:people:' + o, 'Договоры и отношения'));
    return ['Наш край', `368 км², участков 400. Твоих ${me}, у Роя ${N.roy || 0}. Войн идёт: ${Object.keys(w.war).length}`, `<div class="mapw"><canvas id="wmap" width="960" height="960"></canvas><div class="leg">${btn('earth', 'Вся планета', 'pri')}<h3 class="t">${k ? esc(title(id)) : 'Неразведанный участок'}</h3><p><i style="background:${F.c}"></i>${k ? `${KINDS[kind(id)]}, ${BIOMES[biome(id)].toLowerCase()}. ` : ''}${esc(F.n)}</p>${rel}${no && no !== 1 ? `<p class="note">${no}</p>` : ''}<div class="wb">${B.join('')}</div>${w.camp.length ? `<p class="note">Отряд идёт на «${esc(title(w.camp[0].id))}», к утру всё решится.</p>` : ''}
      <h3 class="t">Что говорят в эфире</h3><div class="log">${w.log.slice(0, 14).map(l => `<p><small>День ${l[0]}</small> ${esc(l[1])}</p>`).join('') || '<p>Тихо. Подозрительно тихо</p>'}</div><h3 class="t">Кто держит землю</h3>${Object.entries(N).sort((a, b) => b[1] - a[1]).map(([q, n]) => `<p><i style="background:${who(q).c}"></i>${esc(who(q).n)}: ${n}</p>`).join('')}</div></div>`];
  },
};
const FORT = { metal: 6, ammo7: 8, wood: 12 };
export const acts = {
  wgo: a => go(+a), wgoal: a => { w.goal = w.goal === +a ? null : +a; ui.msg(w.goal != null ? 'Стрелка ведёт к выезду' : 'Метка снята'); }, wfort: a => { if (!R.haul(FORT)) return; w.f[a] = (w.f[a] || 0) + 1; ui.msg('Укрепления выросли', 'good'); },
  wrule: a => { a = +a; if (Globe.own(w, a) !== 'me') return; w.rule ||= {}; if (w.rule[a]) { unrule(a); R.H.sync(); return; } const f = S.folk.find(f => f.job === 'free' && !f.post && !f.el && !f.amb) || S.folk.find(f => !f.post && !f.el && !f.amb && !f.march && !/away|mate|guard/.test(f.job)); if (!f) return ui.msg('Некого послать', 'bad'); f.job = 'away'; f.wrl = a; w.rule[a] = f.n; R.H.sync(); ui.msg(`${f.n}: староста участка «${title(a)}»`, 'good'); },
  wmarch: a => { const L = guards(); if (L.length < 2 || w.camp.length || !touch(+a)) return; w.camp.push({ id: +a, f: force(L.length) }); for (const f of L) { f.job = 'away'; f.march = +a; } R.H.sync(); ui.msg(`Стража уходит на «${title(+a)}». Ворота пока караулит кот`, 'good'); },
};

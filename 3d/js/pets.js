// Живой уголок: куры, козы, коты и попугай. Состояние S.d.pets = { L: [{ k, n, w — когда готов подарок, pat }] }, сами звери живут в beast.js
import * as W from './world.js';
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as ui from './ui.js';
import * as Beast from './beast.js';
import { part, mat } from './gfx.js';

const { hypot, sin, cos, min, random } = Math, dist = (a, b) => hypot(a.x - b.x, a.z - b.z), pick = L => L[random() * L.length | 0], MAX = 6;
let X, d, box = null, live = [], bird = null, t = 0, chat = 8, alarm = 0; export const init = ctx => { X = ctx; };
const now = () => R.S.day * 24 + R.S.t, spot = (o, x, z) => ({ x: o.x + x * cos(o.p.a) + z * sin(o.p.a), z: o.z - x * sin(o.p.a) + z * cos(o.p.a) });
export const all = () => live; const penned = () => d.L.filter(p => !p.own).length;
/** Утром к живому посёлку сами приходят кошки и слетаются птицы */
export function arrive(p = .34) {
  if (!R.hasBase() || X.homes().length < 2) return null; const cats = d.L.filter(q => q.own).length; if ((d.birds || 0) < 9 && random() < p + .15) { d.birds = (d.birds || 0) + 3; ui.msg(pick(['Во дворе поселились голуби. Чинят крышу по-своему', 'К посёлку прилетела стая. Значит, крошки у нас есть', 'Чайки. До моря триста километров, но им здесь нравится']), 'good'); }
  if (cats >= 3 || random() > p) return null; const used = d.L.map(q => q.n), K = D.PETS.cat, n = pick(K.names.filter(n => !used.includes(n))) || pick(K.names), q = { k: 'cat', n, w: now() + 10, pat: -1, own: 1 }; d.L.push(q); box = undefined; sync(); R.S.morale = min(100, R.S.morale + 2); C.log(`Кот ${n} пришёл жить в посёлок`);
  ui.msg(`Пришёл кот. Осмотрел дома, выбрал лучший. Зовут ${n}, он так решил`, 'good'); return q;
}
/** Расставить зверей у загона. Нет загона — ждут, пока построят */
export function sync() {
  const o = X.placed.find(o => o.p.id === 'petbox') || null; if (o === box && live.length + (bird ? 1 : 0) === d.L.filter(p => o || p.own).length) return; for (const b of live) Beast.release(b); live = []; bird?.m.removeFromParent(); bird = null; box = o; const H = X.homes();
  d.L.forEach((p, i) => { if (p.own) { const h = H[i % (H.length || 1)]; if (h) live.push(Beast.keep(p.k, h.x + sin(i * 2.1) * 1.6, h.z + cos(i * 2.1) * 1.6, p)); return; } if (!o) return; if (p.k === 'parrot') { const q = spot(o, 1.8, -1.6), m = part('parrot', mat('prop')); m.position.set(q.x, o.y + 1.75, q.z); m.rotation.y = o.p.a + .5; X.scene.add(m); bird = { m, p, ...q }; } else { const q = spot(o, .7 + sin(i * 2.4) * .8, cos(i * 2.4) * .8 + .2); live.push(Beast.keep(p.k, q.x, q.z, p)); } });
}
export function buy(k) {
  const K = D.PETS[k]; if (penned() >= MAX || k === 'parrot' && d.L.some(p => p.k === k)) return ui.msg(k === 'parrot' && penned() < MAX ? 'Двух попугаев не выдержит никто' : 'Загон полон: тесно, как в маршрутке', 'bad'); if (!R.pay({ tokens: K.p })) return ui.msg('Не хватает жетонов', 'bad');
  const used = d.L.map(p => p.n), n = pick(K.names.filter(n => !used.includes(n))) || pick(K.names); d.L.push({ k, n, w: now() + K.h / 2, pat: -1 }); sync(); R.xp(15); R.S.morale = min(100, R.S.morale + 2); X.snd('good'); ui.msg(`${K.n} теперь твоя забота. Имя: ${n}`, 'good'); return true;
}
const free = i => ui.dialog(`Отпустить: ${d.L[i].n}?`, 'Обратно не придёт. Гордость.', [['Отпустить', () => { d.L.splice(i, 1); sync(); }], ['Оставить']]);
function menu() {
  ui.dialog('Живой уголок', `Зверей: ${penned()} из ${MAX}. ${d.L.map(p => `${p.n} (${D.PETS[p.k].n.toLowerCase()}, ${heart(p)})`).join(', ') || 'Пока тут живёт только надежда'}.\n\nПродавец клянётся, что все привиты. От чего, не уточняет. Гладь каждый день: кто тебя обожает, даёт вдвое больше, а пара заводит малышей.`, [...Object.entries(D.PETS).map(([k, K]) => [`${K.n}: ${K.p} жетонов`, () => buy(k), '']), ...(d.L.length ? [['Кого-то отпустить', () => ui.dialog('Кого?', 'Они всё слышат.', [...d.L.map((p, i) => [p.n, () => free(i), '']), ['Никого']])]] : []), ['Закрыть']]);
}
const ready = p => p.w <= now(), LOVE = 5, tie = p => p.lv || 0; const heart = p => tie(p) >= LOVE ? 'обожает тебя' : tie(p) > 2 ? 'привыкает' : 'присматривается';
export function touch(b) {
  const p = b.data, K = D.PETS[p.k]; X.busy(1, 'Gather', b.x, b.z); if (ready(p)) { p.w = now() + K.h; const g = K.get ? ['', K.get] : pick(D.CATGIFT); R.give(tie(p) >= LOVE ? g[1].map(([k, n]) => [k, n * 2]) : g[1]); if (g[0]) ui.msg(g[0], 'good'); X.snd('item'); return true; }
  if (p.pat !== R.S.day) { p.pat = R.S.day; p.lv = min(10, tie(p) + 1); if (p.lv === LOVE) ui.msg(`${p.n} теперь обожает тебя: подарков вдвое больше`, 'good'); R.S.morale = min(100, R.S.morale + 1); } ui.msg(`${p.n}. ${pick(K.pat)}`); for (let i = 0; i < 3; i++) X.puff(b.x, X.floorY(b.x, b.z) + .8, b.z, { life: 1.1, size: .1, vy: .9, spread: .5, a: .9, col: [1, .45, .5] });
}
export function cand(c, f) {
  if (!d || X.hero.car) return; for (const b of live) { const q = dist(b, f); if (q < 1.5) c(q - .6, { t: ready(b.data) ? D.PETS[b.k].act : `Погладить (${b.data.n})`, x: b.x, z: b.z, do: () => touch(b) }); }
  if (!box) return; const s = spot(box, 0, 2.9); if (dist(s, f) < 1.8) c(.9, { t: 'Живой уголок', x: s.x, z: s.z, do: menu });
}
export function step(dt) {
  if (!d) return; if ((t -= dt) < 0) { t = 1; sync(); } if (!bird) return; const h = X.hero, k = dist(bird, h); if (k > 40) return; bird.m.rotation.y += sin(performance.now() / 700) * dt * .5; alarm -= dt; chat -= dt; const say = (s, c) => { X.float(bird.x, box.y + 2.6, bird.z, s, c, 2.6); X.snd('tune', .15); };
  if (alarm < 0) { const e = X.foes.find(e => dist(e, bird) < 26); if (e) { alarm = 25; e.seen = Math.max(e.seen || 0, 0); say(pick(D.ALARM), '#ff8a7a'); if (k > 12) ui.msg(`${bird.p.n} орёт: мертвецы у загона`, 'bad'); return; } } if (chat < 0 && k < 14) { chat = 14 + random() * 16; say(pick(D.PARROT).replace('Кеша', bird.p.n), '#a8e6a0'); }
}
/** Пара, которая тебя обожает, заводит малыша, если в загоне есть место */
export function brood(p = .18) { if (penned() >= MAX || random() > p) return null; const k = Object.keys(D.PETS).find(k => k !== 'parrot' && d.L.filter(q => q.k === k && !q.own && tie(q) >= LOVE).length > 1); if (!k) return null; const n = pick(D.PETS[k].names.filter(n => !d.L.some(q => q.n === n))) || pick(D.PETS[k].names), q = { k, n, w: now() + D.PETS[k].h, pat: -1, lv: 2 }; d.L.push(q); R.S.morale = min(100, R.S.morale + 5); C.log(`Пополнение в живом уголке: ${n}`); ui.msg(`В живом уголке пополнение: ${n}. Папа делает вид, что ни при чём`, 'good'); return q; }
export function dawn() { if (!d) return; arrive(); if (d.birds > 5 && random() < .35) { R.S.stock.herb = (R.S.stock.herb || 0) + 1; C.log('Птицы натаскали семян: проросла лечебная трава'); } if (!d.L.length) return; for (const q of d.L) if (R.S.day - (q.pat < 0 ? R.S.day : q.pat) > 3) q.lv = Math.max(0, tie(q) - 1); brood(); const S = R.S, g = d.L.find(p => p.k === 'goat'); if (g && random() < .2 && (S.stock.cloth || 0) > 3) { S.stock.cloth -= 2; C.log(`${g.n} сожрала со склада две ткани. Раскаяния не видно`); } if (d.L.some(p => p.k === 'cat')) S.morale = min(100, S.morale + 1); if (d.L.some(p => p.k === 'parrot') && random() < .5) S.d.know += 1; }
export function enter() { d = R.S.d.pets = { L: [], ...R.S.d.pets }; box = undefined; live = []; bird?.m.removeFromParent(); bird = null; sync(); }

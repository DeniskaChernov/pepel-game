// Каждый день по настоящим часам: стройка по таймеру, доход зданий, сундук, задания, налёты на лагеря и набеги, пока игрока нет.
// Всё на Date.now(): игра закрыта, а посёлок живёт. Числа — в D.DAILY.
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as W from './world.js';
import * as Fun from './fun.js';
import * as ui from './ui.js';
import { part, mat, KIT } from './gfx.js';

const { max, min, floor, round, ceil, random, sin, cos, hypot, PI } = Math, pick = a => a[floor(random() * a.length)], $ = i => document.getElementById(i), Q = D.DAILY, MIN = 60000, HOUR = 3600000;
let X, S, d, fight = null, sec = 0, bubs = []; const scaf = new Map();
export const init = ctx => { X = ctx; $('bubs').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; b.dataset.k === 'w' ? X.look(b.dataset.id) : collect(b.dataset.id); }); };
export const fresh = () => ({ works: [], queue: [], pile: {}, last: 0, key: '', streak: 0, chest: '', jobs: [], camps: [], shield: 0, cups: 0, log: [], n: { pile: 0, work: 0, camp: 0 } });
const today = (t = Date.now()) => { const q = new Date(t); return `${q.getFullYear()}-${q.getMonth() + 1}-${q.getDate()}`; };
/** 3661000 → «1 ч 1 мин»; меньше часа — «12:05» */
export const clock = ms => { const s = max(0, ceil(ms / 1000)), h = floor(s / 3600), m = floor(s / 60) % 60; return h ? `${h} ч ${m} мин` : `${floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
const lootText = L => Object.entries(L).map(([k, n]) => `${D.ITEMS[k].n.toLowerCase()} ${n}`).join(', ');
const give = L => { for (const k in L) R.hasBase() && !D.ITEMS[k].wpn && !D.ITEMS[k].gear ? S.stock[k] = (S.stock[k] || 0) + L[k] : R.add(k, L[k]); };

// ---------- стройка ----------
export const work = id => d?.works.find(w => w.id === id), crews = () => 1 + (S.folk.length >= 4) + (C.off('build') > 0) + (R.mine().some(s => s[1] === 'hall' && S.b[s[0]].l > 2));
export const time = l => Q.build[l - 1] * MIN * (1 - C.off('build') * .15) * (C.tech('carp') ? .85 : 1), hurryCost = w => max(2, ceil((w.end - Date.now()) / MIN / 3));
/** Очередь: стройка сама берёт следующее дело, когда свободны люди и на складе всё есть. Платят в день начала */
export const LINE = 6, inLine = id => d.queue.indexOf(id), fits = id => { const b = S.b[id]; return b?.o === 'me' && b.l < 5 && b.c >= 60 && !work(id) && !S.d.blaze?.some(f => f.id === id) && R.has(R.upgCost(b.l)); };
/** Чего ждёт дело из очереди */
export function waits(id) { const b = S.b[id]; if (!b) return 'дом уже чужой'; if (S.d.blaze?.some(f => f.id === id)) return 'сначала потушить'; if (work(id)) return 'достроят нынешний уровень'; if (b.c < 60) return 'нужен ремонт'; const L = Object.entries(R.upgCost(b.l)).filter(([k, n]) => R.avail(k) < n); return L.length ? 'не хватает: ' + L.map(([k, n]) => `${D.ITEMS[k].n.toLowerCase()} ${ceil(n - R.avail(k))}`).join(', ') : 'ждёт бригаду'; }
/** Одна кнопка на всё: начать сейчас, поставить в очередь или убрать из неё */
export function order(id) {
  const i = inLine(id), b = S.b[id]; if (i >= 0) { d.queue.splice(i, 1); R.save(); return true; } if (!b) return false; if (fits(id) && d.works.length < crews()) return start(id); if (b.l + !!work(id) > 4) return false;
  if (d.queue.length >= LINE) return ui.msg(`В очереди уже ${LINE}: прораб больше не запомнит`, 'bad'), false; d.queue.push(id); ui.msg(`В очереди ${d.queue.length}-й: ${waits(id)}`, 'good'); pump(); R.save(); return true;
}
export function first(id) { const i = inLine(id); if (i > 0) d.queue.unshift(d.queue.splice(i, 1)[0]); }
/** Раздать дела свободным бригадам. at — когда освободились: пока игра закрыта, стройка идёт одна за другой */
export function pump(at = Date.now()) { if (!d.queue.length) return; d.queue = d.queue.filter(id => S.b[id]?.o === 'me' && S.b[id].l + !!work(id) < 5 && X.building(id)); while (d.works.length < crews()) { const i = d.queue.findIndex(fits); if (i < 0) return; start(d.queue.splice(i, 1)[0], at); } }
export function start(id, at = Date.now()) {
  if (work(id)) return false; if (d.works.length >= crews()) return ui.msg('Все бригады заняты', 'bad'), false; const c = R.canUp(id); if (!c) return false; R.pay(c); const b = X.building(id), t = time(S.b[id].l) / (b && Fun.near('towercrane', b.x, b.z, 40) ? 1.5 : 1); d.works.push({ id, t0: at, end: at + t, hit: 0 }); ui.msg(`Стройка началась: ${clock(t)}`, 'good'); X.snd('chop'); scaffold(); X.sync(); R.save(); return true;
}
function finish(w, quiet) { d.works.splice(d.works.indexOf(w), 1); const b = S.b[w.id]; if (!b || b.o !== 'me') return scaffold(); d.n.work++; R.raise(w.id); scaffold(); X.done(w.id, quiet); pump(min(Date.now(), w.end)); R.save(); }
export function hurry(id) { const w = work(id); if (!w) return; if (!R.pay({ tokens: hurryCost(w) })) return ui.msg('Не хватает жетонов', 'bad'); finish(w); }
/** Герой помогает молотком: каждый удар снимает 3% срока, всего до трети */
function hammer(w) { const h = X.hero, b = X.building(w.id); h.a = Math.atan2(b.x - h.x, b.z - h.z); X.busy(.8, 'Chop', b.x, b.z); X.after(.5, () => { if (!d.works.includes(w)) return; w.hit++; w.end -= (w.end - w.t0) * .03; X.snd('chop'); R.xp(2); for (let i = 0; i < 7; i++) X.puff(h.x + sin(h.a) * .8, b.y + 1.2, h.z + cos(h.a) * .8, { life: .6, size: .1, spread: 1.6, vy: 1, g: 5, a: .9, col: [.8, .62, .4] }); }); }
export function near(cand, f) {
  for (const w of d.works) { const b = X.building(w.id); if (!b || w.hit > 10) continue; b.toLocal(f.x, f.z, L0); const dx = max(0, Math.abs(L0.x) - b.m.w / 2), dz = max(0, Math.abs(L0.z) - b.m.d / 2), q = hypot(dx, dz); if (q > .01 && q < 1.7) cand(q + .3, { t: 'Помочь стройке', x: f.x, z: f.z, do: () => hammer(w) }); }
  if (fight?.won && !fight.open) { const q = hypot(fight.c.x - f.x, fight.c.z - f.z); if (q < 2.6) cand(q - 1, { t: 'Забрать добычу', x: fight.c.x, z: fight.c.z, do: loot }); }
} const L0 = { x: 0, z: 0 };
/** Леса вокруг дома, который строят */
export function scaffold() {
  for (const [id, g] of scaf) if (!work(id)) { for (const m of g) m.removeFromParent(); scaf.delete(id); } if (!KIT.scaf) return;
  for (const w of d.works) { const b = X.building(w.id); if (!b || scaf.has(w.id)) continue; const L = [], put = (x, y, z, a, id = 'scaf') => { const m = part(id, mat('prop')); m.position.set(x, y, z); m.rotation.y = a; b.obj.add(m); m.updateMatrixWorld(true); L.push(m); }, H = b.m.h + b.extra * b.sh, W2 = b.m.w / 2 + .75, D2 = b.m.d / 2 + .75, door = b.m.doors[0];
    for (let y = 0; y < H - .8; y += 2.2) { for (let x = -W2 + 1.4; x < W2; x += 2.5) if (y || Math.abs(x - door[0]) > 2) put(x, y, D2, 0); for (let z = -D2 + 1.6; z < D2 - 1; z += 2.5) put(W2, y, z, PI / 2); } put(-W2 - .6, 0, D2 + .6, .4, 'scaf_pile'); if (KIT.pallet) { put(-W2 - .7, 0, D2 - 1.6, .2, 'pallet'); put(W2 + .9, 0, D2 + .9, -.3, 'boxes'); } scaf.set(w.id, L); } stages();
}
/** Стройка видна по ходу дела: леса растут ярусами, к концу материалы на земле кончаются */
function stages() { for (const [id, L] of scaf) { const w = work(id), b = X.building(id); if (!w || !b) continue; const p = min(1, max(0, (Date.now() - w.t0) / (w.end - w.t0))), H = b.m.h + b.extra * b.sh; L.forEach((m, i) => { const low = m.position.y < .1, stuff = i >= L.length - (KIT.pallet ? 3 : 1); m.visible = stuff ? i < L.length - 3 * max(0, p - .72) * 3.6 : low || m.position.y < H * p * 1.8; }); } }
/** Где стоит рабочий: первые жители занимаются стройкой */
export function site(i) { const w = d?.works[floor(i / 2)]; if (!w || i > 3) return null; const b = X.building(w.id); if (!b) return null; const q = b.toWorld((i % 2 ? 1 : -1) * b.m.w * .3, b.m.d / 2 + 1.7, {}); return { ...q, stay: 1, work: 1, a: b.a + PI, key: w.id }; }

// ---------- доход: копится над зданием, тронь — и он на складе ----------
export function pile(id) { const s = R.site(id), b = S.b[id], P = s && (Q.make[R.kind(s[1])] || Q.make.home); if (!P || b.o !== 'me') return null; const t0 = d.pile[id] ??= Date.now(), cap = P[1] * b.l * Q.hours; return { k: P[0], n: floor(min(cap, (Date.now() - t0) / HOUR * P[1] * b.l) * (b.c < 30 ? .4 : 1)), cap: floor(cap) }; }
export function collect(id, quiet) { const p = pile(id); if (!p?.n) return 0; const room = max(0, R.town().cap - (S.stock[p.k] || 0)), n = p.k === 'tokens' ? p.n : min(p.n, floor(room)); if (n < 1) { if (!quiet) ui.msg(`Склад полон: ${D.ITEMS[p.k].n.toLowerCase()}`, 'bad'); return 0; } S.stock[p.k] = (S.stock[p.k] || 0) + n; d.pile[id] = Date.now(); d.n.pile++; if (!quiet) { X.snd('item'); const b = X.building(id); X.float(b.x, b.y + b.m.h + 2, b.z, `+${n} ${D.ITEMS[p.k].n.toLowerCase()}`); } return n; }
export function collectAll() { const got = {}; for (const s of R.mine()) { const p = pile(s[0]), n = collect(s[0], 1); if (n) got[p.k] = (got[p.k] || 0) + n; } if (Object.keys(got).length) { ui.msg('Собрано: ' + lootText(got), 'good'); X.snd('good'); } else ui.msg('Пока собирать нечего'); }

// ---------- день: сундук и задания ----------
const total = { kill: () => S.kills, hunt: () => d0().hunted, band: () => d0().bandits, wood: () => S.got.wood || 0, stone: () => S.got.stone || 0, scrap: () => S.got.scrap || 0, pile: () => d.n.pile, work: () => d.n.work, camp: () => d.n.camp }, d0 = () => S.d;
function newDay() {
  const k = today(); if (d.key === k) return; const gap = d.key ? round((new Date(today().replaceAll('-', '/')) - new Date(d.key.replaceAll('-', '/'))) / 864e5) : 1; if (gap > 2) d.streak = 0; d.key = k; const L = Object.keys(Q.jobs).filter(k => R.hasBase() || !['pile', 'work'].includes(k)).sort(() => random() - .5).slice(0, 3); d.jobs = L.map(k => ({ k, n: Q.jobs[k][1], from: total[k](), got: 0 })); d.bonus = 0; camps();
}
export const progress = j => min(j.n, max(0, total[j.k]() - j.from));
export const league = () => { const i = Q.leagues.findLastIndex(q => d.cups >= q[0]); return { i, n: Q.leagues[i][1], next: Q.leagues[i + 1] }; };
const scale = L => { const k = 1 + league().i * .15 + S.lvl * .02; return Object.fromEntries(Object.entries(L).map(([q, n]) => [q, n > 2 ? round(n * k) : n])); };
export function chest() { if (d.chest === d.key) return; const L = scale(Q.week[d.streak % 7]); d.chest = d.key; d.streak++; give(L); X.snd('good'); ui.dialog(`Сундук, день ${(d.streak - 1) % 7 + 1}`, `Внутри: ${lootText(L)}.\n\nЗавтра: ${lootText(scale(Q.week[d.streak % 7]))}.`, [['Забрать']]); R.save(); }
export function claim(i) { const j = d.jobs[i]; if (!j || j.got || progress(j) < j.n) return; j.got = 1; const L = scale(Q.jobs[j.k][2]); give(L); R.xp(30); ui.msg('Награда: ' + lootText(L), 'good'); if (d.jobs.every(j => j.got) && !d.bonus) { d.bonus = 1; const B = scale(Q.bonus); give(B); ui.dialog('Все задания дня', `Премия: ${lootText(B)}.`, [['Отлично']]); } R.save(); }

// ---------- налёты: лагерь на карте, оценка до трёх звёзд ----------
const spotFree = (x, z) => Math.abs(x) < W.HALF - 40 && Math.abs(z) < W.HALF - 40 && W.isFree(x, z, 3) && !W.inLake(x, z) && !W.inTown(x, z) && !W.buildingAt(x, z, 14) && !X.zoneAt(x, z) && W.heightAt(x, z) > W.WATER_Y + .5;
function camp(lv, more = {}) { const h = X.hero; for (let i = 0; i < 300; i++) { const a = random() * 6.28, q = 70 + random() * (120 + lv * 60), x = h.x + sin(a) * q, z = h.z + cos(a) * q; if (!spotFree(x, z)) continue; const base = Q.camp[lv - 1]; return { id: Date.now().toString(36) + lv + floor(random() * 999), x: round(x), z: round(z), lv, n: pick(D.BANDS), loot: Object.fromEntries(Object.entries(base).map(([k, n]) => [k, max(1, round(n * (.8 + random() * .5) * (1 + S.day * .02)))])), st: 0, ...more }; } return null; }
function camps() { d.camps = [...d.camps.filter(c => c.rev && !c.st), ...[1, 2, 3].map(l => camp(l)).filter(Boolean)]; }
export const men = c => 2 + c.lv * 2, best = c => 70 + c.lv * 30;
function assault(c) {
  const was = new Set(X.men); X.band(c.x, c.z, men(c)); const L = X.men.filter(m => !was.has(m)), O = [], put = (id, x, z, a) => { if (!KIT[id]) return; const m = part(id, mat('prop')); m.position.set(c.x + x, W.heightAt(c.x + x, c.z + z), c.z + z); m.rotation.y = a; X.scene.add(m); O.push(m); };
  for (const m of L) { m.home = { x: m.x, z: m.z }; m.n = c.n; m.hp *= .7 + c.lv * .15; m.A.obj.scale.multiplyScalar(1); } put('fire', 0, 1.6, 0); put('crate' in KIT ? 'crate' : 'airdrop', 0, 0, .4); for (let i = 0; i < 1 + c.lv; i++) { const a = i * 6.28 / (1 + c.lv) + .5; put('tent', sin(a) * 6, cos(a) * 6, a + PI); put('sandbags', sin(a + .7) * 8.5, cos(a + .7) * 8.5, a + .7); } put('flag', -1.6, -.6, 0);
  fight = { c, L, O, t: 0, low: 1 }; ui.banner([`Лагерь, уровень ${c.lv}`, c.n, `Врагов: ${L.length}. Быстрее ${best(c)} с и без тяжёлых ран — три звезды`, '#e0503c']); X.snd('siren');
}
function retreat() { for (const m of fight.L) if (X.men.includes(m)) { X.men.splice(X.men.indexOf(m), 1); m.A.dispose(); } for (const o of fight.O) o.removeFromParent(); ui.boss(null); fight = null; }
function loot() {
  const f = fight, c = f.c; f.open = 1; X.busy(1.1, 'Gather', c.x, c.z); X.after(1, () => { const k = .6 + f.stars * .2, L = Object.fromEntries(Object.entries(c.loot).map(([q, n]) => [q, max(1, round(n * k))])), cups = c.lv * 4 + f.stars * 3, was = league().i; c.st = f.stars; d.n.camp++; d.cups += cups; give(L); R.xp(30 + c.lv * 25); note(`Налёт на «${c.n}»: ${f.stars} зв., ${lootText(L)}`); ui.dialog(c.rev ? 'Реванш удался' : 'Лагерь взят', `${'★'.repeat(f.stars)}${'☆'.repeat(3 - f.stars)}\n\nДобыча: ${lootText(L)}. Слава +${cups}.${league().i > was ? `\n\nТеперь ты в лиге «${league().n}»: сундуки и награды богаче.` : ''}`, [['Дальше', retreat]]); R.save(); });
}
const note = t => { d.log.unshift([Date.now(), t]); d.log.length = min(d.log.length, 8); };
export function go(id) { const c = d.camps.find(c => c.id === id); if (!c) return; ui.close(); X.to(c.x + 24, c.z + 6, `лагерь «${c.n}»`); }
export const marks = () => d ? d.camps.filter(c => !c.st).map(c => ({ x: c.x, z: c.z, c: c.rev ? '#ff7a5a' : '#e0503c' })) : [];

// ---------- возвращение ----------
function comeback() {
  const away = d.last ? Date.now() - d.last : 0; d.last = Date.now(); for (let w, n = 0; n++ < 40 && (w = d.works.filter(w => w.end <= Date.now()).sort((a, b) => a.end - b.end)[0]);) { finish(w, 1); (comeback.up ||= []).push(X.building(w.id)?.name); }
  if (away < 30 * MIN || !R.hasBase()) return; const T = R.town(), got = {}; for (const s of R.mine()) { const p = pile(s[0]); if (p?.n) got[p.k] = (got[p.k] || 0) + p.n; } let raid = '';
  if (away > 3 * HOUR && S.day > 3 && Date.now() > d.shield && random() < .7) raid = attacked(T); const up = comeback.up || []; comeback.up = null;
  ui.dialog('С возвращением', `Тебя не было ${clock(away)}.${up.length ? `\nПостроено: ${up.join(', ')}.` : ''}${Object.keys(got).length ? `\nЗдания заработали: ${lootText(got)}.` : ''}${raid ? '\n\n' + raid : ''}`, [['Собрать всё', collectAll], ['Позже']], 'road');
}
/** Набег без хозяина: сила против обороны. Уносят до 15% склада и не больше 60 каждого, потом сутки покоя и реванш */
export function attacked(T, power = (8 + S.day * 1.4 + R.mine().length * 2) * (.7 + random() * .6)) {
  const n = pick(D.BANDS), k = T.def / power; d.shield = Date.now() + 12 * HOUR; if (k >= 1) { const L = { tokens: 6 + round(power / 2), scrap: 4 + round(power / 4) }; give(L); d.cups += 4; S.morale = min(100, S.morale + 5); note(`Набег «${n}» отбит`); return `«${n}» напали и отступили: оборона ${T.def} против ${round(power)}. Трофеи: ${lootText(L)}, слава +4.`; }
  const L = {}; for (const q of ['wood', 'stone', 'scrap', 'can', 'tokens', 'cloth']) { const m = min(60, floor((S.stock[q] || 0) * .15 * (1 - k * .5))); if (m > 0) { L[q] = m; S.stock[q] -= m; } } for (const s of R.mine()) S.b[s[0]].c = max(25, S.b[s[0]].c - 12); if (Object.keys(L).length) { const c = camp(2, { n, rev: 1, loot: Object.fromEntries(Object.entries(L).map(([q, m]) => [q, ceil(m * 1.25)])) }); if (c) d.camps.unshift(c); } note(`Набег «${n}»: унесли ${lootText(L) || 'пустые ящики'}`); X.sync();
  return `«${n}» прорвались: оборона ${T.def} против ${round(power)}. Унесли: ${lootText(L) || 'ничего, склад был пуст'}. Их лагерь отмечен на карте, добычу можно вернуть с лихвой. Щит на 12 часов.`;
}

// ---------- ход ----------
export function enter() { S = R.S; d = S.d.dl ||= {}; const F = fresh(); for (const k in F) d[k] ??= F[k]; if (fight) retreat(); newDay(); comeback(); scaffold(); }
export function step(dt) {
  if (!d) return; const h = X.hero; if (fight && !fight.open) { const f = fight, c = f.c, q = hypot(c.x - h.x, c.z - h.z), left = f.L.filter(m => X.men.includes(m)).length; if (!f.won) { f.t += dt; f.low = min(f.low, S.h.hp / R.maxHp()); ui.boss([`«${c.n}»: ${left} из ${f.L.length} · ${floor(f.t)} с`, left / f.L.length]); if (!left) { f.won = 1; f.stars = 1 + (f.t < best(c)) + (f.low > .5); ui.boss(null); X.snd('good'); ui.msg('Лагерь зачищен, забирай добычу у костра', 'good'); } } if (random() < dt * 20 && q < 45) X.fire(c.x, W.heightAt(c.x, c.z + 1.6) + .3, c.z + 1.6, dt * 4); if (q > 95) { if (!f.won) ui.msg('Ты отступил: лагерь снова готов к бою', 'bad'); retreat(); } }
  if (!fight) for (const c of d.camps) if (!c.st && hypot(c.x - h.x, c.z - h.z) < 34 && !h.ride) { assault(c); break; }
  if ((sec += dt) < 1) return; sec = 0; d.last = Date.now(); for (const w of [...d.works]) if (w.end <= Date.now()) finish(w); pump(); if (d.key !== today() && !fight) newDay(); stages();
  for (const w of d.works) { const b = X.building(w.id); if (b && hypot(b.x - h.x, b.z - h.z) < 40) { const p = b.toWorld((random() - .5) * b.m.w, b.m.d / 2 + .6, {}); for (let i = 0; i < 3; i++) X.puff(p.x, b.y + random() * b.m.h, p.z, { life: 1.6, size: .3, grow: .8, spread: .5, vy: .3, a: .22, col: [.75, .68, .58] }); } } badge();
}
export const ready = () => !d ? 0 : (d.chest !== d.key) + d.jobs.filter(j => !j.got && progress(j) >= j.n).length;
function badge() { const n = ready(), w = [...d.works].sort((a, b) => a.end - b.end)[0], e = $('today'); e.classList.toggle('on', !!n); e.querySelector('mark').hidden = !n; e.querySelector('mark').textContent = n; e.querySelector('span').textContent = w ? `Стройка ${clock(w.end - Date.now())}` : d.camps.some(c => c.rev && !c.st) ? 'Реванш ждёт' : 'Сегодня'; }
/** Пузыри над домами: накопленное и таймеры. Рисуются поверх мира, не больше десяти */
let own = [], ownN = 0; export function bubbles(show) {
  const box = $("bubs"), zk = X.W?.uiZoom.v || 1; let n = 0; if (d && show && ownN-- <= 0) { ownN = 20; own = R.mine(); } if (d && show) for (const s of own) { const b = X.building(s[0]); if (!b || hypot(b.x - X.hero.x, b.z - X.hero.z) > 48) continue; const w = work(s[0]), p = w ? null : pile(s[0]); if (!w && (!p || p.n < max(3, p.cap * .06))) continue; const q = X.toScreen(b.x, b.y + b.m.h + (b.lift || 0) + 2.4, b.z); if (q[2] > 1 || q[0] < 150 || q[0] > innerWidth - 150 || q[1] < 64 || q[1] > innerHeight - 70) continue; if (n > 9) break;
    const e = bubs[n] ||= box.appendChild(document.createElement('button')), k = w ? 'w' + clock(w.end - Date.now()) : p.k + p.n; n++; e.hidden = false; e.dataset.id = s[0]; e.dataset.k = w ? 'w' : 'p'; e.style.transform = `translate(${q[0] / zk | 0}px,${q[1] / zk | 0}px) translate(-50%,-100%)`; if (e.dataset.h !== k) { e.dataset.h = k; e.className = w ? 'bw' : p.n >= p.cap ? 'full' : ''; e.setAttribute('aria-label', w ? 'Стройка' : 'Собрать: ' + D.ITEMS[p.k].n); e.innerHTML = w ? `<i style="--p:${(Date.now() - w.t0) / (w.end - w.t0)}"></i><b>${clock(w.end - Date.now())}</b>` : `${ui.img(p.k)}<b>${p.n}</b>`; } }
  for (; n < bubs.length; n++) bubs[n].hidden = true;
}

// ---------- окно «Сегодня» ----------
export function page(arg) {
  const t = arg || 'Награды', { btn, img, esc } = ui, seg = `<div class="seg2" role="tablist">${['Награды', 'Налёты'].map(n => `<button role="tab" class="${n === t ? 'on' : ''}" data-a="open:daily:${n}">${n}</button>`).join('')}</div>`, L = league(); let h = '';
  if (t === 'Награды') { const day = d.streak % 7, open = d.chest === d.key, cur = open ? (day + 6) % 7 : day;
    h = `<div class="week">${Q.week.map((q, i) => { const s = scale(q), [k, n] = Object.entries(s)[0]; return `<div class="${i < cur || i === cur && open ? 'got' : i === cur ? 'now' : ''}${i === 6 ? ' big' : ''}"><span>День ${i + 1}</span>${img(k)}<b>${n}</b>${Object.keys(s).length > 1 ? `<em>и ещё ${Object.keys(s).length - 1}</em>` : ''}</div>`; }).join('')}</div>${btn('dl-chest', open ? 'Следующий сундук завтра' : 'Открыть сундук', 'pri wide', open)}<h3>Задания дня</h3><div class="list">${d.jobs.map((j, i) => { const n = progress(j), ok = n >= j.n; return `<div class="row job"><div><b>${Q.jobs[j.k][0]}</b><i class="bar"><u style="transform:scaleX(${n / j.n})"></u></i><p>${n} из ${j.n}. Награда: ${lootText(scale(Q.jobs[j.k][2]))}</p></div>${btn('dl-job:' + i, j.got ? 'Получено' : 'Забрать', ok && !j.got ? 'pri' : '', j.got || !ok)}</div>`; }).join('')}</div><p class="note">За все три задания — премия: ${lootText(scale(Q.bonus))}.</p>`; }
  if (t === 'Налёты') h = `<div class="nums">${ui.stat(d.cups, 'слава')}${ui.stat(L.n, L.next ? `до лиги «${L.next[1]}» ${L.next[0] - d.cups}` : 'высшая лига')}${ui.stat(d.shield > Date.now() ? clock(d.shield - Date.now()) : 'нет', 'щит от набегов')}${ui.stat(R.town().def, 'оборона')}</div><div class="list">${d.camps.map(c => `<div class="row job ${c.rev ? 'rev' : ''}"><div><b>${c.rev ? 'Реванш: ' : ''}${c.n}, уровень ${c.lv}</b><p>${c.st ? `Взят: ${'★'.repeat(c.st)}${'☆'.repeat(3 - c.st)}` : `Врагов ${men(c)}, ${round(hypot(c.x - X.hero.x, c.z - X.hero.z))} м. Добыча: ${lootText(c.loot)}`}</p></div>${c.st ? '' : btn('dl-go:' + c.id, 'Идти', 'pri')}</div>`).join('')}</div><p class="note">Звёзды: за победу, за скорость и за здоровье выше половины. Новые лагеря появляются каждый день.</p>${d.log.length ? `<h3>Журнал</h3><div class="log">${d.log.map(([t, s]) => `<p><i>${clock(Date.now() - t)} назад</i> ${esc(s)}</p>`).join('')}</div>` : ''}`;
  return ['Сегодня', `Лига «${L.n}», дней подряд: ${d.streak}`, seg + h];
}
export const acts = { 'dl-chest': chest, 'dl-job': i => claim(+i), 'dl-all': collectAll, 'dl-go': go };

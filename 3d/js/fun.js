// Хитрая стройка и досуг: чертежи, соседство, субботник, фанерный дом, батут, кран; баня, футбол, караоке, тараканы, топоры, танцпол, качели.
// Состояние в S.d.fun, тексты и числа в data.js. main.js зовёт enter, step, cand, dawn, dance; place.js берёт чертёж из S.d.fun.bp
import * as Flesh from './flesh.js';
import * as THREE from 'three';
import * as W from './world.js';
import * as D from './data.js';
import * as R from './game.js';
import * as Estate from './estate.js';
import * as C from './city.js';
import * as ui from './ui.js';
import * as Season from './season.js';
import { KIT, part, mat } from './gfx.js';

const { hypot, sin, cos, min, max, abs, floor, round, random, PI, atan2 } = Math, dist = (a, b) => hypot(a.x - b.x, a.z - b.z), pick = L => L[random() * L.length | 0], $ = id => document.getElementById(id);
let X, d; export const init = ctx => { X = ctx; };
const now = () => R.S.day * 24 + R.S.t, mood = n => { R.S.morale = max(0, min(100, R.S.morale + n)); }, key = o => `${o.p.id}:${o.x | 0}:${o.z | 0}`, free = o => (d.use[key(o)] || 0) <= now(), used = (o, h) => { d.use[key(o)] = now() + h; }, mates = r => X.men.filter(m => m.folk && dist(m, X.hero) < r);
export { used, mates };
export const near = (id, x, z, r) => X.placed.some(o => o.p.id === id && hypot(o.x - x, o.z - z) < r);

// ---------- соседство ----------
const together = c => { const L = X.placed.filter(o => c.of.includes(o.p.id)); return L.some(a => a.p.id === c.of[0] && c.of.every(id => L.some(o => o.p.id === id && dist(o, a) < 10))); };
export const combos = () => D.COMBOS.filter(together);
/** Новое сочетание открывается один раз, польза идёт каждый день, пока постройки стоят рядом */
function discover() { for (const c of combos()) if (!d.co.includes(c.n)) { d.co.push(c.n); R.xp(60); mood(3); ui.banner(['Соседство', c.n, c.t, '#5fd0c5']); X.snd('good'); return; } }
const gain = c => [c.mor ? `настроение ${c.mor > 0 ? '+' : ''}${c.mor}` : '', c.know ? `знания +${c.know}` : '', c.stock ? R.costText(c.stock) : ''].filter(Boolean).join(', ') + ' в день';

// ---------- чертежи ----------
export const MAXBP = 6;
/** Запомнить свои постройки в 11 м от героя: форма, поворот и цвет. Флаги и указатели районов не копируются */
export function capture() {
  const h = X.hero, L = X.placed.filter(o => dist(o, h) < 11 && !/^(flag|ward_)/.test(o.p.id) && D.BUILD[o.p.id]).slice(0, 40); if (L.length < 2) return ui.msg('Встань посреди построек: в 11 метрах должно быть хотя бы две', 'bad'); if (d.bp.length >= MAXBP) return ui.msg(`Папка полна: чертежей не больше ${MAXBP}`, 'bad');
  const f = v => +v.toFixed(2); d.bp.push({ n: combos().find(c => c.of.every(id => L.some(o => o.p.id === id)))?.n || `Двор №${++d.bn}`, L: L.map(o => [o.p.id, f(o.x - h.x), f(o.z - h.z), f(o.p.a), o.p.tint || 0]) }); X.snd('good'); ui.msg(`Чертёж сохранён, построек: ${L.length}`, 'good'); ui.refresh();
}
export const cost = b => { const c = {}; for (const [id] of b.L) for (const [k, n] of Object.entries(R.buildCost(id))) c[k] = (c[k] || 0) + n; return c; };

// ---------- субботник ----------
export const canSub = () => R.S.d.town && now() >= d.sub && R.S.folk.length > 1;
export function subbotnik() {
  const S = R.S; if (!S.d.town) return ui.msg('Сначала нужен посёлок', 'bad'); if (S.folk.length < 2) return ui.msg('Выходить некому: нужны хотя бы двое жителей', 'bad'); if (now() < d.sub) return ui.msg(`Люди ещё злятся за прошлый. Дней до следующего: ${Math.ceil((d.sub - now()) / 24)}`, 'bad');
  ui.close(); d.sub = now() + 24 * 7; let n = 0; for (const p of S.put) { const B = D.BUILD[p.id]; if (B && p.hp < Estate.hpOf(p)) { p.hp = Estate.hpOf(p); n++; } } for (const s of Object.values(S.b)) if (s.o === 'me' && s.c < 100) { s.c = 100; n++; } const h = X.hero, L = mates(200); L.forEach((m, i) => { m.fest = { x: h.x + sin(i * 2.4) * 4, z: h.z + cos(i * 2.4) * 4, t: 25, clip: 'Work' }; });
  mood(-2); R.train('leader', 8); X.sync(); X.snd('horn', .3); C.log(`Субботник: починено ${n}`); ui.banner(['Все на улицу', 'Субботник', n ? `Починено и покрашено: ${n}` : 'Чинить нечего. Красили траву', '#84a857']); [2, 7, 13].forEach(t => X.after(t, () => { const m = pick(L.filter(m => X.men.includes(m))); if (m) X.float(m.x, X.floorY(m.x, m.z) + 2.2, m.z, pick(['А почему в субботу?', 'Я вообще бухгалтер', 'Лопата одна на троих', 'Перекур!', 'За мир! За труд! За что?']), '#ffd98a', 3); }));
}
/** Житель на сборе: идёт к месту и пляшет или работает. true — обычные дела подождут */
export function dance(m, dt) { const f = m.fest; if ((f.t -= dt) < 0 || X.foes.some(e => dist(e, m) < 7)) { m.fest = null; return false; } if (dist(m, f) > .9) { X.walk(m, f.x, f.z, 2.6, dt); m.A.move('Walk', 1.5); } else m.A.move(f.clip, 1, .3); return true; }

// ---------- окно ловкости ----------
let game = null; export const playing = () => game || race || ball;
/** Бегунок и зона. n — раундов, speed — скорость, text(i) — подпись, hit(q, i) — q от 0 (мимо) до 1 (центр), end(сумма, попаданий) */
export function mini(o) { game = { ...o, i: 0, p: 0, v: 1, sum: 0, ok: 0, w: o.w || .24, wait: .6 }; zone(); const e = $('skill'); e.hidden = false; e.innerHTML = `<p></p><div class="mt"><i></i><b></b></div><button class="btn pri">${o.btn}</button>`; e.querySelector('button').onpointerdown = q => { q.preventDefault(); tap(); }; e.querySelector('p').textContent = o.text(0); draw(); }
const zone = () => { game.c = .2 + random() * .6; }, draw = () => { const e = $('skill'), g = game, z = e.querySelector('.mt i'); z.style.left = (g.c - g.w / 2) * 100 + '%'; z.style.width = g.w * 100 + '%'; e.querySelector('.mt b').style.left = g.p * 100 + '%'; };
export function tap() { const g = game; if (!g || g.wait > 0) return; const q = max(0, 1 - abs(g.p - g.c) / (g.w / 2)); g.sum += q; if (q > 0) g.ok++; g.hit?.(q, g.i); g.wait = .45; g.i++; }
export function quit() { game = null; race = null; const e = $('skill'); if (e) e.hidden = true; }
function miniStep(dt) {
  const g = game; if (!g) return; const h = X.hero; if (R.S.h.hp <= 0 || h.car || X.foes.some(e => e.seen > 0 && dist(e, h) < 5)) { quit(); return ui.msg('Не до игр!', 'bad'); } h.busy = max(h.busy, .2);
  if (g.wait > 0) { if ((g.wait -= dt) <= 0) { if (g.i >= g.n) { quit(); return g.end(g.sum, g.ok); } zone(); $('skill').querySelector('p').textContent = g.text(g.i); g.left = g.time || 6; } } else { g.p += g.v * dt * g.speed; if (g.p > 1) { g.p = 1; g.v = -1; } if (g.p < 0) { g.p = 0; g.v = 1; } if ((g.left = (g.left ?? 6) - dt) < 0) { g.p = g.c > .5 ? 0 : 1; tap(); } } draw();
}

// ---------- тараканьи бега ----------
let race = null;
function bets(o) { ui.dialog('Тараканий ипподром', '«Делайте ставки, господа! Спортсмены накормлены, судья подкуплен. Ставка 10 жетонов».', [...D.ROACHES.map((r, i) => [`${r.n} ×${r.k}, ${r.t}`, () => dope(o, i), '']), ['Не сегодня']]); }
function dope(o, i) { const go = k => { if (!R.pay({ tokens: 10 })) return ui.msg('В долг тараканы не бегают: нужно 10 жетонов', 'bad'); if (k && !R.pay({ herb: 1 })) { R.add('tokens', 10); return ui.msg('Для допинга нужна трава', 'bad'); } start(o, i, k); }; ui.dialog(D.ROACHES[i].n, 'Таракан смотрит на тебя с надеждой. Или это блик.', [['Бежать честно', () => go(0), 'pri'], ['Капнуть отвара (1 трава)', () => go(1)], ['Передумал']]); }
export function start(o, i, k) { const boom = k && random() < .25; race = { i, t: 0, over: 0, L: D.ROACHES.map((r, j) => ({ p: 0, v: r.v * (1 - r.w / 2 + random() * r.w) * (k && i === j ? boom ? .5 : 1.25 : 1), s: random() * 9 })), boom }; const e = $('skill'); e.hidden = false; e.innerHTML = '<p>Побежали!</p>' + D.ROACHES.map((r, j) => `<div class="rc ${j === i ? 'my' : ''}"><i style="background:${r.c}"></i><span>${r.n}</span></div>`).join(''); }
function raceStep(dt) {
  const r = race; if (!r) return; X.hero.busy = max(X.hero.busy, .2); r.t += dt; const E = $('skill').querySelectorAll('.rc i'); if (r.over) { if ((r.over -= dt) <= 0) finish(); return; }
  r.L.forEach((q, j) => { q.p = min(1, q.p + dt * q.v * .17 * max(.05, 1 + sin(r.t * 2.3 + q.s) * .9)); E[j].style.left = q.p * 92 + '%'; }); if (random() < dt * 5) X.snd('ui', .5); const w = r.L.findIndex(q => q.p >= 1); if (w >= 0) { r.win = w; r.over = 1; $('skill').querySelector('p').textContent = `Финиш! ${D.ROACHES[w].n}`; X.snd('good'); }
}
function finish() { const r = race, q = D.ROACHES[r.i], won = r.win === r.i; quit(); if (won) { const n = R.purse(10 * q.k); R.xp(20); mood(1); ui.dialog('Победа!', `${q.n} пришёл первым и сразу ушёл под плинтус, не дождавшись медали. Выигрыш: ${n} жетонов.`); } else ui.dialog('Проиграл', r.boom ? `${q.n} выпил отвар, понял смысл жизни и сел думать. Допинг работает не на всех.` : `${q.n} бежал красиво, но не туда. «Спорт есть спорт», — говорит судья, пересчитывая твои жетоны.`); }

// ---------- футбол ----------
let ball = null; export const match = () => ball;
export function kickoff(o) {
  const a = o.p.a, at = r => ({ x: o.x + sin(a) * r, z: o.z + cos(a) * r }), b = at(7), k = at(.7), f = pick(R.S.folk); endMatch(); const m = part('ball', mat('held')); X.scene.add(m);
  const kp = X.man({ model: f?.m || 'hero_m', look: f?.look || {}, ...k, f: 'free', n: f?.n || 'Вратарь', stay: 1, safe: 1 }); kp.a = a; ball = { o, m, ...b, y: 0, vx: 0, vz: 0, vy: 0, kp, n: 0, miss: 0, t: 75, r: 0 }; ui.msg('75 секунд. Толкай мяч ногами, бей кнопкой «Удар по мячу»', 'good'); X.snd('horn', .2);
}
export function shoot(k = 1) { const b = ball, h = X.hero; if (!b) return; const q = dist(b, h); if (q > 1.7) return; const p = toGoal(b), a = atan2(b.x - h.x, b.z - h.z); const v = 15 * k; b.vx = sin(a) * v; b.vz = cos(a) * v; b.vy = 2 + random() * 1.6; b.shot = p.v > 0; h.A.do('Dash'); X.snd('hit', .7); }
/** Положение относительно ворот: u вдоль перекладины, v от линии в поле */
const toGoal = q => { const o = ball.o, a = o.p.a, x = q.x - o.x, z = q.z - o.z; return { u: x * cos(a) - z * sin(a), v: x * sin(a) + z * cos(a) }; };
function reset() { const b = ball, a = b.o.p.a, u = random() * 6 - 3; b.x = b.o.x + sin(a) * 7 + cos(a) * u; b.z = b.o.z + cos(a) * 7 - sin(a) * u; b.y = b.vx = b.vz = b.vy = 0; b.wait = 0; }
export function endMatch() { const b = ball; ball = null; if (!b) return; b.m.removeFromParent(); if (X.men.includes(b.kp)) X.drop(b.kp); if (b.n) { mood(min(5, b.n)); R.xp(b.n * 8); R.train('vitality', b.n * 3); } d.goals = max(d.goals || 0, b.n); ui.banner(['Матч окончен', `Голов: ${b.n}`, b.n > d.goals - 1 && b.n ? 'Рекорд посёлка. Вратарь просит политического убежища' : `Рекорд: ${d.goals}`, '#7bd06a']); }
function ballStep(dt) {
  const b = ball; if (!b) return; const h = X.hero; if ((b.t -= dt) < 0 || h.car || R.S.h.hp <= 0 || dist(h, b.o) > 32 || !X.placed.includes(b.o)) return endMatch();
  const q = dist(b, h); if (q < .62 && b.y < .5) { const a = atan2(b.x - h.x, b.z - h.z); b.vx = sin(a) * 5.4; b.vz = cos(a) * 5.4; } for (const e of [...X.foes]) if (dist(e, b) < .7 && b.y < 1.6) { const v = hypot(b.vx, b.vz); if (v > 6) { X.hitFoe2(e, 22); e.slow = 1; X.float(e.x, X.floorY(e.x, e.z) + 2.2, e.z, 'В ТАБЛО!', '#ffd98a', 1.5); } b.vx *= -.5; b.vz *= -.5; b.x += b.vx * .05; b.z += b.vz * .05; }
  const v0 = toGoal(b).v; b.x += b.vx * dt; b.z += b.vz * dt; b.vy -= 11 * dt; b.y += b.vy * dt; if (b.y < 0) { b.y = 0; b.vy = abs(b.vy) > 1.2 ? -b.vy * .5 : 0; } const f = Math.exp(-dt * (b.y > .05 ? .25 : 1.3)); b.vx *= f; b.vz *= f; const c = { x: b.x, z: b.z }; W.collide(c, .16); if (hypot(c.x - b.x, c.z - b.z) > .01) { const nx = c.x - b.x, nz = c.z - b.z, L = hypot(nx, nz), s = (b.vx * nx + b.vz * nz) / L; if (s < 0) { b.vx -= 1.6 * s * nx / L; b.vz -= 1.6 * s * nz / L; } b.x = c.x; b.z = c.z; }
  const g = toGoal(b), k = b.kp, kg = toGoal(k); if (X.men.includes(k)) { const want = max(-1.7, min(1.7, g.u * .8)), st = max(-2.1 * dt, min(2.1 * dt, want - kg.u)), a = b.o.p.a; k.x += cos(a) * st; k.z -= sin(a) * st; k.a = atan2(b.x - k.x, b.z - k.z); if (dist(k, b) < .55 && b.y < 1.8 && !b.wait) { const v = max(5, hypot(b.vx, b.vz) * .55); b.vx = sin(a) * v + cos(a) * (random() * 6 - 3); b.vz = cos(a) * v - sin(a) * (random() * 6 - 3); X.snd('hit', .5); if (k.A.lock <= 0) k.A.do('Hit'); X.float(k.x, X.floorY(k.x, k.z) + 2.2, k.z, pick(['Моё!', 'Не сегодня', 'Ай, пальцы', 'Учись, салага']), '#cfe8f4', 1.5); } }
  if (b.wait) { if ((b.wait -= dt) <= 0) reset(); } else if (v0 > 0 && g.v <= 0 && abs(g.u) < 2.15 && b.y < 2) { b.n++; b.wait = 1.6; b.vx *= .15; b.vz *= .15; X.snd('good'); ui.msg(pick(['ГО-О-ОЛ!', 'Гол! Вратарь смотрит на солнце', 'Гол! Соседи проснулись', 'В девятку! Или рядом']) + ` Счёт: ${b.n}`, 'good'); } else if (dist(b, b.o) > 19 || W.inLake(b.x, b.z)) { ui.msg('Аут. Мяч принесли', ''); reset(); }
  b.r += hypot(b.vx, b.vz) * dt / .16; b.m.position.set(b.x, X.floorY(b.x, b.z) + b.y + .16, b.z); b.m.children?.forEach?.(() => 0); b.m.rotation.set(0, atan2(b.vx, b.vz), 0); b.m.rotateX(b.r);
}

// ---------- качели, танцпол, баня ----------
let ride = null, party = null; const seats = new Map(), COL = [[1, .3, .45], [.3, .75, 1], [1, .85, .3], [.5, 1, .5], [.75, .45, 1]];
function swingStep(dt, t) {
  for (const o of X.placed) if (o.p.id === 'swings') { let s = seats.get(o); if (!s) seats.set(o, s = [-.85, .85].map(x => { const m = part('swing_seat', mat('prop')); m.position.set(x, 2.45, 0); o.mesh.add(m); return m; })); s[1].rotation.x = sin(t * 1.1 + o.x) * .1; s[0].rotation.x = ride?.o === o ? ride.w : sin(t * .9 + o.z) * .07; } for (const [o] of seats) if (!X.placed.includes(o)) seats.delete(o);
  if (!ride) return; const h = X.hero, r = ride, o = r.o; r.t += dt; const A = min(.85, r.t * .13) * (r.t > 9 ? max(0, 1 - (r.t - 9) / 2.5) : 1); r.w = sin(r.t * 2.2) * A; const back = -sin(r.w) * 1.95, c = o.p.a; h.x = o.x - cos(c) * .85 + sin(c) * back; h.z = o.z + sin(c) * .85 + cos(c) * back; h.a = c; h.hy = .45 + (1 - cos(r.w)) * 1.95; h.busy = max(h.busy, .2); h.A.move('Idle');
  if (r.t > 11.4 || R.S.h.hp <= 0 || X.foes.some(e => dist(e, h) < 4)) { const ok = r.t > 11; ride = null; h.hy = 0; h.x = o.x + sin(c) * 1.8 - cos(c) * .85; h.z = o.z + cos(c) * 1.8 + sin(c) * .85; if (ok) { mood(2); R.S.h.st = 100; ui.msg(pick(['Полегчало. Немного тошнит, но это от жизни', 'На секунду показалось, что тебе восемь и мама зовёт ужинать', 'Скрип, скрип. Мир подождёт']), 'good'); } }
}
export function disco(o) { party = { o, t: 40, b: 0 }; used(o, 24); mates(120).slice(0, 14).forEach((m, i) => { const a = i * 2.4, r = .8 + (i % 3) * .7; m.fest = { x: o.x + sin(a) * r, z: o.z + cos(a) * r, t: 42, clip: 'Dance' }; }); ui.banner(['Танцы', 'Дискотека', 'Белый танец. Дамы приглашают, мертвецы завидуют', '#c070ff']); }
function partyStep(dt) {
  const p = party; if (!p) return; const o = p.o, h = X.hero, y = X.floorY(o.x, o.z); if (!X.placed.includes(o)) { party = null; return; } if ((p.b -= dt) < 0) { p.b = .47; p.n = (p.n || 0) + 1; if (dist(o, h) < 45) { X.snd(p.n % 2 ? 'hit' : 'swing', .35); if (p.n % 8 === 0) X.snd('tune', .4); } const c = COL[p.n % 5]; for (let i = 0; i < 9; i++) { const a = random() * 6.28, r = random() * 2.6; X.puff(o.x + sin(a) * r, y + .2, o.z + cos(a) * r, { life: 1, size: .3, grow: .3, vy: 2.2, a: .55, col: c }); } if (p.n % 4 === 0) X.flash(o.x, y + 3, o.z); }
  h.noise = max(h.noise, dist(o, h) < 25 ? 26 : 0); if (dist(o, h) < 3 && h.busy <= 0) h.mood = 'Dance'; if ((p.t -= dt) < 0) { party = null; const n = mates(60).length; mood(4 + min(6, n / 2)); R.xp(30 + n * 4); for (const m of mates(60)) m.folk.fr = min(100, (m.folk.fr || 0) + 4); ui.msg(`Дискотека кончилась. Танцевали: ${n}. Кто-то потерял ботинок, кто-то достоинство`, 'good'); if (random() < .5) { const q = X.free(o.x, o.z, 24); if (q) { for (let i = 0; i < 3; i++) { const e = X.spawn(q.x + i, q.z, i % 2 ? 'zombie_f' : 'zombie_m'); e.seen = 8; } ui.msg('На музыку пришли те, кого не звали', 'bad'); } } }
}
function steam(o) {
  if (!R.haul({ wood: 4 })) return ui.msg('Для бани нужно 4 дерева', 'bad'); used(o, 24); const h = X.hero, S = R.S; X.busy(2.6, 'Gather', o.x, o.z); X.snd('drip'); for (let i = 0; i < 40; i++) X.after(random() * 2.5, () => X.puff(o.x + random() * 3 - 1.5, X.floorY(o.x, o.z) + .6 + random() * 2, o.z + random() * 3 - 1.5, { life: 2.2, size: .7, grow: 1.4, vy: .8, spread: 1, a: .3, col: [.95, .97, 1] }));
  X.after(2.6, () => { S.h.hp = R.maxHp(); S.h.st = 100; S.d.inf = max(0, S.d.inf - 12); Flesh.shave(); mood(2); if (S.d.yd) S.d.yd.wet = 0; const q = pick(D.BANYA), snow = Season.snow() > .5; if (q[2]) R.give(Object.entries(q[2])); ui.dialog(q[0], `${q[1]}\n\nЗдоровье полное, зараза −12%.`, snow ? [['В СУГРОБ!', () => { h.A.do('Dash', { full: true }); X.snd('scream', .5); h.noise = 25; S.d.inf = max(0, S.d.inf - 5); mood(2); for (let i = 0; i < 26; i++) X.puff(h.x, X.floorY(h.x, h.z) + .4, h.z, { life: 1.2, size: .3, vy: 3, spread: 5, g: 7, a: .9, col: [1, 1, 1] }); ui.msg('Мат слышали даже мёртвые. Зараза ещё −5%', 'good'); }, 'pri'], ['Я не дурак']] : [['С лёгким паром']]); });
}
function sing(o) {
  ui.dialog('Караоке', 'Микрофон фонит, зал ждёт, Паша уже закрыл уши.', [...D.SONGS.map(s => [`${s.n}${s.v > 1.5 ? ', для смелых' : ''}`, () => { used(o, 20); const h = X.hero; h.x = o.x + sin(o.p.a) * 2.6; h.z = o.z + cos(o.p.a) * 2.6; mates(80).slice(0, 10).forEach((m, i) => { m.fest = { x: o.x + sin(o.p.a) * (4.6 + (i / 5 | 0) * 1.2) + cos(o.p.a) * (i % 5 - 2) * 1.1, z: o.z + cos(o.p.a) * (4.6 + (i / 5 | 0) * 1.2) - sin(o.p.a) * (i % 5 - 2) * 1.1, t: 40, clip: 'Idle' }; });
    mini({ n: s.L.length, speed: s.v, w: .26, time: 4, btn: 'Петь', text: i => s.L[i], hit: (q, i) => { h.noise = 22; h.A.do(q > 0 ? 'Talk' : 'No'); X.snd(q > 0 ? 'good' : 'bad'); X.float(h.x, X.floorY(h.x, h.z) + 2.2, h.z, q > .7 ? '♪♫♪' : q > 0 ? '♪' : 'мимо нот', q > 0 ? '#ffd98a' : '#ff8a5a', 1.2); }, end: (sum, ok) => {
      const n = s.L.length; for (const m of mates(40)) m.fest = null; R.train('leader', ok * 2); if (ok >= n * .75) { const k = round(6 + sum * 2 * s.v); mood(5); R.give([['tokens', k]]); ui.dialog('Овации', `Зал встал. Некоторые, правда, чтобы уйти. Собрали в шапку: ${k} жетонов.`); } else if (ok >= n * .4) { mood(2); ui.dialog('Неплохо', 'Хлопали вежливо, как дальнему родственнику.'); } else { mood(-1); ui.dialog('Провал', 'Последняя нота ещё висит в воздухе. На неё кто-то идёт.'); for (let i = 0; i < 3; i++) { const p = X.free(h.x, h.z, 18); if (p) X.spawn(p.x, p.z, pick(['zombie_m', 'zombie_f'])).seen = 9; } } } }); }, '']), ['Пощадить людей']]);
}
function axes(o) {
  if (!R.pay({ tokens: 6 })) return ui.msg('Три броска стоят 6 жетонов', 'bad'); const h = X.hero, a = o.p.a; h.x = o.x + sin(a) * 3.3; h.z = o.z + cos(a) * 3.3; let win = 0;
  mini({ n: 3, speed: 1.5, w: .3, btn: 'Бросок', text: i => ['Первый топор. Не дыши', 'Второй. Сзади кто-то сопит', 'Третий. На этот смотрят все'][i], hit: q => { h.a = a + PI; h.A.do('Swing', { full: true }); X.snd('swing'); const m = part('w_axe', mat('held')), x0 = h.x, z0 = h.z, y = X.floorY(o.x, o.z), T = { x: o.x + sin(a) * .2 + (1 - q) * (random() - .5), z: o.z + cos(a) * .2 }; X.scene.add(m); fly.push({ m, t: 0, x0, z0, ...T, y0: y + 1.5, y1: y + 1.3 + (q ? 0 : .9), q }); win += q > .75 ? 12 : q > .35 ? 6 : q > 0 ? 2 : 0; },
    end: () => { R.train('melee', 10); if (win) R.give([['tokens', win]]); ui.msg(win >= 30 ? 'Трижды в яблочко! Мишень попросила перевод' : win ? `Выигрыш: ${win} жетонов` : 'Все три в лес. Лес обиделся', win > 6 ? 'good' : ''); } });
}
const fly = []; function flyStep(dt) { for (const f of [...fly]) { f.t += dt; const k = min(1, f.t / .32); f.m.position.set(f.x0 + (f.x - f.x0) * k, f.y0 + (f.y1 - f.y0) * k + sin(k * PI) * .35, f.z0 + (f.z - f.z0) * k); if (k < 1) f.m.rotation.x += dt * 24; else if (!f.d) { f.d = 1; X.snd(f.q ? 'chop' : 'swing'); } if (f.t > 2.2) { f.m.removeFromParent(); fly.splice(fly.indexOf(f), 1); } } }

export const extend = o => Object.assign(USE, o);
const wait = o => { const n = Math.ceil(d.use[key(o)] - now()); ui.msg(`Уже было. Приходи через ${n} ч`, ''); }, USE = {
  banya: ['Париться', steam], goal: ['Играть в футбол', kickoff], stage: ['Петь', sing], roach: ['Тараканьи бега', bets], axes: ['Метать топоры', axes], swings: ['Качаться', o => { ride = { o, t: 0, w: 0 }; }],
  disco: ['Дискотека', o => R.S.t >= 18 || R.S.t < 4 ? disco(o) : ui.msg('Днём на танцполе сохнет бельё. Приходи после шести', '')],
};
export function cand(c, f) {
  if (!d) return; const h = X.hero; if (h.car || h.ride || game || race || ride) return; if (ball) { if (dist(ball, h) < 1.7) c(-9, { t: 'Удар по мячу', x: ball.x, z: ball.z, do: () => shoot() }); else if (dist(ball.o, h) < 3) c(2, { t: 'Закончить матч', x: ball.o.x, z: ball.o.z, do: endMatch }); return; }
  for (const o of X.placed) { const u = USE[o.p.id]; if (u && abs(o.x - f.x) < 9 && dist(o, f) < o.half + 1.6) c(dist(o, f) - o.half + .4, { t: u[0], x: o.x, z: o.z, do: () => free(o) ? u[1](o) : wait(o) }); }
}

// ---------- батут и фанерный дом ----------
function traps() {
  const T = X.placed.filter(o => o.p.id === 'tramp'), F = X.placed.filter(o => o.p.id === 'facade'), h = X.hero;
  for (const o of T) { o.cd = (o.cd || 0) - .1; if (o.cd > 0) continue; const e = X.foes.find(e => !e.hop && !e.boss && dist(e, o) < 1.1); if (e) { o.cd = 1.2; const a = atan2(e.x - h.x, e.z - h.z) + random() - .5; let r = 9; while (r > 2 && (!W.isFree(e.x + sin(a) * r, e.z + cos(a) * r, .3) || W.buildingAt(e.x + sin(a) * r, e.z + cos(a) * r))) r -= 1; e.hop = { t: 0, x0: e.x, z0: e.z, x: e.x + sin(a) * r, z: e.z + cos(a) * r, h: 5 }; X.snd('swing'); X.float(o.x, o.y + 2.4, o.z, pick(['БОИНГ', 'ОПА', 'Полетел!', 'Пока-пока']), '#8ad0ff', 1.3); X.after(1.1, () => { if (e.hp > 0) X.hitFoe2(e, 45); }); X.hitPlaced(o, 3); }
    else if (!h.car && !(h.hy > 0) && dist(h, o) < .9 && !ride) { o.cd = 1.5; h.kx = sin(h.a) * 24; h.kz = cos(h.a) * 24; X.snd('swing'); X.float(h.x, X.floorY(h.x, h.z) + 2.4, h.z, 'Ю-ХУ!', '#ffd98a', 1.2); } }
  for (const o of F) for (const e of X.foes) { if (e.boss || e.seen > 0 || e.hop || e.lead) continue; if (dist(e, o) > 32) continue; const s = sin(o.p.a), c = cos(o.p.a), dx = e.x - o.x, dz = e.z - o.z, u = max(-2.7, min(2.7, dx * c - dz * s)), v = dx * s + dz * c, k = v < 0 ? -.9 : .9; if (hypot(dx - u * c - s * k, dz + u * s - c * k) > .9) { e.go = { x: o.x + u * c + s * k, z: o.z - u * s + c * k }; e.st = 'roam'; e.t = max(e.t, 2); } else if ((e.fc = (e.fc || 0) - .1) < 0) { e.fc = 1.6; e.t = 2; e.st = 'idle'; e.a = o.p.a + (v < 0 ? 0 : PI); e.A.do('ZAttack', { full: true }); X.hitPlaced(o, 14); if (random() < .12) X.float(e.x, X.floorY(e.x, e.z) + 2.2, e.z, pick(['(жуёт фанеру)', 'М-м, сосна', 'Занозы…']), '#d8c8a0', 2); if (!X.placed.includes(o)) break; } }
}

let tick = 0, slow = 0, time = 0;
export function step(dt) { if (!d) return; time += dt; miniStep(dt); raceStep(dt); ballStep(dt); swingStep(dt, time); partyStep(dt); flyStep(dt); if ((tick -= dt) < 0) { tick = .1; traps(); } if ((slow -= dt) < 0) { slow = 3; if (R.S.d.town) discover(); } }
export function enter() { d = R.S.d.fun = { use: {}, co: [], bp: [], bn: 0, sub: 0, goals: 0, ...R.S.d.fun }; for (const k in d.use) if (d.use[k] < now()) delete d.use[k]; quit(); if (ball) { ball.m.removeFromParent(); ball = null; } party = ride = null; seats.clear(); }
export function dawn() { if (!d || !R.S.d.town) return; const S = R.S; for (const c of combos()) { mood(c.mor || 0); S.d.know += c.know || 0; for (const k in c.stock || {}) S.stock[k] = (S.stock[k] || 0) + c.stock[k]; } }
/** Вкладка стройки «Чертежи»: свои чертежи, соседство, субботник */
export function page({ btn, cost: price, esc, img }) {
  const on = new Set(combos().map(c => c.n)), nm = id => ui.name(id).toLowerCase();
  return `<div class="row np wide"><div><b>Субботник</b><p>Раз в неделю жители чинят всё даром. Настроение −2, нытьё бесплатно</p></div>${btn('fsub', 'Объявить', canSub() ? 'pri' : '')}</div><h3 class="t">Чертежи: ${d.bp.length} из ${MAXBP}</h3><div class="list">${d.bp.map((b, i) => `<div class="row">${img(b.L[0][0])}<div><b>${esc(b.n)}</b><p>Построек: ${b.L.length}</p>${price(cost(b))}</div><span style="display:grid;gap:6px">${btn('bpgo:' + i, 'Ставить', 'pri', !R.has(cost(b)))}${btn('bpdel:' + i, 'Стереть', 'bad')}</span></div>`).join('')}<div class="row np"><div><b>Снять чертёж</b><p>Запомнит всё, что построено в 11 метрах от тебя</p></div>${btn('bpcap', 'Запомнить')}</div></div>
    <h3 class="t">Соседство: ${d.co.length} из ${D.COMBOS.length}</h3><div class="list">${D.COMBOS.map(c => { const k = d.co.includes(c.n); return `<div class="row np${on.has(c.n) ? ' due' : ''}"><div><b>${k ? c.n : 'Не открыто'}</b><p>${k ? `${c.of.map(nm).join(' + ')}: ${gain(c)}${on.has(c.n) ? '. Работает' : '. Сейчас не стоит рядом'}` : `Подсказка: ${nm(c.of[0])} и ещё ${c.of.length - 1}`}</p></div></div>`; }).join('')}</div>`;
}
export const acts = { fsub: () => subbotnik(), bpcap: () => capture(), bpdel: i => { d.bp.splice(+i, 1); ui.refresh(); }, bpgo: i => { ui.close(); X.Pl.stamp(d.bp[+i]); } };

// Умные люди: отряды сами патрулируют, обыскивают дома, обходят с фланга, прячутся за углами, лечатся, отступают, сдаются и зовут подмогу. Решает отряд раз в полсекунды, бойцы выполняют.
import * as D from './data.js';
import * as R from './game.js';
import * as W from './world.js';
import { shield } from './moves.js';
import * as ui from './ui.js';
import * as Globe from './globe.js';
import { STATES, who } from './lands.js';

const { hypot, sin, cos, PI, max, min, floor, random, atan2, abs } = Math, pick = a => a[floor(random() * a.length)], dist = (a, b) => hypot(a.x - b.x, a.z - b.z);
let X, S, T = 0, next = 0; export const squads = []; export function init(ctx) { X = ctx; }
const UNI = { mil: ['#55694a', '#3c4a38', ['helm', 'nvg', 'beret']], sci: ['#e4e6e2', '#5a6470', ['glasses', 'helm']], cult: ['#5a1f1a', '#2c2a2c', ['hood']], sand: ['#c8a25a', '#6a5a44', ['straw', 'cap']], isle: ['#3a5a74', '#d8d4c8', ['cap']], under: ['#4a4a50', '#33333a', ['hard']], iron: ['#6a4a34', '#33333a', ['hard', 'helm']], reb: ['#a83a6a', '#2c2a2c', ['beanie', 'cap', 'horn']], crown: ['#7a5a9a', '#e4e0d4', ['beret']], hush: ['#8a867a', '#5a564a', ['hood']], agr: ['#6a8a44', '#6e5a44', ['straw']], zar: ['#5f7048', '#6e5a44', ['cap', 'straw']], vok: ['#4a6a94', '#3a3a40', ['cap']], gar: ['#4a4a50', '#3a3a40', ['helm']], band: ['#3a3a40', '#33333a', ['beanie', 'cap', 'helm']] };
const GUNS = d => d > 14 ? ['ak', 'ak', 'bull', 'dmr', 'smg', 'pump'] : d > 6 ? ['rifle', 'smg', 'uzi', 'pump', 'ak'] : ['pistol', 'shotgun', 'revolver', 'uzi'], cap = () => [6, 10, 13][X.q()];
/** Что орут в деле */
const SAY = {
  cover: ['Прикрываю, беги!', 'Пошёл, пошёл!', 'Я держу его, жопу в горсть и вперёд!', 'Беги, я пока пошумлю!'], aid: ['Держись, дебил, я иду!', 'Сейчас замотаю, не ной!', 'Не помирай, ты мне должен!'], nade: ['Лови гостинец!', 'Граната! Не наша!', 'Выкуривай крысу!'],
  see: ['Контакт, мать его!', 'Вижу урода!', 'Опа, гости!', 'Работаем!', 'Ну всё, пиздец котёнку'], flank: ['Обхожу слева!', 'Захожу сбоку!', 'Держи его, я кругом!', 'Прикрой жопу мою!'], hide: ['За угол, живо!', 'Голову прижми, дебил!', 'Перезаряжаюсь!', 'Я в укрытии!'], hurt: ['Сука, больно!', 'Меня задели!', 'Бинт! Где, блядь, бинт?!', 'Я ранен, маме не говорите'], run: ['Валим!', 'Ну его на хуй, отходим!', 'Отступаем! Красиво!', 'Я на такое не подписывался!'], kill: ['Минус один!', 'Лёг, красавец', 'Следующий!'], dead: ['Толяна убили, суки!', 'Он мне сотку должен был!', 'Не-е-ет! А, это не Толян'], win: ['Чисто!', 'Все живы? Кто не жив, поднимите руку', 'Собираем патроны, работаем'], loot: ['Тут консервы!', 'Опять одни фантики', 'Не жри, это клей!'], patrol: ['Жрать охота', 'Ноги гудят', 'А я ему говорю: сам ты зомби', 'Тихо. Не нравится мне это', 'Кто наступил? Признавайся', 'До пенсии два дня. Уже шестой год'], dead2: ['Их до хрена!', 'Мертвяки! Жопа к жопе!'], give: ['Не стреляй! Сдаюсь!', 'Всё, всё! Я тут вообще случайно!'], back: ['Подмогу сюда!', 'База, нас ебут! Приём!'], hush: ['…', '(грозит кулаком)', '(показывает неприличное)'] };
function say(m, k, p = 1) { if (random() > p || !m || dist(m, X.hero) > 34 || (m.told || 0) > performance.now()) return; m.told = performance.now() + 3500; X.float(m.x, X.floorY(m.x, m.z) + 2.4, m.z, pick(m.f === 'hush' ? SAY.hush : SAY[k]), '#ffe2ae', 2.2); }

/** Сердце участка: у прилавка, а если торговца нет, в середине главного поселения */
export const center = () => { const m = W.FAR?.people?.find(p => p.shop), a = W.FAR?.areas?.[0]; return m ? { x: m.x + 2, z: m.z + 3 } : a ? { x: a[3], z: a[4] } : null; };
/** Собрать отряд: f — чей, n — сколько, st — чем занят */
export function squad(f, x, z, n, st = 'patrol', o = {}) {
  n = min(n, cap() - X.men.filter(m => m.sq).length); if (n < 1) return null; const U = UNI[f] || UNI.band, q = { f, st, x, z, n0: n, men: [], t: 0, home: { x, z }, seen: 0, name: f === 'band' ? pick(D.BANDS) : who(f).n, ...o }, foe = S.rel[f] !== undefined && S.rel[f] <= -25;
  for (let i = 0; i < n; i++) { const p = X.free(x, z, 5) || { x, z }, w = random() < .3, m = X.man({ model: w ? 'hero_f' : 'hero_m', look: { hair: w ? 'hair_long' : random() < .2 ? 'hair_mohawk' : 'hair_short', hairColor: pick(['#2a2019', '#5a3a24', '#8a7a6a', '#a8482c']), jacket: U[0], pants: U[1], skin: pick(['#ffffff', '#f0d2b8', '#d2a583']) }, ...p, f, n: f === 'band' ? q.name : `${i ? 'Боец' : 'Командир'}: ${who(f).n}`, gun: pick(GUNS(S.day)), hp: (f === 'band' ? 66 : 90) + min(80, S.day * 2.5), band: f === 'band' ? 1 : 0, sq: q, role: i }); m.hp0 = m.hp; m.kit = random() < .5; m.A.wear(pick(U[2])); q.men.push(m); } squads.push(q); if (foe) q.foe = 1; return q;
}
/** Нападение на точку: f идёт на p с расстояния видимости */
export function raid(f, p, n) { const a = random() * 6.28, s = X.free(p.x + sin(a) * 34, p.z + cos(a) * 34, 12); if (!s) return null; const q = squad(f, s.x, s.z, n, 'assault', { goal: p === X.hero ? null : p, onHero: p === X.hero }); if (q) { ui.msg(p === X.hero ? `${q.name}: идут за тобой` : `${q.name} пришли с оружием`, 'bad'); X.snd('siren', .5); } return q; }
/** Бой за участок: война из большой карты пришла туда, где стоит герой */
export function siege(a, b) {
  const p = center(); if (!p) return; const n = 3 + min(4, floor(S.day / 8)), A = who(a), B = who(b); ui.banner([a === 'roy' ? 'Рой идёт сюда' : 'Война пришла сюда', A.n, b ? `Нападают: ${B.n} держит оборону. Можно помочь любой стороне или смотреть с попкорном` : 'Хотят забрать участок себе', A.c || '#e0503c']); X.snd('siren');
  if (a === 'roy') return X.herd(p, 26); const at = random() * 6.28, s = X.free(p.x + sin(at) * 70, p.z + cos(at) * 70, 20) || p, q = squad(a, s.x, s.z, n, 'assault', { goal: p, siege: { a, b } }); if (q && b && b !== 'me' && STATES[b]) squad(b, p.x + 6, p.z + 6, 3, 'guard', { goal: p });
}
const exit = q => { const c = q.men[0] || q, s = abs(c.x) > abs(c.z); return s ? { x: Math.sign(c.x || 1) * 455, z: c.z } : { x: c.x, z: Math.sign(c.z || 1) * 455 }; };
/** Засада, лагерь, погоня: готовые бойцы становятся отрядом и воюют с головой */
export function form(L, o) { const q = { f: 'band', st: 'camp', x: L[0].x, z: L[0].z, n0: L.length, men: L, t: 0, home: { x: L[0].x, z: L[0].z }, seen: 0, name: L[0].n, amb: 1, ...o }; L.forEach((m, i) => Object.assign(m, { sq: q, role: i, hp0: m.hp, kit: random() < .5 })); squads.push(q); return q; }
/** Раненого лечит товарищ с бинтом, засевшего врага выкуривают гранатой */
export function care(q, L) {
  const w = L.find(m => m.hp < m.hp0 * .45), b = w && L.find(m => m !== w && m.kit && m.hp > m.hp0 * .5 && dist(m, w) < 11); if (b) { b.kit = 0; b.go = { x: w.x + .7, z: w.z }; b.think = 2.4; say(b, 'aid'); X.after(2, () => { if (X.men.includes(b) && X.men.includes(w) && !w.sur && dist(b, w) < 3) { w.hp = min(w.hp0, w.hp + 35); b.A.do('Gather'); } }); }
  const h = X.hero, g = q.last; q.nade = (q.nade ?? 5) - .5; if (q.nade > 0 || S.day < 3 || !g || !(q.seen > 0 && q.seen < 6) || L.some(m => m.T) || h.car || h.ride || dist(g, h) > 4 || W.buildingAt(g.x, g.z)) return; const m = L.find(m => dist(m, g) > 7 && dist(m, g) < 20); if (!m) return; q.nade = 11; say(m, 'nade'); m.A.do('Swing'); X.glob(m, g.x, g.z, [.25, .27, .2]); X.warn(g.x, g.z, 3, 1.7, () => X.boom(g.x, g.z, 3, 90));
}
/** Угол, за которым не видно стрелка */
function hide(m, e) { let b = null, d0 = 1e9; for (let i = 0; i < 10; i++) { const a = i * .628 + random() * .3, r = 3 + (i % 3) * 2.6, x = m.x + sin(a) * r, z = m.z + cos(a) * r; if (W.buildingAt(x, z, .3) || W.inLake(x, z)) continue; let busy = 0; W.around(x, z, .3, () => { busy = 1; }); const sh = !busy && shield({ x, z }, e); if (busy || !sh && W.clear(x, z, e.x, e.z)) continue; const d = r - (sh ? 2.5 : 0) + max(0, 7 - hypot(x - e.x, z - e.z)) * 3; if (d < d0) { d0 = d; b = { x, z }; } } return b; }

/** Раз в полсекунды отряд смотрит вокруг и решает */
function think(q) {
  const L = q.men = q.men.filter(m => X.men.includes(m)); if (!L.length) { squads.splice(squads.indexOf(q), 1); return over(q); } const c = L.reduce((a, m) => ({ x: a.x + m.x / L.length, z: a.z + m.z / L.length }), { x: 0, z: 0 }); Object.assign(q, c); q.t -= .5;
  if (L.length < (q.was || L.length)) say(pick(L), 'dead', .8); q.was = L.length; const near = dist(c, X.hero) < 78; q.near = near; const dead = X.foes.filter(e => dist(e, c) < 14).length, foe = L.map(m => m.T).find(Boolean); if (foe) { if (!q.seen) say(L[0], dead ? 'dead2' : 'see'); q.seen = 8; q.last = { x: foe.x, z: foe.z }; } else if (q.seen > 0) { q.seen -= .5; if (q.seen <= 0) { say(pick(L), 'win', .7); q.last = null; } }
  if (q.amb && dist(c, X.hero) > 95) { for (const m of L) X.drop(m); q.men = []; squads.splice(squads.indexOf(q), 1); return; } if (near && q.st !== 'run') care(q, L); if ((q.mt -= .5) <= 0) q.mv = null;
  const brave = L.reduce((a, m) => a + m.hp / m.hp0, 0) / q.n0;
  if (q.st !== 'run' && (brave < .36 && q.n0 > 1 || dead > L.length * 3 + 3)) { q.st = 'run'; q.goal = exit(q); q.t = 60; say(L[0], 'run'); if (STATES[q.f] && !q.call && random() < .3 && near) { q.call = 1; say(L[0], 'back'); const f = q.f, p = { ...c }; X.after(16, () => { const s = X.free(p.x + 30, p.z - 30, 14); if (s && squad(f, s.x, s.z, 3, 'assault', { goal: p, onHero: q.foe })) ui.msg(`${who(f).n}: подошла подмога`, 'bad'); }); } }
  if (q.st === 'run') { if (q.t <= 0 || dist(c, q.goal) < 14 || !near && random() < .1) { for (const m of L) X.drop(m); q.men = []; squads.splice(squads.indexOf(q), 1); return; } return; }
  if (q.st === 'loot') { if (q.t <= 0) { q.bag = (q.bag || 0) + 1; if (q.goal) say(pick(L), 'loot', .6); const b = q.bag > 4 ? null : W.buildings.filter(b => !b.owner && !W.under(b.z) && dist(b, c) < 90 && b.id !== q.b).sort((a, b) => dist(a, c) - dist(b, c))[floor(random() * 3)]; if (!b) { q.st = 'run'; q.goal = exit(q); q.t = 90; return; } q.b = b.id; q.goal = b.doors[0].out; q.t = 24; } }
  else if (q.st === 'patrol') { if (!q.goal || dist(c, q.goal) < 7 || q.t <= 0) { const P = Object.values(W.PLACES).filter(p => !W.under(p[1])).map(p => ({ x: p[0], z: p[1] })).sort((a, b) => dist(a, c) - dist(b, c)); q.goal = pick(P.slice(1, 5)) || q.home; q.t = 120; say(pick(L), 'patrol', .5); } else if (random() < .012) say(pick(L), 'patrol'); }
  else if (q.st === 'camp') { if (q.last) q.goal = q.last; else q.goal = q.home; if (near && X.hero.noise > 20 && dist(X.hero, c) < X.hero.noise && !q.ear) { q.ear = 1; q.last = { x: X.hero.x, z: X.hero.z }; q.seen = 6; say(L[0], 'see', .4); } }
  else if (q.st === 'assault') { if (q.onHero) q.goal = { x: X.hero.x, z: X.hero.z }; if (q.siege && dist(c, q.goal) < 12 && !X.men.some(m => m.garr && m.f === q.siege.b && dist(m, q.goal) < 60) && !X.men.some(m => m.sq?.f === q.siege.b)) win(q); }
  for (const m of L) { m.hide = Math.max(0, (m.hide || 0) - .5); if (m.hp < m.hp0 * .45 && !m.moan) { m.moan = 1; say(m, 'hurt', .9); } if (!m.T && !q.seen && m.hp < m.hp0 * .7 && m.kit) { m.kit = 0; m.hp = min(m.hp0, m.hp + 45); m.A.do('Eat'); } if (q.f === 'band' && L.length === 1 && q.n0 > 2 && m.hp < m.hp0 * .5 && dist(m, X.hero) < 14 && !m.sur && random() < .35) yieldTo(m, q); }
}
/** Осада удалась: участок меняет хозяина прямо на глазах */
function win(q) { const w = S.d.w, { a, b } = q.siege; q.siege = 0; q.st = 'patrol'; q.goal = null; Globe.set(w, W.REG, a); w.log.unshift([S.day, `${who(a).n} взяли участок, пока ты стоял рядом`, 'take', W.REG]); for (const s of W.SITES) if (S.b[s[0]].o === b) S.b[s[0]].o = a; for (const m of [...X.men]) if (m.f === b && !m.gun) m.f = a; X.sync(); ui.banner(['Власть сменилась', who(a).n, b ? `${who(b).n} больше здесь не хозяева` : 'Флаг подняли, водку разлили', who(a).c]); }
function over(q) { if (q.siege) { S.rel[q.siege.b] !== undefined && (S.rel[q.siege.b] = min(100, S.rel[q.siege.b] + 8)); ui.banner(['Атака отбита', who(q.siege.b || '').n, 'Участок устоял', '#84a857']); } }
function yieldTo(m, q) { m.sur = 1; m.band = 0; m.f = 'free'; m.sq = null; q.men = []; m.gun = null; m.A.hold(null); m.stay = 1; m.home = { x: m.x, z: m.z }; m.gone = S.day * 24 + S.t + 3; say(m, 'give'); m.A.do('Sad', { full: true }); ui.msg('Последний бросил оружие и сдаётся', 'good'); }
/** Пленный: три способа распорядиться чужой жизнью */
export function captive(m) {
  const bye = t => { m.sur = 0; X.drop(m); ui.msg(t, ''); }; ui.dialog('Сдавшийся', pick(['«Дядь, не надо. Я даже не стрелял. Ну, стрелял. Но мимо же!»', '«У меня кот. Он без меня сдохнет. Ну, или сожрёт соседа».', '«Могу работать. Могу молчать. Могу и то и другое, но за еду».']), [
    ['Взять к себе', () => { if (!R.hasBase()) return ui.msg('Некуда: у тебя самого крыши нет', 'bad'); R.join(R.newcomers(1)); S.morale = max(0, S.morale - 2); bye('Теперь он твой. Ложки пересчитай'); }], ['Забрать всё и отпустить', () => { R.give([['tokens', 8 + floor(random() * 14)], ['ammo9', 10], ['cloth', 2]]); S.morale = min(100, S.morale + 1); bye('Убежал в одних трусах. Быстро, надо признать'); }],
    ['Не оставлять свидетелей', () => { X.snd('shot'); X.blood(m.x, X.floorY(m.x, m.z) + 1.2, m.z, 16); S.morale = max(0, S.morale - 6); R.give([['tokens', 20]]); X.killMan(m, 1); ui.msg('Он успел сказать «пожалуйста». Теперь это слово с тобой надолго', 'bad'); }]]);
}
/** Приказ бойцу на этот кадр: куда и как быстро, либо null — стой и стреляй */
export function order(m, T) {
  const q = m.sq; m.T = T; if (q.st === 'run') return { ...q.goal, v: 4.4 }; const i = m.role, e = T;
  if (e) {
    const d = dist(m, e), man = e.man || e === X.hero; if (!man) return d < 4.5 ? { x: m.x * 2 - e.x, z: m.z * 2 - e.z, v: 3.4, fire: 1 } : null;
    /* бежит один, остальные прижимают огнём; раненый прячется без очереди */
    const lead = q.mv && q.mv !== m && q.men.includes(q.mv) && q.mv.go && dist(q.mv, q.mv.go) > .9; m.sup = lead ? 1 : 0;
    if (lead && m.hp > m.hp0 * .5 && !m.go) return null;
    if ((m.think = (m.think || 0) - 1 / 30) <= 0) { m.think = 1.6 + random() * 1.8; m.go = null; if (m.hp < m.hp0 * .5 && random() < .7 || random() < .3) { m.go = hide(m, e); if (m.go) { say(m, 'hide', .35); m.wait = 1.4; } } else if (i % 3 && d > 5) { const a = atan2(m.x - e.x, m.z - e.z) + (i % 3 === 1 ? 1 : -1) * (.7 + random() * .5), r = 7 + random() * 4, x = e.x + sin(a) * r, z = e.z + cos(a) * r; if (!W.buildingAt(x, z, .5) && !W.inLake(x, z)) { m.go = { x, z }; say(m, 'flank', .2); } } else if (d > 13) m.go = { x: e.x + (m.x - e.x) * .7, z: e.z + (m.z - e.z) * .7 }; if (m.go && q.men.length > 1) { q.mv = m; q.mt = 3; say(pick(q.men.filter(b => b !== m)), 'cover', .25); } }
    return m.go && dist(m, m.go) > .9 ? { ...m.go, v: 3.8, fire: 1 } : null;
  }
  const g = q.last && q.seen > 0 ? q.last : q.goal; if (!g) return null; const a = i * 2.1, r = q.st === 'camp' && !q.last ? 2.6 + i * .5 : i ? 1.4 + i * .5 : 0, p = { x: g.x + sin(a) * r, z: g.z + cos(a) * r }, d = dist(m, p); return d < 1.2 || W.buildingAt(p.x, p.z) && d < 4 ? null : { ...p, v: q.st === 'assault' || q.seen > 0 ? 3.6 : i && d > 7 ? 3 : 1.7 };
}
export function step(dt) {
  for (const q of squads) if (!q.near && q.goal) { const d = dist(q, q.goal), v = (q.st === 'patrol' ? 1.7 : 3) * dt; if (d > 4) for (const m of q.men) { m.x += (q.goal.x - q.x) / d * v; m.z += (q.goal.z - q.z) / d * v; } }
  if ((T -= dt) > 0) return; T = .5; for (const q of [...squads]) think(q); if (S.day * 24 + S.t > next) { next = S.day * 24 + S.t + 5 + random() * 8; populate(); }
}
export function enter() { S = R.S; squads.length = 0; next = S.day * 24 + S.t + 3; if (W.FAR) { for (const [x, z, n, f] of W.FAR.bands || []) squad(f || 'band', x, z, n, 'camp'); const o = Globe.own(S.d.w, W.REG); if (STATES[o]) { const p = pick(Object.values(W.PLACES)); squad(o, p[0], p[1], 3, 'patrol'); } } }
/** Время от времени кто-то приходит: патруль соседей, мародёры, охотники за головами, чужая разведка */
function populate() {
  if (X.raiding() || X.hero.ride || W.under(X.hero.z)) return; const h = X.hero, a = random() * 6.28, r = 60 + random() * 40, s = X.free(max(-440, min(440, h.x + sin(a) * r)), max(-440, min(440, h.z + cos(a) * r)), 16); if (!s || X.zoneAt(s.x, s.z) === 'me') return; const w = S.d.w, o = W.FAR ? Globe.own(w, W.REG) : null, k = random();
  if (!W.FAR) return void squad(S.day > 2 && k < .45 ? 'band' : pick(['zar', 'vok', ...(S.rel.gar > 0 ? ['gar'] : [])]), s.x, s.z, 2 + (S.day > 6), k < .45 ? 'loot' : 'patrol');
  const E = o && STATES[o] ? Object.keys(STATES).filter(q => Globe.atWar(w, o, q)) : []; if (E.length && k < .4) return void squad(pick(E), s.x, s.z, 3, 'assault', { goal: center() }); const H = Object.keys(STATES).filter(q => S.rel[q] <= -45); if (H.length && k < .6 && S.day > 5) { const f = pick(H), q = squad(f, s.x, s.z, 3, 'assault', { onHero: 1 }); if (q) ui.msg(`${who(f).n} прислали охотников за твоей головой. Лестно`, 'bad'); return; } STATES[o] && k < .8 ? squad(o, s.x, s.z, 3, 'patrol') : squad('band', s.x, s.z, 3, 'loot');
}
export const marks = () => squads.filter(q => q.men.length && dist(q, X.hero) < 120).map(q => ({ x: q.x, z: q.z, c: q.f === 'band' || q.foe ? '#e0503c' : who(q.f).c || '#c9b6ff' }));

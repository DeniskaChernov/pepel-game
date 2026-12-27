// Жизнь посёлка: распорядок дня (сон, завтрак, работа, обед, вечер у огня), истории между жителями и их просьбы
import * as Season from './season.js';
import * as W from './world.js';
import * as D from './data.js';
import * as R from './game.js'; import * as Care from './care.js';
import * as C from './city.js';
import { placed } from './place.js';
import * as Home from './home.js';
import * as Toil from './toil.js';
import * as Blaze from './blaze.js';
import * as Estate from './estate.js';

const { hypot, sin, cos, atan2, random, floor, min, max } = Math, pick = a => a[random() * a.length | 0]; let X, t = 0; export function init(ctx) { X = ctx; }
export const phase = (h, shift) => shift ? h >= 8 && h < 14 ? 'sleep' : 'work' : h >= 22.5 || h < 6 ? 'sleep' : h < 7 || h >= 13 && h < 14 ? 'eat' : h >= 19 ? 'rest' : 'work';
const doors = () => [...beds(), ...W.buildings.filter(b => b.owner === 'me').map(b => b.doors[0].out)];
const beds = () => [...W.buildings.filter(b => b.owner === 'me' && /home|barracks/.test(R.kind(b.type)) && Home.ours(b)).map(b => b.doors[0].out), ...placed.filter(o => o.p.id === 'tent' && Home.ours(o)).map(o => ({ x: o.x + sin(o.p.a) * 1.6, z: o.z + cos(o.p.a) * 1.6 }))];
/** Где лечь: койки, а если их нет, угол в главном доме */
const cots = () => { const L = beds(); if (L.length) return L; const h = Home.heart(); return h ? [h.doors[0].out] : []; };
/** Куда идти: {x, z, face} */
function spot(m, i, p) {
  if (p === 'sleep') { const L = cots(); return L.length ? L[i % L.length] : null; } if (p === 'work') return m.key === m.folk.job + m.folk.post + m.folk.el && Toil.place(m, i) || workAt(m, i) || X.jobPlace(m.folk, X.men.indexOf(m), X.homes());
  const re = p === 'eat' ? /^(fire|well|market|stall)$/ : /^(fire|bench|fountain|market|flowers|statue)$/, L = placed.filter(o => re.test(o.p.id) && Home.ours(o)), bar = p === 'rest' && W.buildings.find(b => b.owner === 'me' && /bar|diner|church/.test(b.type)); if (bar && i % 3 === 0) return { ...bar.doors[0].out, face: bar }; const o = L.find(o => o.p.id === 'fire' && i % 2) || L[i % (L.length || 1)]; if (!o) return null; const a = i * 1.9; return { x: o.x + sin(a) * (o.half + 1.5), z: o.z + cos(a) * (o.half + 1.5), face: o, fire: o.p.id === 'fire' };
}
/** Лесоруб идёт к настоящему дереву, сборщик к настоящей ржавой машине */
function workAt(m, i) {
  const f = m.folk, kind = { wood: 'tree', scrap: 'wreck' }[f.job], H = X.homes()[0]; if (!kind || !H || f.post || f.el || m.key !== f.job + f.post + f.el) return null; const L = []; for (const n of W.nodes.values()) if (n.kind === kind && !n.gone && hypot(n.x - H.x, n.z - H.z) < 45 && !W.buildingAt(n.x, n.z, 1.4)) L.push(n); if (!L.length) return null;
  const k = n => hypot(n.x - H.x, n.z - H.z); L.sort((a, b) => k(a) - k(b)); const n = L[i * 3 % min(L.length, 12)], a = atan2(H.x - n.x, H.z - n.z), r = n.r + .8; return { x: n.x + sin(a) * r, z: n.z + cos(a) * r, face: n };
}
/** Чем и как работают: инструмент, движение, пауза, звук, что летит из-под рук */
const DO = { wood: ['axe', 'Chop', 1.5, 'chop', [.62, .45, .28]], scrap: ['crowbar', 'Build', 1.7, 'hit', [.6, .4, .25]], farm: [null, 'Gather', 2.3, '', [.35, .26, .17]], craft: ['sledge', 'Build', 1.3, 'hit', [1, .7, .3]], hunt: ['bow', 'Look', 5, '', null] };
const stow = m => { if (m.tool) { m.tool = 0; m.A.hold(null); } };
/** Работает на глазах. false: перекур, можно поболтать */
export function labor(m, dt) {
  const f = m.folk, q = m.grove ? DO[Toil.deed(m)] : DO[m.key !== f.job + f.post + f.el ? 'craft' : f.job]; if (!q || m.gun) return false; m.sh = (m.sh ?? 18 + random() * 20) - dt; if (m.sh < 0) { stow(m); if (m.sh < -7) m.sh = 20 + random() * 25; return false; } if (!m.tool) { m.tool = 1; m.A.hold(q[0]); }
  if (m.A.lock <= 0) m.A.move('Idle', 1, .3); if ((m.lt = (m.lt || 0) - dt) < 0) { m.lt = q[2] * (.9 + random() * .3); m.A.do(q[1], { full: true }); const x = m.x + sin(m.a) * .8, z = m.z + cos(m.a) * .8, y = X.floorY(x, z) + (q[1] === 'Gather' ? .1 : .7), k = hypot(X.hero.x - x, X.hero.z - z); if (q[4] && k < 26) X.after(.45, () => { if (q[3] && k < 20) X.snd(q[3], .22 * (1 - k / 24)); for (let i = 0; i < 3; i++) X.puff(x, y, z, { life: .5, size: .07, vy: 1.4, spread: 1.6, g: 5, a: 1, col: q[4] }); }); } return true;
}
/** Дозор не стоит столбом: обходит вышки, стены и ворота по кругу */
function patrol(m, i) { if ((m.rest = (m.rest ?? 3) - .8) > 0) return; m.rest = 7 + random() * 6; const L = placed.filter(o => /tower|gate|wall|turret/.test(o.p.id) && Home.ours(o)), H = X.homes()[0]; if (!H) return; m.lap = (m.lap ?? i * 5) + 1; const o = L.length && L[m.lap * 7 % L.length], a = m.lap * 1.1 + i; const p = o ? { x: o.x + (H.x - o.x) * .12, z: o.z + (H.z - o.z) * .12 } : { x: H.x + sin(a) * 14, z: H.z + cos(a) * 14 }; if (W.buildingAt(p.x, p.z, .5)) return; m.trip = { ...p, q: { ...p, stay: 1, a: atan2(p.x - H.x, p.z - H.z) }, p: 'work', n: 0 }; }

// ---------- пеплопад: сверху идёт то, от чего не отстреляешься ----------
const ASHY = ['Пепел! Все в дом!', 'Рот закрой! Нос закрой! Бегом!', 'Бельё, бельё снимите! Да чёрт с ним, с бельём!', 'Дверь держи, я последний!', 'Опять эта дрянь с неба!'], AFTER = ['Подметать кто будет?', 'Живые? Перекличка!', 'Кашляю серым. Красиво, но хочется к врачу', 'Огурцы накрыть забыли…'], KID = ['Мам, снег пошёл! Серый!', 'Кто последний, тот мертвяк!'];
const sky = () => { const a = R.S.d.ash, t = R.S.day * 24 + R.S.t; return a.at !== undefined && t > a.at - .3 && t < a.at + a.len; }; let fell = null, was = false;
function ashfall() {
  const on = sky(), h = X.hero; if (on && !was) { fell = null; if (X.men.some(m => m.folk && !m.mate)) X.snd('siren', .5); } was = on; if (!on) return;
  for (const m of X.men) { if (m.mate || m.asleep || m.hid || m.run || m.pit || m.band || m.foe || m.sq || m.sit || m.stay && !m.folk || !(m.folk || m.kid || /^(zar|vok|pal)$/.test(m.f))) continue; stow(m); m.trip = null; m.fest = null; const b = shelter(m); if (!b) continue; m.run = { x: b.x, z: b.z, t: 22 }; if (random() < .4) cry(m, m.kid ? KID : ASHY);
    if (!fell && m.folk && !m.gun && hypot(h.x - m.x, h.z - m.z) < 40 && R.S.t % 1 < .8 && random() < .12) { fell = m; m.run = { down: 1, b, x: m.x, z: m.z, t: 40 }; X.after(1.5, () => X.men.includes(m) && m.run?.down && (cry(m, ['Кх-кх… ноги… не идут…', 'Не вижу… где дверь?']), X.msg(`${m.n} падает под пеплом. Доведи до дома`, 'bad'))); } }
}
/** Упавшего под пеплом можно поднять и отправить в дом */
export function near(cand, f) { for (const m of X.men) if (m.run?.down) { const k = hypot(m.x - f.x, m.z - f.z); if (k < 2.6) cand(k - .6, { t: 'Поднять', x: m.x, z: m.z, do: () => { const b = m.run.b; X.hero.A.do('Gather', { full: true }); m.run = { x: b.x, z: b.z, t: 30 }; m.folk.fr = min(100, (m.folk.fr || 0) + 20); R.S.morale = min(100, R.S.morale + 3); R.xp(40); cry(m, ['Не забуду. Кх… Честное слово, не забуду']); X.msg(`${m.n} добирается до дома`, 'good'); } }); } }

// ---------- тревога: безоружные прячутся по домам, смелые несут бинт герою и чинят стены ----------
const YELL = ['Мертвяки! По домам!', 'Мама, роди меня обратно!', 'Закрывай, закрывай!', 'Я кассир, а не солдат!'], OUT = ['Всё? Точно всё?', 'Я не прятался, я считал запасы', 'Чисто. Штаны не очень'], AID = ['Держи бинт, герой!', 'Не помирай, у нас без тебя скучно!', 'На, замотайся, смотреть страшно!'], FIX = ['Стену держите, стену!', 'Гвоздей не жалей!'];
const danger = (p, r) => Care.hiding() || X.foes.some(e => hypot(e.x - p.x, e.z - p.z) < r && (e.seen > 0 || e.raid || r < 10)) || X.men.some(q => q.f === 'band' && !q.sur && hypot(q.x - p.x, q.z - p.z) < r); let aidT = 0; const cry = (m, L) => X.float(m.x, X.floorY(m.x, m.z) + 2.4, m.z, pick(L), '#ffe2ae', 2.2);
function shelter(m) { let b = null, k = 70; for (const q of m.f === 'me' ? doors() : W.buildings.filter(b => b.owner !== 'me' && hypot(b.x - m.x, b.z - m.z) < 60).map(b => b.doors[0].out)) { const d = hypot(q.x - m.x, q.z - m.z); if (d < k) { k = d; b = q; } } return b; }
/** В грозу безоружные идут под крышу, если рядом есть чья-нибудь дверь */
const WET = ['Льёт как из ведра!', 'Под крышу, пока не шарахнуло!', 'Бельё опять никто не снял…'];
function downpour() { if (Season.storm()) for (const m of X.men) if (m.folk && !(m.mate || m.gun || m.asleep || m.hid || m.run || m.pit || m.band) && random() < .12) { const b = shelter(m); if (b) { stow(m); m.trip = null; m.run = { x: b.x, z: b.z, t: 22 }; if (random() < .25) cry(m, WET); } } }
function alarm() {
  ashfall(); downpour(); aidT -= .8; const S = R.S, h = X.hero; for (const m of X.men) {
    if (!m.folk || m.mate || m.gun || m.asleep || m.hid || m.run || m.pit) continue; if (!danger(m, 13)) continue; const i = S.folk.indexOf(m.folk), d = hypot(h.x - m.x, h.z - m.z);
    if (aidT <= 0 && i % 3 === 0 && d < 28 && S.h.hp < R.maxHp() * .5 && !h.car && (S.stock.bandage || 0) >= 1) { aidT = 40; m.run = { aid: 1, x: h.x, z: h.z, t: 12 }; cry(m, AID); continue; }
    if (i % 3 === 1) { const o = placed.find(o => D.BUILD[o.p.id]?.zone && o.p.hp < Estate.hpOf(o.p) * .6 && hypot(o.x - m.x, o.z - m.z) < 26 && !X.men.some(q => q.run?.fix === o)); if (o && (S.stock.wood || 0) >= 2) { m.run = { fix: o, x: o.x, z: o.z, t: 16 }; cry(m, FIX); continue; } }
    const b = shelter(m); if (b) { m.run = { x: b.x, z: b.z, t: 14 }; if (random() < .3) cry(m, YELL); }
  }
}
/** Бежит: в укрытие, к герою с бинтом или к стене с молотком */
export function flee(m, dt) {
  const q = m.run, h = X.hero, S = R.S; stow(m); if (q.down) { if ((q.t -= dt) < 0 || !sky()) { m.run = null; m.folk.hurt = max(m.folk.hurt || 0, S.day + 3); S.morale = max(0, S.morale - 3); X.msg(`${m.n} надышался. Три дня в постели`, 'bad'); return false; } m.A.move('SitHead', 1, .4); if (random() < dt * .25) cry(m, ['Кх-кх!', 'Кхе…']); return true; } if (q.douse) return Blaze.carry(m, q, dt); if ((q.t -= dt) < 0) { m.run = null; return false; } if (q.aid) { q.x = h.x; q.z = h.z; }
  const near = q.fix ? (q.fix.half || .5) + 1.5 : q.aid ? 1.5 : 2;   /* у двери толпятся: с двух метров уже вошёл */ if (hypot(q.x - m.x, q.z - m.z) > near) { X.walk(m, q.x, q.z, 4, dt, 'me'); m.A.move('Run', 4 / 3.4); return true; }
  if (q.aid) { m.run = null; if ((S.stock.bandage || 0) >= 1) { S.stock.bandage -= 1; R.add('bandage', 1); m.A.do('Talk'); X.snd('item'); X.msg(`${m.n} приносит бинт прямо под зубами`, 'good'); m.folk.fr = min(100, (m.folk.fr || 0) + 3); } return true; }
  if (q.fix) { m.a = atan2(q.x - m.x, q.z - m.z); m.A.move('Work', 1, .3); if (!placed.includes(q.fix)) { m.run = null; return true; } if ((q.w = (q.w || 0) + dt) > 3) { m.run = null; if ((S.stock.wood || 0) >= 2) { S.stock.wood -= 2; X.hitPlaced(q.fix, -min(90, Estate.hpOf(q.fix.p) - q.fix.p.hp)); } } return true; }
  X.snd('door', max(0, .4 - hypot(h.x - m.x, h.z - m.z) / 90)); m.hid = { x: m.x, z: m.z, t: 3 }; m.run = null; m.x = m.z = 1e4; return true;
}
/** Сидит в доме, пока снаружи не стихнет. true — всё ещё прячется */
export function hidden(m, dt) { const q = m.hid; if ((q.t -= dt) > 0) return true; q.t = 2; if (danger(q, 16) || sky() || Season.storm()) { m.ash ||= sky(); return true; } m.x = q.x; m.z = q.z; m.cx = undefined; m.hid = null; if (random() < (m.ash ? .5 : .25)) cry(m, m.ash ? AFTER : OUT); m.ash = false; return false; }
export function tick(dt) {
  if ((t -= dt) > 0) return; t = .8; const S = R.S; if (X.inPlay()) alarm(); for (const m of X.men) {
    if (!m.folk || m.mate || m.hid || m.run || m.pit) continue; const i = S.folk.indexOf(m.folk), p = phase((S.t + (i % 5) * .13) % 24, m.folk.job === 'guard' && i % 2); if (p === m.phase) { if (!m.trip && m.grove && p === 'work') { const q = Toil.next(m); if (q) m.trip = { x: q.x, z: q.z, q, p, n: 0 }; } else if (!m.trip && p === 'work' && m.folk.job === 'craft' && random() < .12) { const q = Toil.place(m, i); if (q?.done) m.trip = { x: q.x, z: q.z, q, p, n: 0 }; } else if (!m.trip && p === 'work' && m.folk.job === 'haul') haul(m, i); else if (!m.trip && p === 'work' && m.gun && m.folk.job === 'guard') patrol(m, i); if (m.trip && (m.trip.n += .8) > 45) land(m); continue; }
    const first = m.phase === undefined; m.phase = p; m.grove = null; if (m.asleep) { m.asleep = 0; m.x = m.bed.x; m.z = m.bed.z; m.cx = undefined; } const q = spot(m, i, p); if (!q) continue; m.trip = { x: q.x, z: q.z, q, p, n: 0 }; if (first || hypot(m.x - X.hero.x, m.z - X.hero.z) > 60) land(m);
  }
}
/** Носильщик ходит между цехами и складом: туда пустой, обратно с рамой за спиной */
function haul(m, i) {
  if ((m.rest = (m.rest ?? 2) - .8) > 0) return; const L = C.shops().filter(w => !w.off).map(w => R.S.put[w.i]), s = L[(m.lap = (m.lap ?? i) + (m.load ? 0 : 1)) % (L.length || 1)], o = m.load ? C.depot(m)?.at : s; if (!o) return; m.rest = 3 + random() * 2; const a = random() * 6.28, r = o.id === undefined ? 3.4 : 2.4;
  m.trip = { x: o.x + sin(a) * r, z: o.z + cos(a) * r, q: { x: o.x + sin(a) * r, z: o.z + cos(a) * r, stay: 1, face: o, done: () => { m.load = !m.load; m.A.backpack(m.load ? 'porter' : false); } }, p: 'work', n: 0 };
}
/** Дошёл: ложится спать, садится к огню или берётся за дело */
function land(m) { const { q, p } = m.trip; m.trip = null; m.x = q.x; m.z = q.z; m.cx = undefined; W.collide(m, .3); m.home = { x: q.x, z: q.z }; m.stay = p === 'work' && q.stay ? 1 : 0; m.work = p === 'work' && !/free|guard|post/.test(m.folk.job) ? 1 : 0; if (q.a !== undefined) m.a = q.a; if (q.face) m.a = atan2(q.face.x - m.x, q.face.z - m.z); q.done?.(); m.st = m.work ? 'work' : q.fire ? 'warm' : 'idle'; m.t = 6 + random() * 14; if (p === 'sleep') { m.bed = { x: m.x, z: m.z }; m.asleep = 1; m.x = m.z = 1e4; m.A.obj.visible = false; } }
/** Шаг к месту по распорядку. true — человек в пути */
export function step(m, dt) { if (!m.trip) return false; stow(m); const v = m.trip.p === 'work' ? 1.7 : 1.35; if (X.walk(m, m.trip.x, m.trip.z, v, dt, 'me') < .9) land(m); else m.A.move('Walk', v / X.stride); return true; }

// ---------- что между людьми ----------
/** a и b — два случайных жителя. [текст, настроение, запасы] */
const DAYS = [['{a} и {b} до рассвета спорили, кто храпит громче. Победила дружба, проиграли соседи.', 2], ['{a} учит желающих играть в шахматы. Вместо ферзя у него гильза, вместо коня сушёная рыба.', 3], ['{a} и {b} разругались из-за последней банки тушёнки. Банку съел кто-то третий.', -2], ['{b} нашивает всем на куртки имена. Говорит, чтобы было понятно, кого хоронить. Юмор у нас такой.', 1], ['{a} сварганил самогон из того, о чём лучше не спрашивать. Утро было тихим.', 3, { fuel: 1 }], ['{b} нашла в подвале мешок крупы, а под мешком крысу. Крысу назвали Бригадиром.', 2, { can: 5 }], ['{a} ночью разговаривал во сне голосом покойного брата. Никто больше не спал.', -3], ['{b} и {a} держатся за руки, когда думают, что никто не видит. Видят все.', 4], ['{a} притащил разобранный велосипед и клянётся, что соберёт. Лишних деталей осталось семь.', 1, { parts: 2, scrap: 3 }], ['Кто-то написал на стене: «Главный — дурак». Почерк {a}, ошибки {b}.', 1], ['{b} весь вечер пела у костра. Мертвецы за лесом затихли. Лучше не думать, почему.', 4], ['{a} похоронил найденную у дороги куклу. Молча, с табличкой. Никто не стал шутить.', -1], ['{b} постирала бинты и развесила на просушку. Выглядит празднично, если не знать.', 1, { cloth: 2 }], ['{a} выменял у прохожего ведро гвоздей на рассказ о море. Моря он не видел.', 2, { scrap: 6 }], ['{a} и {b} до слёз хохотали над старым телефоном: 412 пропущенных от начальника.', 3], ['Ночью {b} слышала, как кто-то вежливо стучит в ворота. За воротами были только следы.', -3]];
const WISH = { bench: ['скамейку', 'Сидеть на ящике из-под патронов надоело, задница не казённая.'], flowers: ['клумбу', 'Хочу хоть раз увидеть цветок не на могиле.'], lantern: ['фонарь', 'Ночью до сортира иду с топором. Дважды чуть не зарубил соседа.'], fire: ['ещё один костёр', 'У нашего места занимают с обеда.'], stall: ['прилавок', 'Буду меняться с прохожими, а то торгуюсь сам с собой и проигрываю.'], well: ['колодец поближе', 'Спина уже знает каждую кочку до воды.'], board: ['доску объявлений', 'Ругаться в письменном виде культурнее.'], fence_wood: ['забор', 'Хочу границу, на которую можно облокотиться.'] };
export function dawn() {
  const S = R.S, d = S.d; if (!d.town || !R.hasBase() || S.folk.length < 2) return; const L = S.folk.filter(f => f.job !== 'away'); if (L.length < 2) return;
  if (random() < .55) { const a = pick(L), b = pick(L.filter(f => f !== a)), q = pick(DAYS.filter(q => q[0] !== d.dayT)); d.dayT = q[0]; const g = f => D.isFem(f.n) === !0, A = q[0].includes('{b} нашла') || /\{b\} (постирала|слышала|весь)/.test(q[0]) ? [a, L.find(f => g(f) && f !== a)] : [a, b]; if (A[1] && (!/\{a\} (сварганил|притащил|похоронил|выменял|ночью разг)/.test(q[0]) || !g(a))) { const T = q[0].replaceAll('{a}', A[0].n).replaceAll('{b}', A[1].n); d.gossip = [`День ${S.day}. ${T}`, ...(d.gossip || [])].slice(0, 5); S.morale = max(0, min(100, S.morale + q[1])); for (const k in q[2] || {}) S.stock[k] = (S.stock[k] || 0) + q[2][k]; X.msg(T); } }
  if (!d.wish && random() < .5) { const k = pick(Object.keys(WISH).filter(k => !C.locked(k) && (!D.BUILD[k].tech || C.tech(D.BUILD[k].tech)))), f = pick(L); if (k) { d.wish = { k, n: f.n, day: S.day, had: R.num(k) }; X.msg(`${f.n} просит построить ${WISH[k][0]}`); } } else if (d.wish && S.day - d.wish.day > 6) { X.msg(`${d.wish.n} больше не ждёт обещанного`, 'bad'); S.morale = max(0, S.morale - 3); d.wish = null; }
}
/** Просьба исполнена: человек запомнит */
export function check() { const S = R.S, w = S.d.wish; if (!w || R.num(w.k) <= w.had) return; S.d.wish = null; const f = S.folk.find(f => f.n === w.n); if (f) f.fr = min(100, (f.fr || 0) + 25); S.morale = min(100, S.morale + 5); R.xp(35); R.train('leader', 8); X.msg(`${w.n}: «Вот это власть! Спасибо». Настроение +5`, 'good'); }
export const wish = () => { const w = R.S.d.wish; return w && [`${w.n} просит ${WISH[w.k][0]}`, `«${WISH[w.k][1]}»`, 'build:' + w.k, 'Ставить']; };

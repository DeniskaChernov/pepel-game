// Питомец героя: пёс или приручённый волк. Состояние S.d.dr.dog = { k, n, lv, xp, hp, lives, food, sk, pat, ... }, тело живёт в beast.js
// Три падения прощаются, четвёртое — навсегда. Будка (p.id === 'kennel', p.l — уровень) поднимает его пределы
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as W from './world.js';
import * as ui from './ui.js';
import * as Beast from './beast.js';
import * as Memory from './memory.js';
import { KIT } from './gfx.js';

const { hypot, sin, cos, min, max, random, round } = Math, dist = (a, b) => hypot(a.x - b.x, a.z - b.z), pick = L => L[random() * L.length | 0];
const NAMES = { dog: ['Шарик', 'Борщ', 'Полковник', 'Пельмень', 'Гроза', 'Налог'], wolf: ['Серый', 'Прокурор', 'Буран', 'Клык', 'Участковый', 'Север'] };
export const LIVES = 3, TOP = 10, SKILLS = { bite: ['Фас', 'Укус сильнее на 6 за ступень'], hide: ['Держать удар', 'Здоровье +20 и урон меньше на 10% за ступень'], nose: ['След', 'Чует мертвецов дальше на 8 м и чаще находит вещи'], guard: ['Защищай', 'Чаще отвлекает врагов на себя, а тебе достаётся меньше'] };
export const KEN = [null, { n: 'Будка', t: 'Крыша над хвостом' }, { n: 'Тёплая будка', cost: { planks: 8, cloth: 6 }, t: 'Стены в два слоя и лежанка' }, { n: 'Собачий дом', cost: { planks: 14, brick: 8, cloth: 8 }, t: 'Печка, миска с именем и площадка' }, { n: 'Собачий дворец', cost: { planks: 20, brick: 14, metal: 6, cloth: 10 }, t: 'Живёт лучше тебя. Он это знает' }];
let X, growl = 0, sniff = 60, bitten = 0; export const init = ctx => { X = ctx; }; const st = () => R.S?.d.dr; export const own = () => st()?.dog || null;
export const ken = () => X.placed.find(o => o.p.id === 'kennel'), kl = () => R.S.put.reduce((a, p) => p.id === 'kennel' ? max(a, p.l || 1) : a, 0);
const sk = k => own().sk[k] || 0, need = d => 14 + d.lv * 12; export const maxHp = () => { const d = own(); return 60 + d.lv * 12 + kl() * 20 + sk('hide') * 20 + (d.k === 'wolf' ? 20 : 0); };
export const bite = () => { const d = own(); if (!d) return 9; return (9 + d.lv * 4 + sk('bite') * 6 + kl() * 2 + (d.k === 'wolf' ? 5 : 0)) * (d.food < 25 ? .5 : 1) * (d.love > 20 ? 1.15 : 1); };
const mood = n => { R.S.morale = max(0, min(100, R.S.morale + n)); }, say = (b, s, c = '#ffc233') => X.float(b.x, X.floorY(b.x, b.z) + 1.25, b.z, s, c, 2);
/** Старые записи дополняются до новых */
const norm = d => { d.k ||= 'dog'; d.sk ||= {}; d.xp ??= 0; d.lives ??= LIVES; d.food ??= 80; d.love ??= 0; d.lv ||= 1; return d; };
export function call() { const d = own(), h = X.hero; if (!d) return; norm(d); d.hp ??= maxHp(); if (d.rest && d.rest > R.S.day) return; const q = d.stay && ken() ? { x: ken().x + 1.4, z: ken().z + 1.4 } : { x: h.x - 1.5, z: h.z + 1 }; const b = Beast.adopt(q.x, q.z, d.k); b.stay = d.stay && ken() ? q : null; }
export function tame(k, n = pick(NAMES[k])) { st().dog = norm({ k, n, day: R.S.day }); own().hp = maxHp(); call(); mood(8); R.xp(k === 'wolf' ? 90 : 40); X.snd('bark'); C.log(`${n} теперь с тобой`); }
const HOW = 'Корми его, гладь, тренируй у будки. Три раза он встанет, если упадёт в бою. Четвёртого не будет: береги.';
export function meet() {
  if (own()) return false; const n = pick(NAMES.dog); ui.dialog('Хвост в кустах', 'Под опрокинутой тележкой сидит пёс. Рёбра наружу, одно ухо торчит, второе передумало. Рычит, но хвост выдаёт.', [['Поделиться тушёнкой', () => { if (!R.pay({ can: 1 }) && !R.pay({ meat: 1 })) return ui.msg('Поделиться нечем. Пёс понимает. Это хуже всего', 'bad'); tame('dog', n); ui.dialog(n, `Пёс съел банку вместе с этикеткой и решил, что теперь ты его. Зовут ${n}: так написано на ошейнике.\n\n${HOW}`, [['Пошли, брат']]); }], ['Пройти мимо', () => mood(-3)]]); return true;
}
/** Дикий волк или бродячий пёс: кинь мясо несколько раз, не подходя вплотную */
export const TRUST = { wolf: 3, stray: 2 };
export function feedWild(b) {
  if (!R.pay({ meat: 1 }) && !(b.k === 'stray' && R.pay({ can: 1 }))) return ui.msg('Нужно мясо', 'bad'); X.hero.A.do('Gather', { full: true }); b.trust = (b.trust || 0) + 1; b.calm = 40; b.st = 'idle'; b.act = 1; b.t = 5; b.a = Math.atan2(X.hero.x - b.x, X.hero.z - b.z); if (b.trust < TRUST[b.k]) return say(b, b.trust < 2 ? 'Рычит, но ест' : 'Подошёл ближе');
  const k = b.k === 'wolf' ? 'wolf' : 'dog', n = pick(NAMES[k]); Beast.remove(b); tame(k, n); ui.dialog(n, `${k === 'wolf' ? 'Волк доел, посмотрел на тебя, на лес, опять на тебя. И лёг рядом. Стая сделала вид, что вы не знакомы.' : 'Пёс доел и пошёл следом, как будто так и было задумано.'} Назовёшь его ${n}.\n\n${HOW}`, [['Пошли']]); 
}
/** Опыт: за укусы, находки и тренировки */
export function gain(n) { const d = own(); if (!d || d.food <= 0) return; d.xp += n; while (d.lv < TOP && d.xp >= need(d)) { d.xp -= need(d); d.lv++; d.hp = maxHp(); ui.msg(`${d.n}: уровень ${d.lv}. Можно учить новому у будки`, 'good'); X.snd('good'); } }
export function hurt(n) {
  const d = own(), b = Beast.pet; if (!d || !b || b.down) return; d.hp -= n * (1 - sk('hide') * .1); X.blood(b.x, X.floorY(b.x, b.z) + .5, b.z, 3); if (d.hp > 0) return; d.hp = 0; X.snd('bark');
  if (d.lives <= 0) return bury(); d.lives--; d.down = b.down = 50; ui.msg(`${d.n} упал. ${d.lives ? `Осталось возвращений: ${d.lives}` : 'Это было последнее возвращение: в следующий раз навсегда'}`, 'bad');
}
function bury() {
  const d = own(), b = Beast.pet; Beast.lie(); st().dog = null; (st().gone ||= []).push(d.n); mood(-15); Memory.lost({ n: d.n, pro: null, day: d.day }, d.k === 'wolf' ? 'Верный волк. Дрался до конца' : 'Верный пёс. Дрался до конца', b.x, b.z); C.log(`${d.n} погиб, защищая тебя`);
  ui.dialog(d.n, `Он держался, сколько мог, и ещё немного сверх того. Больше он не встанет.\n\nУровень ${d.lv}, вместе прожито дней: ${max(0, R.S.day - (d.day || R.S.day))}. Таких больше не будет.`, [['Прощай, друг']]);
}
export function raise(k = .5) { const d = own(), b = Beast.pet; d.down = 0; if (b) b.down = 0; d.hp = maxHp() * k; }
export function feed() { const d = own(), F = ['meat', 'fish', 'can'].find(k => R.avail(k)); if (!F) return ui.msg('Кормить нечем: нужно мясо, рыба или тушёнка', 'bad'); if (d.food > 85) return ui.msg(`${d.n} сыт и смотрит на тебя с укором`); R.pay({ [F]: 1 }); d.food = min(100, d.food + (F === 'can' ? 35 : 50)); d.hp = min(maxHp(), d.hp + 25); d.love = min(40, d.love + 1); X.snd('item'); ui.msg(`${d.n} поел. Миска вылизана до блеска`, 'good'); return true; }
/** Тренировка у будки: одна ступень за уровень собаки, ступень не выше уровня будки, раз в день, за мясо */
export function train(k) {
  const d = own(), used = Object.values(d.sk).reduce((a, b) => a + b, 0), l = kl(); if (!l) return ui.msg('Нужна будка', 'bad'); if (d.trained === R.S.day) return ui.msg('На сегодня хватит: он устал, ты тоже', 'bad'); if (used >= d.lv) return ui.msg(`Сначала опыт: нужен уровень ${used + 1}`, 'bad'); if (sk(k) >= min(3, l)) return ui.msg(sk(k) >= 3 ? 'Этому он уже учит тебя' : 'Дальше нужна будка получше', 'bad'); if (!R.pay({ meat: 1 }) && !R.pay({ can: 1 })) return ui.msg('Без угощения не учится: нужно мясо или тушёнка', 'bad');
  d.sk[k] = sk(k) + 1; d.trained = R.S.day; gain(4); X.snd('bark'); ui.msg(`${d.n} выучил «${SKILLS[k][0]}», ступень ${d.sk[k]}`, 'good'); return true;
}
export function upgrade(o = ken()) { const l = (o.p.l || 1) + 1, K = KEN[l]; if (!K) return; if (!R.pay(K.cost)) return ui.msg('Нужно: ' + R.costText(K.cost), 'bad'); o.p.l = l; dress(o); if (own()) own().hp = maxHp(); X.snd('good'); R.xp(30); ui.msg(`${K.n} готова. ${K.t}`, 'good'); return true; }
export const dress = o => { const g = KIT['kennel' + (o.p.l > 1 ? o.p.l : '')]?.g; if (g && o.mesh.children[0]) o.mesh.children[0].geometry = g; };
const STATE = d => d.food <= 0 ? 'голодает' : d.food < 25 ? 'голоден' : d.food < 60 ? 'перекусил бы' : 'сыт';
export function panel() {
  const d = own(), o = ken(), at = o && dist(o, X.hero) < 7, l = kl(), nx = o && KEN[(o.p.l || 1) + 1]; if (!d) return o ? ui.dialog(KEN[o.p.l || 1].n, 'Пустая. Пёс иногда прибивается сам, а волка или бродячую собаку можно приманить: бросай мясо, пока не поверят.', [...(nx ? [[`Улучшить: ${R.costText(nx.cost)}`, () => upgrade(o)]] : []), ['Понятно']]) : null;
  ui.dialog(d.n, `${d.k === 'wolf' ? 'Волк' : 'Пёс'}, уровень ${d.lv}${d.lv < TOP ? `, опыт ${round(d.xp)} из ${need(d)}` : ''}. Здоровье ${round(d.hp)} из ${round(maxHp())}, укус ${round(bite())}, ${STATE(d)}. Возвращений осталось: ${d.lives} из ${LIVES}.\n\nУмеет: ${Object.entries(d.sk).map(([k, n]) => `${SKILLS[k][0].toLowerCase()} ${n}`).join(', ') || 'жить и радоваться'}. ${o ? `${KEN[o.p.l || 1].n}: здоровье +${l * 20}, укус +${l * 2}, учёба до ступени ${min(3, l)}.` : 'Построй будку, чтобы его учить.'}`, [
    ['Накормить', () => { feed(); panel(); }, ''], ...(at ? [...Object.entries(SKILLS).filter(([k]) => sk(k) < 3).map(([k, [n, t]]) => [`Учить «${n}»: ${t.toLowerCase()}`, () => train(k), '']), ...(nx ? [[`${nx.n}: ${R.costText(nx.cost)}`, () => upgrade(o), '']] : []), [d.stay ? 'Взять с собой' : 'Оставить у будки', () => { d.stay = !d.stay; call(); }, '']] : []), ['Закрыть']]);
}
export function cand(c, f) {
  const h = X.hero, b = Beast.pet, d = own(), calm = !X.foes.some(e => dist(e, h) < 10); if (b && d) { const q = dist(b, f); if (b.down && q < 1.8) c(q - 3, { t: `Поднять (${d.n})`, x: b.x, z: b.z, do: () => { const k = R.pay({ bandage: 1 }), t = k ? 1.2 : 2.6; X.busy(t, 'Gather', b.x, b.z); X.after(t - .1, () => { if (b.down && own() === d) { raise(k ? .7 : .35); d.love = min(40, d.love + 3); say(b, 'Лизнул руку'); } }); } }); else if (!b.down && q < 1.3 && calm) c(q + .5, d.pat !== R.S.day ? { t: `Погладить (${d.n})`, x: b.x, z: b.z, do: () => { X.busy(1.1, 'Gather', b.x, b.z); X.snd('bark'); d.pat = R.S.day; d.love = min(40, d.love + 2); mood(3); say(b, 'Настроение +3'); } } : { t: d.food < 60 ? `Накормить (${d.n})` : d.n, x: b.x, z: b.z, do: () => d.food < 60 ? feed() : panel() }); }
  if (!d) for (const q of Beast.list) if (TRUST[q.k] && q.hp > 0 && !q.pet) { const r = dist(q, f); if (r < 7 && (R.avail('meat') || q.k === 'stray' && R.avail('can'))) c(r * .2 - .5, { t: `Бросить мясо (${q.trust || 0} из ${TRUST[q.k]})`, x: q.x, z: q.z, do: () => feedWild(q) }); }
  const o = ken(); if (o && dist(o, f) < 2.2) c(dist(o, f) - 1, { t: KEN[o.p.l || 1].n, x: o.x, z: o.z, do: panel });
}
export function step(dt) {
  const d = own(), b = Beast.pet, h = X.hero; if (!d) return; d.food = max(0, d.food - dt * .035); if (d.rest && d.rest <= R.S.day) { d.rest = 0; d.down = 0; d.hp = maxHp() * .6; call(); ui.msg(`${d.n} отлежался и снова рядом`, 'good'); } if (!b) { if (!d.rest) call(); return; }
  if (b.down) { if ((b.down -= dt) <= 0) { b.down = 0; Beast.release(b); Beast.lose(); d.rest = R.S.day + 1; d.down = 0; ui.msg(`${d.n} уполз зализывать раны. Вернётся завтра`, 'bad'); } return; }
  growl -= dt; sniff -= dt; bitten -= dt; const near = X.foes.filter(e => e.hp > 0 && dist(e, b) < 1.9), safe = !near.length; if (near.length && bitten <= 0) { bitten = 1.1; if (random() < .5 + sk('guard') * .1) hurt(near.reduce((a, e) => a + (e.k?.dmg || 9), 0) * .5); } if (safe && d.food > 0) d.hp = min(maxHp(), d.hp + dt * (.6 + kl() * .4)); if (d.food <= 0) d.hp = max(maxHp() * .3, d.hp - dt * .2);
  if (growl <= 0) { const R0 = 24 + sk('nose') * 8, e = X.foes.find(e => dist(e, h) < R0 && dist(e, h) > 9 && !(e.seen > 0)); if (e) { growl = 14; X.snd('bark'); say(b, 'Р-р-р! Рядом мёртвые'); } else if (d.food < 25) { growl = 40; say(b, 'Смотрит на рюкзак. Там еда', '#ff9a7a'); } }
  if (sniff <= 0) { sniff = (110 + random() * 90) / (1 + sk('nose') * .3); if (!h.car && !b.stay && !X.zoneAt(h.x, h.z) && b.v > .5) { R.give([pick([['cloth', 2], ['ammo9', 3], ['tokens', 4], ['scrap', 3], ['can', 1], ['bandage', 1]])]); say(b, `${d.n} что-то откопал`, '#7bd06a'); gain(3); } }
}
/** Сколько урона герою пёс берёт на себя */
export const cover = () => own() && Beast.pet && !Beast.pet.down && !Beast.pet.stay && dist(Beast.pet, X.hero) < 4 ? 1 - sk('guard') * .08 : 1;
export function dawn() { const d = own(); if (!d) return; d.food = max(0, d.food - 18); if (d.food < 10) d.love = max(0, d.love - 3); if (d.food <= 0) ui.msg(`${d.n} голодает. Накорми: мясо, рыба или тушёнка`, 'bad'); }

// Новый год по календарю телефона: с 30 декабря по 8 января игра празднует вместе с игроком. Состояние S.d.feast, модели feast.py → kit46.
// Обычный зимний праздник по игровому календарю живёт в yard.js (party), здесь он же, но открыт в любое время года
import * as THREE from 'three';
import { KIT, part, mat } from './gfx.js';
import * as W from './world.js';
import * as R from './game.js';
import * as D from './data.js';
import * as ui from './ui.js';
import * as C from './city.js';
import * as Season from './season.js';
import * as Facade from './facade.js';
import * as Yard from './yard.js';
import * as Car from './car.js';

const { sin, cos, PI, hypot, random, min, max, floor, abs } = Math, dist = (a, b) => hypot(a.x - b.x, a.z - b.z), pick = L => L[random() * L.length | 0], rnd = (a, b) => a + random() * (b - a);
let X, d = null, tick = 0, blink = 0, force = null, old = null, salute = 0, boot = null, rang = 0; const lights = [], decor = new Map(); export const init = ctx => { X = ctx; };
/** Праздник включает календарь телефона; ?ng включает его для проверки */
export function on(now = new Date()) { if (force != null) return force; const m = now.getMonth(), q = now.getDate(); return m === 11 && q >= 30 || m === 0 && q <= 8 || /[?&]ng\b/.test(location.search); }
export const set = v => { force = v; }, year = (n = new Date()) => n.getFullYear() + (n.getMonth() === 11 ? 1 : 0);
const say = (t, k = '') => ui.msg(t, k), mood = n => { R.S.morale = max(0, min(100, R.S.morale + n)); }, home = () => X.homes()[0];

// ---------- украшения ----------
/** Две сетки горят по очереди: мигание не стоит ни одного нового материала */
function pair(o, A, B) { const L = [A, B].map(G => { if (!G) return null; const m = new THREE.Mesh(G, mat('lit')); o.add(m); return m; }); o.updateMatrixWorld(true); lights.push(L); return L; }
const strip = (n, x0, z0, x1, z1, y) => { const l = hypot(x1 - x0, z1 - z0), k = max(1, Math.round(l)), a = Math.atan2(-(z1 - z0), x1 - x0); return Array.from({ length: k }, (_, i) => { const t = (i + .5) / k; return [n, x0 + (x1 - x0) * t, y, z0 + (z1 - z0) * t, a, l / k]; }); };
function house(b) {
  const g = new THREE.Group(), w = b.m.w / 2 + .32, q = b.m.d / 2 + .32, y = b.m.h + (b.lift || 0) - .02, ring = n => [...strip(n, -w, q, w, q, y), ...strip(n, w, q, w, -q, y), ...strip(n, w, -q, -w, -q, y), ...strip(n, -w, -q, -w, q, y)]; pair(g, Facade.merge(ring('ny_strA')), Facade.merge(ring('ny_strB')));
  const L = strip('ny_ice', -w, q - .05, w, q - .05, y - .04), D0 = b.m.doors[0], f = D0 && abs(D0[1]) > b.m.d / 2 - .3; if (f) { const s = Math.sign(D0[1]); L.push(['ny_wreath', D0[0], 1.62, D0[1] + .14 * s, s > 0 ? 0 : PI, 1], ['ny_candle', D0[0] + (D0[2] || 1) * .5 + .45, .02, D0[1] + .4 * s, 0, 1.1]); } const G = Facade.merge(L); if (G) { const m = new THREE.Mesh(G, mat('lit')); m.castShadow = true; g.add(m); } b.obj.add(g); g.updateMatrixWorld(true); return g;
}
const geo = (n, x = 0, y = 0, z = 0, a = 0, s = 1) => Facade.merge([[n, x, y, z, a, s]]);
function thing(o) {
  const id = o.p.id, k = KIT[id] || {}, g = new THREE.Group(), top = (k.lo?.[1] || 0) + (k.sz?.[1] || 0); if (id === 'yolka') pair(g, geo('ny_treeA'), geo('ny_treeB')); else if (id === 'nygar') pair(g, Facade.merge(strip('ny_strA', -2.4, 0, 2.4, 0, 2.86)), Facade.merge(strip('ny_strB', -2.4, 0, 2.4, 0, 2.86))); else if (/^tower/.test(id)) g.add(part('ny_star', mat('lit'))).children[0].position.y = top - .15; else if (/^(monument|statue)$/.test(id)) { const m = part('z_nyhat', mat('prop')); m.scale.setScalar(2.6); m.position.y = top - .34; g.add(m); } else if (/^(fence_|swall$|wire)/.test(id)) { const l = (k.box?.[0] || 1.6) * .95, m = part('ny_tinsel', mat('prop')); m.scale.set(l, 1, 1); m.position.set(0, min(top, 1.6) - .04, .09); g.add(m); } else return null; o.mesh.add(g); g.updateMatrixWorld(true); return g;
}
function dress() {
  if (!KIT.ny_boot?.ok) return; const h = X.hero, live = new Set(); let n = 0; for (const b of W.buildings) if (b.owner === 'me' && b.obj.visible && dist(b, h) < 110) { live.add(b); const key = b.level + '|' + (b.lift || 0), q = decor.get(b); if (q?.key === key) continue; strip0(b); decor.set(b, { key, g: house(b) }); }
  for (const o of X.placed) { if (dist(o, h) > 70 || !/^(yolka|nygar|tower|monument|statue|fence_|swall|wire)/.test(o.p.id)) continue; if (/^(fence_|swall|wire)/.test(o.p.id) && ++n > 16) continue; live.add(o); const q = decor.get(o); if (q?.g?.parent) continue; const g = thing(o); if (g) decor.set(o, { g }); }
  if (d.kit === year()) for (const q of Car.rigs) { if (!R.S.cars.includes(q.s) || !q.k.mt || dist(q.s, h) > 60) continue; live.add(q); if (decor.has(q)) continue; const [ry, z1, z2, rw] = q.k.mt.roof, g = new THREE.Group(), L = n => [1, -1].flatMap(s => strip(n, s * rw * .92, z1, s * rw * .92, z2, ry + .02)); pair(g, Facade.merge(L('ny_strA')), Facade.merge(L('ny_strB'))); q.body.add(g); decor.set(q, { g }); }
  for (const k of [...decor.keys()]) if (!live.has(k)) { strip0(k); decor.delete(k); }
}
const strip0 = k => { const q = decor.get(k); if (!q?.g) return; q.g.traverse(m => { const i = lights.findIndex(L => L.includes(m)); if (i >= 0) lights.splice(i, 1); if (m.isMesh && !KIT[m.name] && m.geometry.attributes?.aLayer && !Object.values(KIT).some(p => p.g === m.geometry)) m.geometry.dispose(); }); q.g.removeFromParent(); };
const undress = () => { for (const k of decor.keys()) strip0(k); decor.clear(); lights.length = 0; };

// ---------- салют ----------
const COLS = [[1, .35, .25], [.4, .8, 1], [1, .85, .3], [.5, 1, .5], [1, .5, .95]];
function rocket() { const h = X.hero, x = h.x + rnd(-11, 7), z = h.z + rnd(-11, 7), y = X.floorY(h.x, h.z) + rnd(6, 10), col = pick(COLS); X.snd('boom', .12); for (let i = 0; i < 46; i++) X.puff(x, y, z, { life: rnd(.9, 1.7), size: .22, vy: rnd(-3, 5), spread: 10, g: 3, a: 1, col }); }
/** Настоящая полночь на телефоне: салют поверх всего, что бы ни происходило */
function clock() { const n = new Date(), m = n.getMonth(), q = n.getDate(), t = n.getHours() * 60 + n.getMinutes(); if (rang === year(n) || !(m === 0 && q === 1 && t < 4)) return; rang = year(n); salute = 45; ui.banner?.(['С Новым годом', `${n.getFullYear()}`, 'Ещё живые поздравляют ещё живых', '#ffc233']); mood(5); for (const p of X.men) if (!p.gun && dist(p, X.hero) < 30) X.float(p.x, X.floorY(p.x, p.z) + 2.3, p.z, pick(['УРА-А-А!', 'С новым!', 'Живы!', 'Ура, мать вашу!']), '#ffe7a0', 3); }

// ---------- Дед Мороз ----------
const ok = () => X.hero && !X.hero.car && !X.hero.ride && !X.inside() && !W.under(X.hero.z);
function moroz() {
  const h = X.hero; let p = null; for (let i = 0; i < 20 && !p; i++) { const a = random() * 6.28, x = h.x + sin(a) * 19, z = h.z + cos(a) * 19; if (!W.buildingAt(x, z, 1) && !W.lake(x, z)) p = { x, z }; } if (!p) return; const e = X.spawn(p.x, p.z, 'zombie_b'); if (!e) return; old = e; e.moroz = 1; e.hp0 = e.hp; d.moroz = R.S.day; const s = part('ny_sack', mat('held')); s.position.set(-.34, .62, -.36); s.scale.setScalar(1.25); e.A.obj.add(s); e.A.wear('nyhat'); say('Кто-то бредёт с мешком и бормочет стихи. Борода у него своя, походка не совсем');
}
const VERSE = ['Борода… из ваты…', 'Ёлочка… мозги…', 'Кто тут… хорошо себя вёл?..', 'Стишо-о-ок…', 'Внученька… где…'];
function walk(dt) {
  const e = old, h = X.hero; if (!e) return; if (!X.foes.includes(e) || e.hp <= 0) { if (!e.paid) burst(e); old = null; return; } if (e.hp < e.hp0) { burst(e); X.hitFoe(e, 1e5, 0); old = null; return; } e.seen = 0; e.cd = 2; e.go = dist(e, h) > 3 ? { x: h.x, z: h.z } : null; if (dist(e, h) > 75) { old = null; return; } if ((e.sp = (e.sp || 0) - dt) < 0) { e.sp = 6 + random() * 5; X.float(e.x, X.floorY(e.x, e.z) + 2.5, e.z, pick(VERSE), '#ffd9d0', 2.6); X.snd('groan', .4, e); }
}
function burst(e) { for (let i = 0; i < 90; i++) X.puff(e.x, X.floorY(e.x, e.z) + 1.2, e.z, { life: rnd(1, 2.4), size: .13, vy: rnd(1, 6), spread: 6, g: 5, a: 1, col: pick(COLS) }); X.snd('horn', .5); mood(-6); say('Мешок лопнул конфетти. На снегу валяются подарки с именами жителей. Все видели, кто это сделал: настроение −6', 'bad'); }
const POEM = [['«Маленькой ёлочке холодно зимой»', 'Он замер, шевельнул губами и допел последнюю строчку сам. Правильно.'], ['«Мороз и солнце, день чудесный»', 'Он поднял палец: «Пять… с плюсом…» Палец остался у тебя. На память.'], ['Матерную частушку', 'Он молчал долго. Потом захрипел и согнулся пополам. Ты испугался, а это он так смеётся.']];
function poem() { const e = old; ui.dialog('Дед Мороз', 'Глаза белые, тулуп в крови, а в руке список. Список на детей, и все имена вычеркнуты красиво, по линейке. Он протягивает мешок и ждёт. Кажется, нужно рассказать стих.', [...POEM.map(q => [q[0], () => { if (!old) return; e.paid = 1; const g = pick([[['medkit', 1], ['olivier', 1]], [['ammo9', 24], ['tokens', 12]], [['parts', 4], ['cheese', 2]], [['jacket', 1]], [['grenade', 2], ['berry', 5]]]); R.give(g); R.xp(60); mood(3); d.met = 1; X.snd('good'); say(q[1], 'good'); e.go = null; X.after(7, () => { if (X.foes.includes(e)) { X.kill?.(e, 1); if (X.foes.includes(e)) { X.foes.splice(X.foes.indexOf(e), 1); e.A.dispose(); } } if (old === e) old = null; }); }, '']), ['Отойти']]); }

// ---------- Снегурочка ----------
function snow() {
  d.snow = 1; const met = d.met; ui.dialog('Снегурочка', `Голубая шубка, обрез двустволки, косметика потекла ещё в ноябре. «Деда не видел? Высокий, с мешком, мёртвый. Третий год за ним хожу. Он у меня подарки раздаёт, понимаешь? Помер, а раздаёт».`, [[met ? 'Видел. Он дочитал стих до конца' : 'Не видел. Оставайся у нас', () => { const f = R.newcomers(1)[0]; Object.assign(f, { n: 'Алла Снегурочка', m: 'hero_f', job: 'free', look: { hair: 'hair_long', hairColor: '#e8d8a8', jacket: '#8ac0e8', pants: '#e8eef4', skin: '#ffffff' } }); R.join([f]); mood(4); say(met ? 'Она села на ступеньку и долго смотрела на огни. Потом спросила, где тут спят' : 'Осталась до весны. Обрез обещала держать на предохранителе', 'good'); }, 'pri'], ['Проводить к нему', () => { d.met = 2; R.give([['shells', 12], ['tokens', 20]]); R.xp(80); say('Вы нашли его у обочины. Она поправила ему бороду, сказала «с Новым годом, деда» и попросила отвернуться. Выстрел был один', ''); }], ['Дать ей чаю и не лезть', () => { mood(1); say('Чай она выпила. Чашку забрала'); }]]);
}

// ---------- гадание ----------
const WAYS = { wax: ['Воск в холодной воде', 'Вышла собака. Или Паша. Ухо одно'], cup: ['Кофейная гуща', 'Гуща сложилась в стрелку. Стрелка показывает на тебя'], shell: ['Гильза под подушкой', 'Приснилась очередь. Ты в ней первый, и это не магазин'] }, OMEN = [['good', 'К прибыли. Через три дня'], ['love', 'К гостю. Через три дня'], ['raid', 'К гостям. Многим. Через три дня'], ['fear', 'Гадалка побледнела и убрала воду. «Через три дня. Не открывай, если постучат моим голосом»']];
function fortune() { ui.dialog('Гадание', 'Тётка у ёлки разложила на табурете миску, кофейник и горсть гильз. «Первое бесплатно, — говорит она. — За второе потом сам заплатишь».', [...Object.values(WAYS).map(q => [q[0], () => { const o = pick(OMEN); d.omen = [o[0], R.S.day + 3]; d.told = R.S.day; say(`${q[1]}. ${o[1]}`); }, '']), ['Не верю']]); }
function fulfil(k) { if (k === 'good') { R.give([['tokens', 30], ['can', 4]]); say('Гадание сбылось: у порога чужой кошелёк и четыре банки', 'good'); } else if (k === 'love') { const f = R.newcomers(1)[0]; R.join([f]); say(`Гадание сбылось: пришёл гость. Зовут ${f.n}`, 'good'); } else if (k === 'raid') { R.S.raid = min(R.S.raid, R.S.day); say('Гадание сбывается. Ночью придут, и много', 'bad'); } else ui.dialog('Стук в дверь', 'Три часа ночи. Стучат вежливо, костяшкой. Голос гадалки говорит: «Открой, я забыла миску». Гадалка спит в соседнем доме, ты видишь её в окне.\n\n«Открой, — повторяет голос и начинает считать вслух твоих людей. По именам».', [['Молчать до утра', () => { R.xp(70); say('К утру голос сбился со счёта и ушёл. На двери следы ногтей. С внутренней стороны', ''); }, 'pri'], ['Открыть', () => { mood(-4); R.give([['icon', 1]]); say('Никого. На пороге миска, в ней вода и чей-то зуб. Настроение −4', 'bad'); }]]); }

// ---------- утро первого января ----------
const RUIN = ['Сломан один забор и две дружбы', 'Паша спит на крыше. Лестницы нет', 'Кто-то женился. Кто, выясняем', 'Кот в коробке. Коробка заколочена изнутри', 'Баян найден в колодце. Играет', 'На ратуше висит чужой флаг. Наш висит у чужих', 'Снеговик переехал на двадцать метров. Сам'];
function morning() { d.after = 0; const L = [...RUIN].sort(() => random() - .5).slice(0, 4), h = home(); ui.dialog('Утро первого января', `Тихо так, что слышно, как падает снег. Список разрушений:\n\n${L.map(q => '• ' + q).join('\n')}\n\nИ ещё: пропал сапог. Один. Левый. Хозяин стоит на правой ноге и смотрит на тебя с надеждой.`, [['Поищу', () => { if (!h) return; for (let i = 0; i < 40; i++) { const a = random() * 6.28, r = rnd(12, 30), x = h.x + sin(a) * r, z = h.z + cos(a) * r; if (W.buildingAt(x, z, 1) || W.lake(x, z)) continue; const m = part('ny_boot', mat('prop')); m.position.set(x, X.floorY(x, z), z); m.rotation.set(0, a, 1.2); m.scale.setScalar(1.5); X.scene.add(m); boot = { x, z, m }; return say('Следы ведут от крыльца. Одни в сапоге, другие уже нет'); } }, 'pri'], ['Доесть салат', () => { R.S.h.hun = 100; R.S.h.st = 100; mood(2); say('Вчерашний оливье. Сил прибавилось, вопросов тоже', 'good'); }]]); }

// ---------- набор «Дожили» ----------
function gift() { d.kit = year(); ui.dialog('Открытка от Паши', `На обороте накладной, печатными буквами: «Дожили! Поздравляю тебя, меня и всех, кто не на складе. Желаю патронов, супа и чтобы никто не вставал. Колпак надень, он от радиации. Наверное. П.»\n\nК открытке приколот свёрток.`, [['Развернуть', () => { R.give([['nyhat', 1], ['olivier', 3], ['tokens', 25]]); say('Гирлянда уже на твоей машине: Паша постарался ночью', 'good'); X.snd('good'); }, 'pri']]); }

// ---------- общий ход ----------
/** Можно ли гулять у ёлки: по календарю телефона раз в год */
export const party = () => on() && d && d.ny !== year() && R.S.t >= 18; export const partied = () => { if (!d) return; d.ny = year(); d.after = 1; d.guests = 6; };
export function cand(c, f) {
  if (!d || !on() || X.hero.car) return; if (old && dist(old, f) < 3 && !old.paid) c(-3, { t: 'Рассказать стих', x: old.x, z: old.z, do: poem }); if (boot && dist(boot, f) < 1.8) c(-1, { t: 'Поднять сапог', x: boot.x, z: boot.z, do: () => { boot.m.removeFromParent(); boot = null; R.xp(35); mood(2); R.give([['cloth', 3]]); say('Сапог найден. В нём спал ёж. Ёж недоволен, хозяин счастлив', 'good'); } });
  if (d.told !== R.S.day && !d.omen && R.S.t > 18) { const y = X.placed.find(o => o.p.id === 'yolka' && dist(o, f) < 4); if (y) c(1.5, { t: 'Погадать', x: y.x, z: y.z, do: fortune }); }
}
export function step(dt) {
  if (!d) return; const go = on(); Season.feast(go ? 1 : 0); if (!go) { if (decor.size) undress(); return; } if ((blink -= dt) < 0) { blink = .75; const a = floor(performance.now() / 750) % 2; for (const [A, B] of lights) { if (A) A.visible = !a; if (B) B.visible = !!a; } } walk(dt); if (salute > 0 && random() < dt * 1.7) rocket(); salute = max(0, salute - dt);
  if ((tick -= dt) > 0) return; tick = 1.2; clock(); dress(); const S = R.S, h = home(), quiet = !ui.isOpen() && document.getElementById('dlg').hidden && !X.foes.some(e => e.seen > 0); if (!quiet || !ok()) return; if (d.kit !== year() && S.q > 2) return gift();
  if (d.guests && h && dist(h, X.hero) < 40) { const e = X.spawn(h.x + rnd(-1, 1) * 26, h.z + (random() < .5 ? 24 : -24), pick(['zombie_m', 'zombie_f'])); d.guests--; if (e) { e.A.wear('nyhat'); e.go = { x: h.x, z: h.z }; } if (!d.guests) say('На шум пришли гости. В колпаках. Живых среди них нет', 'bad'); }
  if (h && d.moroz !== S.day && !old && S.t > 16 && S.t < 23 && dist(h, X.hero) < 90 && random() < .05) return moroz(); if (h && !d.snow && S.day > 2 && S.t > 17 && dist(h, X.hero) < 30 && S.d.town && random() < .03) snow();
}
export function dawn() { if (!d) return; if (d.omen && R.S.day >= d.omen[1]) { const k = d.omen[0]; d.omen = null; X.after(8, () => fulfil(k)); } if (d.after) X.after(4, morning); }
export function enter() { d = R.S.d.feast = { kit: 0, ny: 0, ...R.S.d.feast }; undress(); old = boot = null; tick = 2; salute = 0; Season.feast(on() ? 1 : 0); }
export const state = () => ({ d, old, boot, decor, lights }), acts = { moroz, poem, snow, fortune, fulfil, morning, gift, clock, rocket, dress };

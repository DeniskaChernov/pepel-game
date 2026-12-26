// Хозяйство посёлка: лес, камень и руда из настоящих деревьев и скал вокруг, сад, огород, усадьбы при домах, улицы, оружие вышек и уровни построек.
// Числа и тексты в data.js (LOCAL, CROPS, EST, PROJ, TOWERW, PUP). Кнопки только в village.js.
import * as THREE from 'three';
import { KIT, part, mat, LITE } from './gfx.js';
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as W from './world.js';
import * as ui from './ui.js';
import * as Season from './season.js';

const { hypot, sin, cos, atan2, min, max, random, floor, round, PI, abs } = Math, wrap = a => atan2(sin(a), cos(a)), pick = L => L[random() * L.length | 0];
let X; export function init(ctx) { X = ctx; }
const st = () => R.S.d.est ||= { proj: {}, pit: 0 };

// ---------- уровни построек ----------
const MUL = [1, 1.45, 2], HPM = [1, 1.6, 2.4];
export const lv = p => p.id === 'kennel' ? 1 : p.l || 1, canLift = id => !!D.PUP[id], hpOf = p => D.BUILD[p.id].hp * HPM[lv(p) - 1], mul = p => D.PUP[p.id] ? MUL[lv(p) - 1] : 1;
/** Сколько построек вида id с учётом уровней */
export const sum = id => R.S.put.reduce((a, p) => a + (p.id === id ? mul(p) : 0), 0);
export const defOf = p => (D.BUILD[p.id].def || 0) * mul(p) + (p.id === 'tower' && p.w && armed(p) ? D.TOWERW[p.w].def : 0);
/** Модель постройки: сад растёт, вышки и стены меняются с уровнем */
export const skin = p => { const id = p.id === 'orchard' ? 'orchard' + stage(p) : p.id + (p.l || ''); return KIT[id] ? id : p.id; };
export const nameOf = p => lv(p) > 1 && D.PUP[p.id] ? D.PUP[p.id][lv(p) - 2] : D.BUILD[p.id].n;
/** Цена следующего уровня растёт от цены самой постройки */
export function liftCost(p) { const l = lv(p), c = {}; for (const [k, n] of Object.entries(R.buildCost(p.id))) c[k] = max(1, round(n * (l === 1 ? 1 : 1.8))); const plus = l === 1 ? { planks: 2, scrap: 3 } : { metal: 3, parts: 1 }; for (const k in plus) c[k] = (c[k] || 0) + plus[k]; return c; }
/** Все такие же постройки того же уровня: забор улучшают не по куску, а целиком, насколько хватит */
export const twins = o => R.S.put.filter(p => p.id === o.p.id && lv(p) === lv(o.p) && R.here(p));
export function liftAll(o) { const L = twins(o); let n = 0; for (const p of L) { if (!canLift(p.id) || lv(p) > 2 || !R.pay(liftCost(p))) break; p.l = lv(p) + 1; p.hp = hpOf(p); const m = X.placed.find(q => q.p === p); if (m) X.remodel(m); n++; } if (!n) return ui.msg('Не хватает материалов', 'bad'); X.sync(); R.xp(6 * n); R.train('craft', 3); X.snd('good'); ui.msg(`Улучшено: ${n}${n < L.length ? ` из ${L.length}, дальше не хватило материалов` : ''}`, 'good'); return n; }
export function lift(o) { const p = o.p; if (!canLift(p.id) || lv(p) > 2 || !R.pay(liftCost(p))) return ui.msg('Не хватает материалов', 'bad'); p.l = lv(p) + 1; p.hp = hpOf(p); X.remodel(o); X.sync(); R.xp(12 * p.l); R.train('craft', 3); X.snd('good'); ui.msg(`${nameOf(p)}: уровень ${p.l}`, 'good'); return true; }

// ---------- добыча из того, что растёт и лежит рядом ----------
/** Деревья или камни вокруг. На чужом участке берём то, что насчитали в прошлый раз */
const around = p => { const q = D.LOCAL[p.id], L = []; for (const n of W.nodes.values()) if (n.kind === q.kind && !n.gone && R.S.gone[n.id] == null && hypot(n.x - p.x, n.z - p.z) < q.r) L.push(n); return L; };
let memo = new Map(), stamp = -1;
export function local(p) { const q = D.LOCAL[p.id]; if (!q) return { k: 1 }; const t = floor(R.S.day * 12 + R.S.t / 2); if (t !== stamp) { stamp = t; memo = new Map(); } if (R.here(p)) { if (!memo.has(p)) { memo.set(p, 1); p.near = around(p).length; } } const n = p.near ?? q.need; return { n, need: q.need, k: max(q.min, min(1, n / q.need)), why: q.n }; }
/** Сад взрослеет девять дней: саженцы, цвет, яблоки */
export const grown = p => min(1, (R.S.day + R.S.t / 24 - (p.at ??= R.S.day)) / 9), stage = p => grown(p) < .34 ? 1 : grown(p) < .95 ? 2 : 3;
export function make(p) {
  const m = D.BUILD[p.id].make; if (!m) return null; const k = mul(p) * local(p).k; if (p.id === 'orchard') { const g = grown(p); return { ...m, k: k * (g < .34 ? 0 : g < .95 ? .35 : 1) * (Season.winter() ? .15 : 1), idle: g < .34 ? 'Саженцы растут' : '' }; }
  if (p.id === 'smelter' && (R.S.stock.ore || 0) >= 1) return { ...m, inn: { ore: 8, wood: 4 }, out: { metal: 8 }, k }; return { ...m, k };
}
/** Что посажено на огородах: чем больше грядок под культурой, тем больше её за день */
export function crops() { const out = {}; let can = 0, n = 0; for (const p of R.S.put) if (p.id === 'farm') { const q = D.CROPS[p.c || 'veg'], m = mul(p); n++; can += q.food * m; for (const k in q.out) out[k] = (out[k] || 0) + q.out[k] * m; } return { food: n ? can / n : 1, out }; }

// ---------- усадьбы ----------
export const est = id => R.S.b[id]?.est || 0, isHome = b => R.kind(b.type) === 'home', estCost = l => R.less(D.EST[l].cost);
export function raise(b) { const s = R.S.b[b.id], l = est(b.id); if (!isHome(b) || l >= D.EST.length || !R.pay(estCost(l))) return ui.msg('Не хватает материалов', 'bad'); s.est = l + 1; R.xp(25 * s.est); R.S.morale = min(100, R.S.morale + 2); X.snd('good'); ui.msg(D.EST[l].ok, 'good'); return true; }
/** Прибавка всех усадеб: в день и к настроению */
export function yards() { const day = {}; let mood = 0, n = 0; for (const s of R.mine()) { const l = est(s[0]); if (!l) continue; n++; for (const q of D.EST.slice(0, l)) { mood += q.mood; for (const k in q.day) day[k] = (day[k] || 0) + q.day[k] * (Season.winter() && k !== 'egg' ? .4 : 1); } } return { day, mood: min(14, mood), n }; }

// ---------- общие дела посёлка ----------
export const proj = k => R.S.d.est?.proj?.[k] || 0, projCost = k => { const l = proj(k); return Object.fromEntries(Object.entries(D.PROJ[k].cost).map(([i, n]) => [i, round(n * [1, 1.9, 3.2][l])])); };
export function fund(k) { if (proj(k) > 2 || C.rank().i < proj(k) + 1) return; if (!R.pay(projCost(k))) return ui.msg('Не хватает материалов', 'bad'); st().proj[k] = proj(k) + 1; R.xp(40 * proj(k)); R.S.morale = min(100, R.S.morale + 3); C.log(`${D.PROJ[k].n}: ступень ${proj(k)}`); X.snd('good'); ui.msg(`${D.PROJ[k].n}: ${D.PROJ[k].st[proj(k) - 1]}`, 'good'); X.sync(); return true; }

// ---------- оружие вышек ----------
export const armed = p => { const w = D.TOWERW[p.w || 'bow']; return !w.ammo || (R.S.stock[w.ammo] || 0) >= 1; };
export const fits = (p, k) => p.id === 'tower' && !!D.TOWERW[k], armCost = k => R.less(D.TOWERW[k].cost);
export function arm(o, k) { const w = D.TOWERW[k]; if (!fits(o.p, k) || (o.p.w || 'bow') === k) return; if (w.tech && !C.tech(w.tech)) return ui.msg('Нужна технология: ' + D.TECH[w.tech].n, 'bad'); if (!R.pay(armCost(k))) return ui.msg('Не хватает материалов', 'bad'); o.p.w = k; mount(o); X.sync(); X.snd('good'); ui.msg(`${D.BUILD[o.p.id].n}: ${w.n.toLowerCase()}`, 'good'); return true; }
/** Поставить оружие на площадку */
export function mount(o) { if (o.p.id !== 'tower') return; o.top?.removeFromParent(); const w = D.TOWERW[o.p.w || 'bow'], g = o.top = new THREE.Group(); g.position.y = 4.95; if (KIT.t_mount) g.add(part('t_mount', mat('prop'))); const id = KIT[w.m] ? w.m : 'w_crossbow', m = part(id, mat(w.glow ? 'lit' : 'prop')); m.scale.setScalar(w.s || 1.5); m.position.y = .34; g.add(m); o.mesh.add(g); }
const lit = new Set();
/** Стоит ли мертвец в луче прожектора: по нему бьют больнее, сам он слепнет */
export const seen = e => lit.has(e) ? 1.4 : 1;
const fly = [], zap = (a, b) => { let p = a; for (let i = 1; i <= 4; i++) { const q = a.clone().lerp(b, i / 4); if (i < 4) q.add(new THREE.Vector3(random() - .5, random() - .5, random() - .5).multiplyScalar(.7)); X.tracer(p, q); X.puff(q.x, q.y, q.z, { life: .2, size: .5, a: .9, col: [.5, .8, 1] }); p = q; } };
/** Бросок дугой: h — высота дуги в долях пути */
function lob(a, b, h, done) { const m = part(KIT.ore ? 'ore' : 'w_molotov', mat('prop')); m.scale.setScalar(1.6); X.scene.add(m); fly.push({ m, a, b, h: a.distanceTo(b) * h * .35, t: 0, T: .5 + a.distanceTo(b) / 26, done }); }
const spent = {}; const use = (k, n) => { spent[k] = (spent[k] || 0) + n; if (spent[k] >= 1) { spent[k]--; R.S.stock[k] = max(0, (R.S.stock[k] || 0) - 1); } };
function fire(o, e, w, d) {
  const y = o.y + 5.3, a = o.p.a + o.top.rotation.y, A = new THREE.Vector3(o.x + sin(a) * .8, y, o.z + cos(a) * .8), B = new THREE.Vector3(e.x, X.floorY(e.x, e.z) + 1.1, e.z), dmg = w.dmg * [1, 1.25, 1.6][lv(o.p) - 1] * (R.perk('engineer') ? 1.3 : 1), near = (r, f) => { for (const q of [...X.foes]) if (hypot(q.x - e.x, q.z - e.z) < r && W.clear(e.x, e.z, q.x, q.z, -1)) f(q); }, hurt = (q, n) => q.man ? X.hitMan(q, n) : X.hitFoe2(q, n * seen(q)); if (w.ammo) use(w.ammo, w.use); X.snd(w.snd, min(.7, 9 / (6 + d)));
  if (/fire|boom/.test(w.k) && hypot(e.x - X.hero.x, e.z - X.hero.z) < 4) return void (o.cd = .8);   // в своих не кидаем
  if (w.k === 'fire') return lob(A, B, .7, () => { X.ignite(B.x, B.z, 2.4, 4); near(3.2, q => hurt(q, dmg)); });
  if (w.k === 'boom') return lob(A, B, 1.1, () => X.boom(B.x, B.z, 3.6, dmg, 1));
  if (w.k === 'arc') { let from = A; let n = 0; for (const q of [e, ...X.foes.filter(q => q !== e && hypot(q.x - e.x, q.z - e.z) < 5)].slice(0, 3)) { const to = new THREE.Vector3(q.x, X.floorY(q.x, q.z) + 1.2, q.z); zap(from, to); hurt(q, dmg * (1 - n++ * .25)); q.slow = max(q.slow || 0, 1.4); from = to; } return; }
  if (w.k === 'pin') { X.dart(A, B); X.after(d / 55, () => { hurt(e, dmg); if (e.hp > 0 && !e.boss) { e.slow = max(e.slow || 0, 3.5); e.cd = max(e.cd || 0, 2); } }); return; }
  (w.k === 'dart' ? X.dart : X.tracer)(A, B); hurt(e, dmg);
}
/** Вышки: каждая ищет ближайшего, до кого долетит, и доворачивает ствол */
export function step(dt) {
  for (const q of [...fly]) { q.t += dt; const k = min(1, q.t / q.T); q.m.position.copy(q.a).lerp(q.b, k); q.m.position.y += sin(k * PI) * q.h; q.m.rotation.x += dt * 9; if (k >= 1) { q.m.removeFromParent(); fly.splice(fly.indexOf(q), 1); q.done(); } }
  lit.clear(); const T = X.placed.filter(o => o.p.id === 'tower'); for (const o of T) if (o.p.w === 'light' && o.pw !== false) { const w = D.TOWERW.light; for (const e of X.foes) if (hypot(e.x - o.x, e.z - o.z) < w.r) { lit.add(e); if (!e.boss) e.slow = max(e.slow || 0, .3); } }
  for (const o of T) {
    if (!o.top) mount(o); if (abs(o.x - X.hero.x) + abs(o.z - X.hero.z) > 90) continue; const w = D.TOWERW[o.p.w || 'bow']; o.cd = (o.cd || 0) - dt; if (o.cd > .1 && !o.aim) continue; const r = w.r * (1 + (lv(o.p) - 1) * .12); let e = null, q = r; for (const f of X.foes) { const d = hypot(f.x - o.x, f.z - o.z); if (d < q && d > (w.min || 0) && f.hp > 0 && W.clear(o.x, o.z, f.x, f.z, -1)) { q = d; e = f; } } if (!e) for (const m of X.men) if (m.f === 'band' && hypot(m.x - o.x, m.z - o.z) < q) { q = hypot(m.x - o.x, m.z - o.z); e = m; }
    o.aim = e; if (!e) { o.cd = .3; o.top.rotation.y += dt * .25; continue; } const a = wrap(atan2(e.x - o.x, e.z - o.z) - o.p.a - o.top.rotation.y); o.top.rotation.y += max(-6 * dt, min(6 * dt, a)); if (o.cd > 0 || abs(a) > .2) continue; if (w.power && o.pw === false || !armed(o.p)) { o.cd = 3; if (!o.dry) { o.dry = 1; ui.msg(w.power && o.pw === false ? `Вышка: ${w.n.toLowerCase()} без тока молчит` : `Вышка молчит, на складе пусто: ${D.ITEMS[w.ammo].n.toLowerCase()}`, 'bad'); } continue; } o.dry = 0; o.cd = w.cd; if (w.dmg) fire(o, e, w, q);
  }
}

// ---------- утро ----------
/** Лесорубы валят по дереву на бригаду, каменоломня выбирает по камню: лес редеет на глазах и потом отрастает */
export function dawn() {
  const S = R.S, d = st(); if (!S.d.town) return; for (const o of X.placed) if (o.p.id === 'orchard' && o.skin !== skin(o.p)) X.remodel(o);
  for (const p of S.put) { const q = D.LOCAL[p.id]; if (!q || !R.here(p) || p.off) continue; const L = around(p); if (L.length > q.keep) { const n = L.sort((a, b) => hypot(a.x - p.x, a.z - p.z) - hypot(b.x - p.x, b.z - p.z))[0]; S.gone[n.id] = S.day; W.hideNode(n); X.felled(n); } }
  if (R.num('pit') && ++d.pit > 5 && random() < .3 && !ui.isOpen()) { d.pit = 0; X.after(4, () => ui.isOpen() ? 0 : EV[pick(Object.keys(EV).filter(k => k !== d.last))]()); }
}
const mouth = () => X.placed.find(o => o.p.id === 'pit'), res = (n, t) => ui.dialog(n, t, [['Живём дальше']]);
const crawlers = n => { const o = mouth(); if (!o) return; for (let i = 0; i < n; i++) { const p = X.free(o.x, o.z, 5); if (p) { const e = X.spawn(p.x, p.z, i % 3 ? 'zombie_m' : 'zombie_f'); if (e) e.seen = 8; } } X.snd('groan'); };
/** Что бывает под землёй */
export const EV = {
  knock() { st().last = 'knock'; ui.dialog('Из забоя стучат', 'Смена поднялась вся, по списку. Семь касок на крючках. А внизу, за крепью, кто-то стучит: три коротких, пауза, три коротких. Там глухая порода, там не может никого быть.', [['Копать на стук', () => { if (random() < .5) { crawlers(5); ui.msg('Порода осыпалась. За ней старый штрек, а в штреке прошлая смена. Девять лет без обеда', 'bad'); } else { R.join(R.newcomers(1)); R.S.d.know += 3; res('Живой', 'За стеной сидел мужик с фонарём и крысой. «Я тут от жены прятался. Что, уже можно?» Крысу он представил по имени-отчеству.'); } }], ['Завалить штрек (6 дерева)', () => { if (!R.pay({ wood: 6 })) return ui.msg('Крепить нечем. Стук стал ближе', 'bad'); R.S.morale = max(0, R.S.morale - 3); res('Тишина', 'Засыпали. Стук продолжался до вечера, потом сбился с ритма, потом перестал. На всякий случай никто не стал считать, сколько часов.'); }]]); },
  fall() { st().last = 'fall'; ui.dialog('Обвал', 'Земля вздохнула и села. Из устья рудника валит пыль, и в этой пыли орут двое.', [['Лезть самому', () => { const n = 12 + round(random() * 22); R.S.h.hp = max(5, R.S.h.hp - n); R.S.morale = min(100, R.S.morale + 6); R.xp(50); res('Вытащил обоих', `Одного за шиворот, второго по частям: каска, сапог, потом сам. Живы. Здоровье −${n}, зато теперь тебя тут слушаются молча.`); }], ['Послать людей с досками (8)', () => { if (!R.pay({ planks: 8 })) return void (bury(), ui.msg('Досок нет. Кричали ещё минут десять', 'bad')); res('Откопали', 'Через шесть часов показалась рука. Рука показала неприличный жест. Значит, жив.'); }], ['Не рисковать', bury, 'bad']]); },
  vein() { st().last = 'vein'; R.S.stock.ore = (R.S.stock.ore || 0) + 24; R.S.stock.metal = (R.S.stock.metal || 0) + 4; res('Жила', 'Кирка ударила и зазвенела. Руда пошла чёрная, тяжёлая, жирная. На складе +24 руды и 4 металла, а бригадир впервые улыбнулся. Лучше бы не улыбался: зубов там три.'); },
  meat() { st().last = 'meat'; ui.dialog('Мясной горизонт', 'На сорока метрах порода стала мягкой. Из стены торчит рукав, потом ладонь, потом целая стена ладоней. Сюда в первую зиму свозили всех, кого не успевали жечь. Часть пальцев шевелится.', [['Залить топливом и поджечь (5)', () => { if (!R.pay({ fuel: 5 })) return void (crawlers(6), ui.msg('Топлива нет. Стена полезла наружу', 'bad')); R.S.d.sick = max(0, R.S.d.sick - 1); R.S.morale = max(0, R.S.morale - 4); R.xp(60); res('Горело двое суток', 'Дым был сладкий, и все в посёлке старались об этом не говорить. Рудник снова работает. Мяса три дня никто не ел.'); }], ['Рубить их прямо в стене', () => { crawlers(8); ui.msg('Стена решила, что лучшая защита — это обед', 'bad'); }]]); },
};
function bury() { const S = R.S, f = S.folk.find(f => f.job === 'craft' && !f.story) || S.folk.find(f => !f.story && f.job !== 'mate'); S.morale = max(0, S.morale - 9); if (f) { S.folk.splice(S.folk.indexOf(f), 1); C.log(`Обвал в руднике: ${f.n}`); res('Не откопали', `${f.n} остаётся внизу. Каску повесили у входа. По ночам она слегка качается, хотя ветра под навесом нет.`); X.sync(); } }
/** Самопроверка чисел: у каждого вида из LOCAL и PUP есть постройка, у оружия — известный боеприпас */
export const check = () => [...Object.keys(D.LOCAL), ...Object.keys(D.PUP)].every(k => D.BUILD[k]) && Object.values(D.TOWERW).every(w => (!w.ammo || D.ITEMS[w.ammo]) && Object.keys(w.cost).every(k => D.ITEMS[k])) && Object.values(D.CROPS).every(q => Object.keys(q.out).every(k => D.ITEMS[k])) && D.EST.every(q => Object.keys({ ...q.day, ...q.cost }).every(k => D.ITEMS[k]));

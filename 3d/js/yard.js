// Дворы, зима и трофеи: лёд на озёрах, рыбалка, лыжи, Новый год, вещи из главарей, дворовые постройки, с которыми можно что-то сделать.
// Состояние в S.d.yd, числа и тексты в data.js. main.js зовёт enter, step, cand, dawn, pace, hit; action.js — trophy и boom
import * as THREE from 'three';
import * as W from './world.js';
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as ui from './ui.js';
import * as Capers from './capers.js';
import * as Cine from './cine.js';
import * as Season from './season.js';
import * as Fauna from './fauna.js';
import { U, KIT, part, mat } from './gfx.js';

const { hypot, sin, cos, min, max, abs, floor, random, PI } = Math, pick = L => L[random() * L.length | 0], dist = (a, b) => hypot(a.x - b.x, a.z - b.z);
let X, d; export const init = ctx => { X = ctx; };
const now = () => R.S.day * 24 + R.S.t, mood = n => { R.S.morale = max(0, min(100, R.S.morale + n)); }, has = id => R.count(id) > 0, worn = id => Object.values(R.S.d.eq).includes(id);
/** Отдых места: ключ вида «регион:что:номер» → час, когда можно снова */
const free = o => (d.use[o.key] || 0) <= now(), used = (o, h) => { d.use[o.key] = now() + h; };

// ---------- трофеи ----------
const MADE = { tr_coach: 'tshoe', tr_crane: 'thelm', tr_forge: 'ttank', tr_major: 'tvest', tr_zero: 'theart' };
/** Главарь убит: трофей падает один раз, повторный меняется на жетоны */
export function trophy(kind) { const id = 'tr_' + kind; if (!d || !MADE[id]) return; if (d.tr.includes(kind)) return R.give([['tokens', 40]]); d.tr.push(kind); R.give([[id, 1]]); X.after(2.5, () => ui.msg(`Трофей: ${D.ITEMS[id].n}. У верстака из него выйдет «${D.ITEMS[MADE[id]].n}»`, 'good')); }
let spitT = 0, beatT = 0;
/** Героя ударили: ранец литейщика отвечает огнём, сердце ноля вытаскивает с того света */
export function hit() {
  const h = X.hero, S = R.S; if (!d) return; if (worn('ttank') && spitT <= 0) { spitT = 5; X.snd('flame', .6); for (let i = 0; i < 26; i++) { const a = i / 26 * 6.283; X.puff(h.x + sin(a) * .5, X.floorY(h.x, h.z) + 1, h.z + cos(a) * .5, { life: .5, size: .5, grow: .8, vx: sin(a) * 5, vz: cos(a) * 5, vy: .4, a: .9, col: [1, .5 + random() * .3, .12] }); } for (const e of [...X.foes]) if (dist(e, h) < 3) X.hitFoe2(e, 34); }
  if (worn('theart') && beatT <= 0 && S.h.hp > 0 && S.h.hp < R.maxHp() * .3) { beatT = 90; S.h.hp = min(R.maxHp(), S.h.hp + 40); S.d.inf = min(99, (S.d.inf || 0) + 3); ui.msg('Сердце ноля ударило за тебя. Зараза +3', 'good'); X.view.shake = .2; }
}

// ---------- лёд ----------
export const onIce = q => W.ice.on > 0 && W.heightAt(q.x, q.z) < W.WATER_Y - .1 && W.inLake(q.x, q.z), thin = () => W.ice.on > 0 && Season.snow() < .95;
let crack = 0, px = 0, pz = 0, vx = 0, vz = 0; const gaps = [];
const shore = q => { for (let r = 2; r < 90; r += 2) for (let i = 0; i < 16; i++) { const x = q.x + sin(i * .393) * r, z = q.z + cos(i * .393) * r; if (!W.inLake(x, z) && W.heightAt(x, z) > W.WATER_Y + .3 && W.isFree(x, z)) return { x, z }; } return null; };
const splash = (x, z) => { X.snd('crash', .8); for (let i = 0; i < 24; i++) X.puff(x, W.WATER_Y + .2, z, { life: .9, size: .16, vy: 4, spread: 4, g: 10, a: .8, col: [.75, .88, .95] }); };
function gap(x, z, r) { const m = new THREE.Mesh(new THREE.CircleGeometry(r, 11).rotateX(-PI / 2), new THREE.MeshStandardMaterial({ color: '#0b1a20', roughness: .15 })); m.position.set(x, W.WATER_Y + .03, z); X.scene.add(m); gaps.push({ x, z, r, m, t: 60 }); if (gaps.length > 8) gaps.shift().m.removeFromParent(); splash(x, z); }
export function plunge() {
  const h = X.hero, S = R.S, p = shore(h); gap(h.x, h.z, 1.3); crack = 0; if (!p) return; h.x = p.x; h.z = p.z; h.kx = h.kz = 0; vx = vz = 0; S.h.hp = max(6, S.h.hp - 24); S.h.st = 0; S.h.hun = max(5, S.h.hun - 15); d.wet = now() + 3; X.view.shake = .5; ui.msg('Провалился! Вылез на берег мокрый и злой. Грейся у костра', 'bad');
}
/** Взрыв на льду топит всех вокруг */
export function boom(x, z, r) { if (!d || !onIce({ x, z })) return; gap(x, z, r * .8); for (const e of [...X.foes]) if (!e.boss && dist(e, { x, z }) < r * .8 + 1 && onIce(e)) X.hitFoe2(e, 1e4); if (dist(X.hero, { x, z }) < r * .8 && !X.hero.car) plunge(); }
/** Множитель шага: лыжи любят снег, на льду разъезжаются ноги */
export function pace() { const h = X.hero; if (!d) return 1; const wet = d.wet > now() ? .85 : 1; if (R.S.d.eq.feet !== 'skis') return wet; return wet * (U.uSeason.value.y > .5 && W.ground(h.x, h.z).road < .3 && !onIce(h) && !W.buildingAt(h.x, h.z) ? 1.45 : .8); }
function iceStep(dt) {
  const h = X.hero, lvl = W.FAR?.sea ? 0 : Season.snow(); U.uIce.value = lvl; W.ice.on = lvl > .6 ? 1 : 0; for (const g of [...gaps]) if ((g.t -= dt) < 0 || !W.ice.on) { g.m.removeFromParent(); gaps.splice(gaps.indexOf(g), 1); }
  const mx = (h.x - px) / dt, mz = (h.z - pz) / dt, v = hypot(mx, mz), ice = !h.car && !h.ride && v < 20 && onIce(h); px = h.x; pz = h.z; if (!ice) { crack = max(0, crack - dt); vx = vz = 0; } else {
    if (v < .4 && hypot(vx, vz) > 1.6) { h.kx = (h.kx || 0) + vx * 1.5; h.kz = (h.kz || 0) + vz * 1.5; vx = vz = 0; } else { vx = mx; vz = mz; } if (gaps.some(g => dist(g, h) < g.r * .75)) return plunge();
    if (thin()) { const was = floor(crack / 2); crack += dt * (v > 3.1 ? 1.7 : v > .5 ? .5 : .15); if (floor(crack / 2) > was) { X.snd('crash', .25); X.float(h.x, W.WATER_Y + 2.2, h.z, ['крр…', 'КРРРАК', 'хрусть!'][min(2, was)], '#cfe8f4'); if (!was) ui.msg('Лёд тонкий. Иди шагом или возвращайся', 'bad'); } if (crack > 7) return plunge(); }
  }
}

// ---------- рыбалка ----------
let fish = null; const holes = []; export const fishing = () => fish;
/** Вода рядом с точкой: летом с берега, зимой только из лунки */
const water = q => { for (let i = 0; i < 8; i++) { const x = q.x + sin(i * .785) * 2.6, z = q.z + cos(i * .785) * 2.6; if (W.heightAt(x, z) < W.WATER_Y - .1 && W.inLake(x, z)) return { x, z }; } return null; };
export function cast(o) { const h = X.hero; h.a = Math.atan2(o.x - h.x, o.z - h.z); fish = { ...o, hx: h.x, hz: h.z, t: 2 + random() * 5, bite: 0 }; fish.sp = Fauna.hooked(fish); h.A.hold('rod'); h.A.do('Gather', { full: true }); X.puff(o.x, W.WATER_Y + .1, o.z, { life: .8, size: .3, grow: .8, a: .5, col: [.8, .9, 1] }); }
export function reel(quiet) {
  const f = fish; if (!quiet && f.bite > 0 && f.sp === 'catfish' && (f.tug || 0) < 3) return void Fauna.pull(f); fish = null; X.rehold(); if (quiet) return; if (!f.bite) return ui.msg(pick(['Рано дёрнул. Рыба ржёт', 'Пусто. Терпение, рыбак']), ''); X.hero.A.do('Gather', { full: true }); splash(f.x, f.z);
  let r = random() * 100; const c = D.CATCH.find(q => (r -= q[1]) < 0) || D.CATCH[0]; R.train('survival', 5); if (c[0] === 'dead') { const e = X.spawn(f.hx + 1.5, f.hz, 'zombie_m', null, D.DEAD.drown ? 'drown' : null); e.seen = 9; return ui.msg('Клюнул утопленник. Он не в настроении', 'bad'); } if (c[0] === 'fish') { if (Fauna.pull(f)) return; const n = D.FISH[f.sp].get[0][1]; d.fish = (d.fish || 0) + n; if (f.sp === 'perch' && (f.row || 0) < 2) X.after(1.1, () => { if (fish || hypot(X.hero.x - f.hx, X.hero.z - f.hz) > .7 || X.hero.car) return; cast(f); fish.row = (f.row || 0) + 1; fish.sp = 'perch'; fish.t = .8; }); return; } R.give([[c[0], c[2]]]); ui.msg(c[3], 'good');
}
function fishStep(dt) {
  const f = fish, h = X.hero; if (!f) return; if (hypot(h.x - f.hx, h.z - f.hz) > .7 || h.car || R.S.h.hp <= 0 || X.foes.some(e => dist(e, h) < 6 && e.seen > 0)) { reel(1); return; }
  if (f.bite > 0) { Fauna.thrash(f, dt); if (random() < dt * 14) X.puff(f.x, W.WATER_Y + .1, f.z, { life: .5, size: .2, vy: 1.5, spread: 1, g: 5, a: .7, col: [.8, .9, 1] }); if ((f.bite -= dt) <= 0) { f.bite = 0; f.t = 2.5 + random() * 5; ui.msg('Сорвалась', ''); } } else if ((f.t -= dt) <= 0) { f.bite = f.sp === 'carp' ? 1.1 : 1.5; X.snd('drip', 1); X.float(f.x, W.WATER_Y + 1.6, f.z, 'КЛЮЁТ!', '#ffd98a', 1.3); }
}

// ---------- дворы ----------
let grandpa = null, dedos = [];
const once = (o, f, h = 1e6) => () => { if (!free(o)) return; used(o, h); X.busy(1.2, 'Gather', o.x, o.z); X.after(1.1, f); };
/** Что можно сделать с вещью: подпись и действие. Работает и для найденных, и для построенных */
const USE = {
  pump: o => ['Качать воду', once(o, () => { R.give([['water', 3]]); R.S.h.thi = 100; }, 8)],
  chess: o => ['Сыграть в шахматы', () => { const bet = 8; ui.dialog('Партия', `«Садись, молодёжь. Белые ходят, чёрные проигрывают. Ставка ${bet} жетонов, чтобы не скучно».`, [...D.CHESS.map(([t, p, win, lose]) => [t, () => { if (!R.pay({ tokens: bet })) return ui.msg('Дед на слово не верит. Нужны жетоны', 'bad'); used(o, 20); const ok = random() < p + (R.S.sk.leader || 0) * .04; if (ok) { R.give([['tokens', bet * 2 + 4]]); R.xp(25); } mood(ok ? 1 : 0); ui.dialog(ok ? 'Мат' : 'Мат, но тебе', ok ? win : lose); }, '']), ['Я только посмотреть']]); }],
  carpet: o => ['Выбить ковёр', once(o, () => { const h = X.hero; h.noise = 22; X.snd('hit'); for (let i = 0; i < 22; i++) X.puff(o.x, W.heightAt(o.x, o.z) + 1.4, o.z, { life: 1.8, size: .5, grow: 1, vy: .4, spread: 2.4, a: .4, col: [.6, .55, .45] }); R.train('vitality', 6); if (random() < .35) R.give([['tokens', 3 + floor(random() * 6)]]); ui.msg(pick(D.CARPET), ''); }, 20)],
  laundry: o => [o.mine ? 'Снять бельё' : 'Стащить бельё', once(o, () => { R.give([['cloth', o.mine ? 1 : 3]]); ui.msg(o.mine ? 'Сухое. Почти чистое' : 'Трусы в горошек теперь твои. Хозяин не против, хозяин за углом, без головы', 'good'); }, o.mine ? 24 : 1e6)],
  sandbox: o => ['Копать в песке', once(o, () => { const q = random(); q < .5 ? R.give([['tokens', 4 + floor(random() * 8)]]) : q < .75 ? R.give([['scrap', 3]]) : ui.msg('Ты откопал пластмассового солдатика. Он смотрит на тебя как на старшего по званию', ''); if (o.mine) mood(1); }, o.mine ? 48 : 1e6)],
  rocketgym: o => ['Залезть наверх', once(o, () => { const L = Object.entries(W.PLACES).filter(([k, p]) => !R.S.seen.includes(k) && hypot(p[0] - o.x, p[1] - o.z) < 220); for (const [k] of L) { R.S.seen.push(k); R.xp(10); } mood(1); ui.msg(L.length ? `Сверху видно всё. Открыто мест: ${L.length}` : 'Поехали! Никуда не поехали. Но настроение поднялось', 'good'); }, 24)],
  dovecote: o => ['Голуби', () => ui.dialog('Голубятня', 'Голуби смотрят на тебя одним глазом. Каждый. Одновременно.', [['Отправить письмо соседям', () => { used(o, 72); const L = R.S.d.con; if (!L.length) { R.S.d.know += 3; return ui.msg('Писать пока некому. Голубь принёс чужую газету: знания +3', 'good'); } const k = pick(L); R.S.rel[k] = min(100, (R.S.rel[k] || 0) + 6); ui.msg(`Голубь долетел: ${D.CONTACTS[k].n}, отношения +6`, 'good'); }, 'pri'], ['Суп', () => { used(o, 72); R.give([['meat', 3]]); mood(-2); ui.msg('Остальные голуби всё видели', 'bad'); }, 'bad'], ['Пусть живут']])],
  shellbox: o => ['Обыскать ракушку', once(o, () => R.give([['parts', 2 + floor(random() * 3)], ['scrap', 5], ...(random() < .5 ? [['fuel', 3]] : [['metal', 2]])]))],
  monument: o => has('cone') || worn('cone') || o.mine ? ['Постоять у памятника', once(o, () => { mood(1); ui.msg(pick(['Директор молчит. При жизни он тоже не отвечал', 'Минута молчания. На сороковой секунде чихнул']), ''); }, 24)] : ['Снять конус', once(o, () => { R.give([['cone', 1]]); ui.msg('Под конусом оказался такой же конус. Памятник непобедим', 'good'); })],
  atm: o => ['Пнуть банкомат', () => { X.hero.A.do('Swing', { full: true }); X.hero.noise = 30; X.snd('crash', .5); const n = d.kick = (d.kick || 0) + 1; if (random() < .13) { used(o, 1e6); R.give([['tokens', 18 + floor(random() * 20)]]); return ui.msg(`Сдался с ${n}-го пинка! Лучший банковский день за девять лет`, 'good'); } ui.msg(pick(D.ATM), ''); }],
  grill: o => ['Жарить шашлык', () => { const n = min(4, R.count('meat')); if (!n) return ui.msg('Нужна дичь. Шампуры уже скучают', 'bad'); R.take('meat', n); X.busy(1.6, 'Gather', o.x, o.z); X.after(1.5, () => { R.give([['roast', n]]); X.hero.noise = 12; ui.msg('Запах на весь район. Мертвецы тоже любили шашлык', 'good'); }); }],
  tram: o => ['Обыскать трамвай', once(o, () => { R.give(R.roll(D.LOOT.home, 2.2)); const p = X.free(o.x, o.z, 6); if (p) { const e = X.spawn(p.x, p.z, 'zombie_f'); e.seen = 9; X.float(e.x, X.floorY(e.x, e.z) + 2.1, e.z, 'Ваш билет?', '#ffd98a', 2.2); } })],
  snowman: o => ['Дать в морковку', once(o, () => { if (!o.mine && random() < .3) { const e = X.spawn(o.x + 1, o.z, 'zombie_m', null, D.DEAD.frost ? 'frost' : null); e.seen = 9; ui.msg('Внутри снеговика кто-то был', 'bad'); } else { mood(1); ui.msg('Снеговик всё понял', 'good'); } }, 24)],
  sled: o => ['Разобрать мешки', once(o, () => R.give([['can', 3], ['cloth', 2], ['veg', 4]]))],
  snowfort: o => ['Играть в снежки', once(o, () => { mood(2); R.S.h.st = 100; ui.msg('Крепость взята. Потерь нет, снег за шиворотом', 'good'); }, 20)],
  yolka: o => [canParty() ? 'Встречать Новый год' : 'Ёлка', () => canParty() ? party(o) : ui.msg(Season.winter() ? d.ny === year() ? 'В этом году уже гуляли. До сих пор находят салат' : 'Праздник начинается после шести вечера' : 'До зимы далеко. Но ёлка стоит, ёлка верит', '')],
};
/** Городское ставим у многоэтажек, дачное у домиков */
const CITY = { flats: 1, panel: 1, town: 1, hall: 1, school: 1, shop: 1, clinic: 1 }, HOME = { house: 1, brickhouse: 1, dacha: 1, villa: 1, town: 1 }, URBAN = 'tram atm rocketgym monument chess shellbox', SETS = [['tram', 6], ['chess', 1.8], ['rocketgym', 1.6], ['carpet', 1.7], ['shellbox', 3], ['laundry', 2.5], ['pump', 1], ['sandbox', 1.9], ['monument', 1.8], ['atm', 1], ['dovecote', 1.6], ['laundry', 2.5], ['shellbox', 3], ['carpet', 1.7], ['grill', 1], ['atm', 1], ['pump', 1], ['laundry', 2.5]], COLD = [['snowfort', 2.6], ['snowman', 1], ['sled', 1.4], ['snowman', 1], ['snowman', 1]];
let wintry = false;
function yards() {
  const all = W.buildings.filter(b => !b.owner && !W.under(b.z)); if (!all.length) return; const by = T => { const L = all.filter(b => T[b.type]); return L.length ? L : all; }, big = by(CITY), low = by(HOME); const w = Season.snow() > .6; wintry = w;
  [...SETS, ...(w ? COLD : [])].forEach(([id, r], i) => { const A = URBAN.includes(id) ? big : low, b = A[i * 7 % A.length], a = i * 2.4, o = Capers.put(id, b.x + sin(a) * (b.R + r + 2), b.z + cos(a) * (b.R + r + 2), r, { dec: 1 }); if (o) { o.key = `${W.REG}:${id}:${i}`; o.yard = 1; } });
}
export function enter() {
  d = R.S.d.yd = { use: {}, tr: [], ny: -1, wet: 0, ...R.S.d.yd }; for (const k in d.use) if (d.use[k] < now()) delete d.use[k]; fish = null; grandpa = null; crack = 0; px = X.hero.x; pz = X.hero.z; for (const g of gaps) g.m.removeFromParent(); gaps.length = 0; for (const o of holes) o.m.removeFromParent(); holes.length = 0;
  for (const k of Object.keys(R.S.d.bosses)) if (MADE['tr_' + k] && !d.tr.includes(k)) trophy(k);                     // старым сохранениям: трофеи за уже убитых
  if (!W.FAR?.sea) W.LAKES.forEach(([x, z, r, k], i) => { for (let j = 0; j < 2; j++) for (let q = .5; q > .05; q -= .12) { const a = i * 1.7 + j * 2.6, p = { x: x + sin(a) * r * q / k, z: z + cos(a) * r * q }; if (W.heightAt(p.x, p.z) < W.WATER_Y - .3 && W.inLake(p.x, p.z)) { const m = part('icehole', mat('prop')); m.position.set(p.x, W.WATER_Y + .02, p.z); m.rotation.y = a; X.scene.add(m); holes.push({ ...p, m }); break; } } });
  yards(); iceStep(.03);
}
let slow = 0;
export function step(dt) {
  if (!d) return; spitT -= dt; beatT -= dt; iceStep(dt); fishStep(dt); if ((slow -= dt) > 0) return; slow = .5; const h = X.hero; for (const o of holes) o.m.visible = W.ice.on > 0 && dist(o, h) < 95;
  if (thin()) for (const e of [...X.foes]) if (!e.boss && onIce(e) && random() < .12) { gap(e.x, e.z, 1.1); X.hitFoe2(e, 1e4); }
  const o = Capers.places().find(o => o.id === 'chess'), D0 = o ? dist(o, h) : 1e9; if (D0 < 40 && !grandpa) { grandpa = X.man({ model: 'hero_m', look: { hair: 'hair_short', hairColor: '#d8d4cc', beard: 1, jacket: '#5a5a4a', pants: '#3a3a3a' }, x: o.x + sin(o.a) * 1.35, z: o.z + cos(o.a) * 1.35, f: 'free', n: 'Дед Митяй', stay: 1, safe: 1 }); grandpa.a = o.a + PI; } if (grandpa && D0 > 60) { X.drop(grandpa); grandpa = null; }
}
export function cand(c, f) {
  if (!d) return; const h = X.hero; if (h.car || h.ride) return; if (fish) return c(-6, { t: fish.bite > 0 ? 'ПОДСЕКАЙ!' : 'Вытащить', x: fish.x, z: fish.z, do: () => reel() });
  for (const o of Capers.places()) if (o.yard && abs(o.x - f.x) < 12 && dist(o, f) < o.r + 1.1 && (free(o))) { const [t, go] = USE[o.id](o); c(dist(o, f) - o.r + .3, { t, x: o.x, z: o.z, do: go }); }
  for (const p of X.placed) if (USE[p.p.id] && dist(p, f) < p.half + 1.3) { const o = { x: p.x, z: p.z, id: p.p.id, mine: 1, key: `p:${p.p.id}:${p.x | 0}:${p.z | 0}` }; if (!free(o)) continue; const [t, go] = USE[o.id](o); c(dist(p, f) - p.half + .2, { t, x: p.x, z: p.z, do: go }); }
  if (W.ice.on) { for (const o of holes) if (dist(o, f) < 2.4) c(dist(o, f) - 1.6, { t: 'Рыбачить', x: o.x, z: o.z, do: () => has('rod') ? cast(o) : ui.msg('Нужна удочка: 3 дерева и ткань, Крафт', 'bad') }); } else if (has('rod')) { const p = water(h); if (p) c(1.2, { t: 'Рыбачить', x: p.x, z: p.z, do: () => cast(p) }); }
}

// ---------- Новый год ----------
const year = () => floor((R.S.day - 1) / 28); export const canParty = () => X.feast.party() || Season.winter() && d.ny !== year() && R.S.t >= 18;
const GIFT = [['skis', 1], ['uha', 3], ['medkit', 2], ['beanie', 1], ['ammo9', 40]];
export function party(o) {
  const S = R.S, n = S.folk.length; ui.dialog('Новый год', `Кто-то достал гирлянду, кто-то гармонь, кто-то лежит в салате, хотя праздник ещё не начался. Жителей: ${n}. Как гуляем?`, [
    [`По-человечески: салат, 8 консервов`, () => go({ can: 8 }, 14, 'Ели, пели, плакали. Как раньше. Почти.'), 'pri'], [`Всем подарки: ${10 + n * 2} жетонов`, () => go({ tokens: 10 + n * 2 }, 20, 'Каждому по свёртку. Паша получил носки. Паша счастлив: носков было два.'), ''],
    ['Речь и чай', () => go({}, 6, 'Ты сказал: «Я устал, но я не ухожу». Аплодировали стоя, сидеть было холодно.'), ''], ['Позже']]);
  const go = (cost, m, t) => {
    if (!R.haul(cost)) return ui.msg('Нужно: ' + R.costText(cost), 'bad'); X.feast.on() ? X.feast.partied() : d.ny = year(); const at = () => [o.x, o.z], L = [0, 1, 2, 3, 4, 5, 6].map(i => { const a = i / 7 * 6.283, f = i % 2; return { m: f ? 'hero_f' : 'hero_m', look: { hair: f ? 'hair_bob' : 'hair_short', hairColor: ['#2a2019', '#8a5a34', '#c8c4bc'][i % 3], jacket: ['#a8342a', '#3f6a94', '#5a7a4a', '#c8963a'][i % 4], pants: '#3a3a44' }, hat: i % 3 ? 'beanie' : '', x: o.x + sin(a) * 3.4, z: o.z + cos(a) * 3.4, a: a + PI, mv: 'Dance' }; });
    const salute = () => { if (random() > .06) return; const x = o.x + random() * 16 - 8, z = o.z + random() * 16 - 8, y = W.heightAt(o.x, o.z) + 9 + random() * 4, col = pick([[1, .4, .3], [.4, .8, 1], [1, .85, .3], [.5, 1, .5]]); X.snd('boom', .12); for (let i = 0; i < 26; i++) X.puff(x, y, z, { life: 1.3, size: .22, vy: 0, spread: 9, g: 3, a: 1, col }); };
    Cine.play([{ t: 5, a: [0, 0, 15, 40, 14, 2.4], b: [0, 0, 12, 70, 12, 2.8], at, hour: 23.8, sub: 'Новый год', cap: 'Десять… девять… Часы стояли с самой катастрофы, поэтому считали трижды.', cast: L, step: salute, start: () => X.snd('horn', .2) }, { t: 6, a: [0, 0, 9, 110, 10, 2.2], b: [0, 0, 11, 150, 16, 3.4], at, hour: 23.9, cap: t, cast: L, step: salute }], () => { mood(m); for (const f of S.folk) f.fr = min(100, (f.fr || 0) + 6); R.xp(120); const g = pick(GIFT.filter(([id]) => id !== 'skis' || !has('skis') && !worn('skis'))); R.give([g]); ui.dialog('Под ёлкой', `Настроение +${m}. Для тебя тоже лежит свёрток с надписью «Главному, не потеряй»: ${D.ITEMS[g[0]].n.toLowerCase()}${g[1] > 1 ? ' ×' + g[1] : ''}.`); });
  };
}
export function dawn() {
  if (!d) return; if (Season.snow() > .6 !== wintry) { Capers.unyard(); yards(); } if (!Season.winter() || W.FAR || !R.S.d.town) return; const i = (R.S.day - 1) % Season.LEN;
  if (i === 1) ui.dialog('Скоро Новый год', 'Паша вырезает снежинки из накладных. «Командир, а давай по-людски? Ёлку поставим, раздел „Красота“. Вечером соберёмся, после шести. А то буран на носу, помирать, так с салатом».', [['Будет ёлка'], ['Открыть стройку', () => ui.open('build', 'Красота')]]); if (i === 0) ui.msg('Озёра встали. Первый и последний день зимы лёд тонкий', '');
}

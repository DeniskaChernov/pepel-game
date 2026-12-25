// Глубокие механики: грибница, пеплопад, заражение, привычки и приспособление мертвецов, судьбы жителей, поезд, слухи, войны фракций, исследования, наследие.
import * as THREE from 'three';
import { U, KIT, part, mat } from './gfx.js';
import * as W from './world.js';
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as Capers from './capers.js';
import * as ui from './ui.js';
import * as Blaze from './blaze.js';

const { sin, cos, PI, max, min, hypot, floor, random, round, abs } = Math, pick = a => a[floor(random() * a.length)], dist = (a, b) => hypot(a.x - b.x, a.z - b.z), clamp = (v, a, b) => max(a, min(b, v));
let X, d, S; const objs = new Map(), burn = [], now = () => S.day * 24 + S.t; export let ash = 0, inMyc = 0; export const isAsh = () => !!d?.now;
export function init(ctx) { X = ctx; }

// ---------- ветер ----------
/** Ветер считается от времени игры, хранить нечего. v от .25 до 1 */
export function wind() { if (!d) return { x: 0, z: 0, v: 0, a: 0 }; const t = now(), a = t * .11 + sin(t * .19) * 1.7, v = .25 + .75 * abs(sin(t * .083 + 2)); return { x: sin(a) * v, z: cos(a) * v, v, a }; }

// ---------- грибница ----------
const wild = () => d.nodes.filter(n => !n.tame); export const tamed = () => (R.S.d.nodes || []).filter(n => n.tame).length;
const TAME = { sample: 3, water: 10 }, TOLL = 8;
/** Узел на своей земле: договориться, накормить или сжечь */
function pact(n) {
  const burnIt = [R.count('flask') ? 'Поджечь' : 'Поджечь (нужна огнесмесь)', () => R.count('flask') ? throwFire(n) : ui.msg('Огнесмесь: топливо и ткань, вкладка «Крафт»', 'bad')];
  if (n.tame) return ui.dialog('Приручённый узел', `Он светится тёплым и кормит твои грядки: еды с полей больше на 20%. Раз в неделю ему нужны ${TOLL} банок со склада. Сыт ещё дней: ${max(0, 7 - S.day + n.fed)}.`, [['Накормить сейчас', () => { if (!R.pay({ can: TOLL })) return ui.msg(`Нужно ${TOLL} банок тушёнки`, 'bad'); n.fed = S.day; ui.msg('Узел тихо гудит', 'good'); }], burnIt, ['Отойти']]);
  ui.dialog('Узел у порога', `Он пустил корни на твоей земле. Можно выжечь, а можно договориться: образцы его же спор и вода приучат его к твоему голосу. Он станет кормить поля, но раз в неделю попросит еды. Забудешь, и он вспомнит, кто он.\n\nНужно: ${R.costText(TAME)}`, [['Приручить', () => { if (!R.pay(TAME)) return ui.msg('Нужно: ' + R.costText(TAME), 'bad'); n.tame = 1; n.fed = S.day; n.r = min(n.r, 9); sync(); R.xp(60); X.snd('good'); ui.msg('Узел приручён', 'good'); }], burnIt, ['Отойти']]);
}
function tollDawn() { for (const n of d.nodes) if (n.tame && S.day - n.fed >= 7) { if ((S.stock.can || 0) >= TOLL) { S.stock.can -= TOLL; n.fed = S.day; ui.msg(`Приручённый узел съел ${TOLL} банок со склада`); } else { n.tame = 0; n.r += 5; S.morale = max(0, S.morale - 8); ui.msg('Голодный узел одичал!', 'bad'); for (let i = 0; i < 4; i++) X.spawn(n.x + sin(i * 1.6) * 8, n.z + cos(i * 1.6) * 8, 'zombie_m').seen = 8; } } }
function freeSpot(x, z, r = 12) { for (let i = 0; i < 40; i++) { const a = i * 2.4, q = r * Math.sqrt(i / 40), p = { x: x + sin(a) * q, z: z + cos(a) * q }; if (abs(p.x) < W.HALF - 20 && abs(p.z) < W.HALF - 20 && W.isFree(p.x, p.z, .2) && !W.buildingAt(p.x, p.z, 3) && W.heightAt(p.x, p.z) > W.WATER_Y + .5) return p; } return null; }
export function enter() {
  S = R.S; d = S.d; if (!d.nodes) { d.nodes = []; for (const [x, z, r] of W.FAR ? W.FAR.nodes : [[212, -172, 15], [126, -192, 14], [146, -100, 12], [222, -58, 11], [16, -84, 10]]) { const p = freeSpot(x, z); if (p) d.nodes.push({ ...p, r, hp: 100 }); } }
  if (!d.far && !W.FAR) { d.far = 1; for (const [x, z, r] of [[400, -300, 14], [446, 112, 12], [404, 388, 16], [296, 292, 12], [-330, 420, 12], [-300, -262, 10], [64, 236, 13], [-270, 176, 10]]) { const p = freeSpot(x, z); if (p) d.nodes.push({ ...p, r, hp: 100 }); } }
  sync(); if (!W.FAR) makeTrain(); if (d.ghost) ghostSpawn();
}
export function sync() { for (const [n, o] of objs) if (!d.nodes.includes(n)) { o.m.removeFromParent(); W.removeCollider(o.c); objs.delete(n); } for (const n of d.nodes) if (!objs.has(n)) { const m = new THREE.Group(), k = part('myc', mat('lit')); m.add(k); for (let i = 0; i < 4; i++) { const s = part('myc_s', mat('lit')), a = i * 1.7 + n.x, q = 3.2 + i * 1.5; s.position.set(sin(a) * q, W.heightAt(n.x + sin(a) * q, n.z + cos(a) * q) - W.heightAt(n.x, n.z), cos(a) * q); s.rotation.y = a * 3; s.scale.setScalar(.7 + (i % 3) * .3); m.add(s); } m.position.set(n.x, W.heightAt(n.x, n.z), n.z); m.rotation.y = n.x; X.scene.add(m); for (const t of W.nodes.values()) if (t.kind === 'tree' && !t.gone && dist(t, n) < 6) { W.hideNode(t); S.gone[t.id] = S.day; } objs.set(n, { m, c: W.addCollider({ x: n.x, z: n.z, r: 1.2 }) }); }
  nearMyc(); d.sick = d.nodes.filter(n => !n.tame && ( X.zoneAt(n.x, n.z) === 'me' || [0, 1, 2, 3].some(i => X.zoneAt(n.x + sin(i * PI / 2) * n.r * .8, n.z + cos(i * PI / 2) * n.r * .8) === 'me'))).length; }
/** В шейдер земли уходят 24 ближайших узла */
function nearMyc() { const L = d.nodes.length > 24 ? [...d.nodes].sort((a, b) => dist(a, X.hero) - dist(b, X.hero)).slice(0, 24) : d.nodes; W.mycN.value = L.length; L.forEach((n, i) => W.myc.value[i].set(n.x, n.z, n.r, 0)); }
export const mycAt = (x, z) => { let k = 0; for (const n of d?.nodes || []) if (!n.tame) k = max(k, 1 - hypot(x - n.x, z - n.z) / n.r); return k > 0 ? k : 0; };
function grow() {
  if (d.end === 'cure' || d.end === 'burn') return; const slow = d.res > 3 ? .5 : 1; for (const n of wild()) { n.r = min(24, n.r + 1.1 * slow); n.hp = 100; if (d.res > 3 && (R.mine().some(s => hypot(s[2] - n.x, s[3] - n.z) < 40))) { d.nodes.splice(d.nodes.indexOf(n), 1); ui.msg('Узел у твоих границ отмер', 'good'); } }
  if (wild().length && d.nodes.length < 44 && random() < (.5 + min(.35, S.day * .02)) * slow) { const n = pick(d.nodes), a = random() < .7 ? wind().a + random() * 2 - 1 : random() * 6.28, q = 30 + random() * 14, p = freeSpot(n.x + sin(a) * q, n.z + cos(a) * q); if (p && !d.nodes.some(m => dist(m, p) < 22) && !(X.zoneAt(p.x, p.z) === 'me' && R.town().def > 25) && hypot(p.x + 172, p.z + 148) > 45) { d.nodes.push({ ...p, r: 7, hp: 100 }); ui.msg('Грибница пустила новый узел', 'bad'); } } sync();
}
function nodeDead(n) { d.nodes.splice(d.nodes.indexOf(n), 1); d.burnt++; sync(); R.give([['sample', 1 + floor(random() * 2) + (n.r > 16 ? 1 : 0)]]); R.xp(45); ui.msg('Узел выжжен, земля оживает', 'good'); for (const f of Object.keys(S.rel)) if (f !== 'gar') S.rel[f] = min(100, S.rel[f] + 2); R.check(); }

// ---------- огонь ----------
export function throwFire(node) { const h = X.hero, t = node ? null : X.aim(9), a = h.a, q = t ? min(9, dist(h, t)) : 5.5, n = node ? [node] : d.nodes.map(n => [n, dist(n, h)]).filter(n => n[1] < 11).sort((a, b) => a[1] - b[1])[0]; let x = h.x + sin(a) * q, z = h.z + cos(a) * q; if (t) { x = t.x; z = t.z; } else if (n) { x = n[0].x; z = n[0].z; h.a = Math.atan2(x - h.x, z - h.z); } R.take('flask', 1); h.A.do('Swing', { speed: 1.2 }); X.snd('swing'); X.after(.55, () => ignite(x, z)); }
export function ignite(x, z, r = 2.9, t = 6.5, gen = 0) { burn.push({ x, z, r, t, gen, jump: t * (.35 + random() * .3), y: X.floorY(x, z) }); X.snd('crash', .5); X.hero.noise = max(X.hero.noise, 18); }
function fires(dt) {
  for (const b of burn) if (random() < dt * .3) { const q = W.buildingAt(b.x, b.z, 1.4); if (q?.owner === 'me') Blaze.start(q.id, 'Огнесмесь возле дома. Гениально'); }
  const w = wind(); for (const b of [...burn]) { b.t -= dt;
    // ветер переносит огонь на пару метров, не дальше трёх раз
    if (b.t < b.jump) { b.jump = -1; if (b.gen < 3 && random() < w.v * .8) { const x = b.x + sin(w.a) * b.r * 1.5, z = b.z + cos(w.a) * b.r * 1.5; if (W.heightAt(x, z) > W.WATER_Y + .3 && !W.buildingAt(x, z)) { ignite(x, z, b.r * .85, 5, b.gen + 1); if (!d.windy) { d.windy = 1; ui.msg('Ветер несёт огонь. Стрелка на карте показывает куда'); } } } } if (b.t <= 0) { burn.splice(burn.indexOf(b), 1); continue; } for (let i = 0; i < 2; i++) { const a = random() * 6.28, q = Math.sqrt(random()) * b.r; X.puff(b.x + sin(a) * q, b.y + .15, b.z + cos(a) * q, { life: .6, size: .55, grow: -.3, vy: 2, spread: .5, a: .85 * min(1, b.t), col: [1, .4 + random() * .3, .08] }); } if (random() < .2) X.puff(b.x, b.y + 1.5, b.z, { life: 2.4, size: .7, grow: 1.8, vy: 1.4, a: .25, col: [.1, .1, .1] });
    for (const e of [...X.foes]) if (dist(e, b) < b.r) { e.burnT = (e.burnT || 0) + dt; if (e.burnT > .5) { e.burnT = 0; X.hitFoe(e, 15, 0, 0, 'fire'); } } if (!X.hero.car && dist(X.hero, b) < b.r * .8 && W.clear(b.x, b.z, X.hero.x, X.hero.z)) { b.h = (b.h || 0) + dt; if (b.h > .6) { b.h = 0; X.hurt(6); } }
    for (const n of [...d.nodes]) if (dist(n, b) < b.r + 1.2) { n.hp -= dt * (d.res > 1 ? 24 : 12) * 18 / (n.r + 6); if (!n.wave) { n.wave = 1; ui.msg('Грибница зовёт на помощь!', 'bad'); X.snd('groan'); for (let i = 0; i < 4 + min(4, floor(S.day / 4)); i++) { const a = random() * 6.28; const e = X.spawn(n.x + sin(a) * 14, n.z + cos(a) * 14, i % 3 ? 'zombie_m' : 'zombie_f'); e.seen = 12; } } if (n.hp <= 0) nodeDead(n); } }
}
export const lights = L => { for (const b of burn) L.push({ x: b.x, y: b.y + 1.4, z: b.z, power: 70, range: 13, always: 1, flick: 1, prio: 500 }); for (const n of d?.nodes || []) if (dist(n, X.hero) < 34) L.push({ x: n.x, y: W.heightAt(n.x, n.z) + 2.6, z: n.z, power: n.tame ? 24 : 15, range: 9, color: n.tame ? '#ffb765' : '#b4d873' }); };

// ---------- пеплопад и заражение ----------
export const stage = () => { let i = 0; while (D.STAGES[i + 1] && d.inf >= D.STAGES[i + 1][0]) i++; return i; };
export const notice = () => (d.end === 'sym' ? 0 : [1, .85, .5, .35][stage()]) * (1 - R.gear('hide')) * (R.perk('ghost') ? .67 : 1), power = () => [1, 1, 1.2, 1.4][stage()];
export function infect(v) { if (d.end) return; if (v > 0) v *= (R.perk('immune') ? .5 : 1) * (C.tech('pharma') ? .5 : 1); const a = stage(); d.inf = clamp(d.inf + v, 0, 100); if (stage() > a) { const s = D.STAGES[stage()]; ui.dialog('Заражение: ' + s[1], s[2]); } if (d.inf >= 100) X.die(1); }
function air(dt) {
  const a = d.ash, t = now(), was = d.now; d.now = t >= a.at && t < a.at + a.len ? 1 : 0; if (!a.w && t > a.at - 2 && t < a.at) { a.w = 1; ui.msg('Небо темнеет: через два часа пеплопад', 'bad'); } if (d.now && !was) ui.dialog('Пеплопад', 'Сверху идёт серый снег. На открытом воздухе заражение растёт. Укройся в здании или машине либо надень противогаз с фильтром.'); if (!d.now && was) ui.msg('Пепел осел', 'good'); if (t >= a.at + a.len) { d.ash = { at: d.end === 'cure' ? 1e9 : t + 44 + random() * 30, len: 4 + random() * 3 }; }
  ash += clamp((d.now ? 1 : 0) - ash, -dt * .03, dt * .09); U.uAsh.value = ash * .8; const h = X.hero, roof = W.buildingAt(h.x, h.z), my = inMyc = mycAt(h.x, h.z); let v = (d.now && !roof ? h.car || h.ride ? .12 : .95 : 0) + (my > 0 ? .3 + my * .5 : 0);
  if (v > 0 && R.count('mask') && !h.car) { if (d.filt <= 0 && R.count('filter')) { R.take('filter', 1); d.filt = d.res > 0 ? 180 : 90; ui.msg('Новый фильтр в противогазе'); } if (d.filt > 0) { d.filt -= dt; v *= .06; } } if (v) infect(v * dt); else if (d.inf > 0 && d.inf < 75 && d.end !== 'sym') d.inf = max(0, d.inf - dt * (.012 + .012 * S.folk.filter(f => f.pro === 'med').length));
}

// ---------- привычки и приспособление ----------
export function newFoe(e) { e.hab = pick(D.HABITS); if (mycAt(e.x, e.z) > 0) { e.hp *= 1.3; e.grey = 1; } if (d.trait && random() < .5 && e.type !== 'zombie_b') e.trait = d.trait; }
export function goal(e) { const h = e.hab, t = S.t; if (!h || !(t >= h.h[0] && t < h.h[1] || t + 24 < h.h[1])) return null; let b = null, q = 62; for (const g of W.buildings) if (h.at.includes(g.type) && !g.owner) { const k = dist(g, e); if (k < q) { q = k; b = g; } } if (!b) return null; const o = b.doors[0].out; return { x: o.x + random() * 7 - 3.5, z: o.z + random() * 7 - 3.5 }; }
export function mod(e, kind, dmg) { if (e.trait === 'gun' && kind === 'gun') return dmg * .5; if (e.trait === 'fire' && kind === 'fire') return dmg * .5; if (e.trait === 'car' && kind === 'car' && random() < .6) return 0; if (e.trait === 'melee' && kind === 'melee' && random() < .4) X.hurt(4); return dmg; }
export function killed(e, kind) { d.use[kind] = (d.use[kind] || 0) + 1; if (e.ghost) { ui.msg(`${d.ghost.n} наконец покоится с миром`, 'good'); for (const s of d.ghost.inv) R.add(s.id, s.n, s.d); R.xp(80); d.ghost = null; } }
function adapt() { const u = d.use, sum = u.gun + u.melee + u.car + u.fire; if (sum >= 14) { const k = Object.keys(u).sort((a, b) => u[b] - u[a])[0]; if (u[k] / sum > .55 && d.trait !== k) { d.trait = k; ui.msg(`Грибница учится. Новая черта мертвецов: ${D.TRAITS[k].n}`, 'bad'); } for (const q in u) u[q] = floor(u[q] * .45); } }
let senseT = 0; function sense(dt) { senseT -= dt; if (senseT > 0) return; senseT = .5; if (d.nodes.length > 24) nearMyc(); const s = stage() || d.end === 'sym'; for (const e of X.foes) if (!e.told && dist(e, X.hero) < 9 && (s || e.trait || e.ghost)) { e.told = 1; X.float(e.x, X.floorY(e.x, e.z) + 2.3, e.z, e.ghost ? d.ghost.n : e.trait ? D.TRAITS[e.trait].n : e.hab.n, e.trait ? '#f0a095' : '#cfe0a8'); if (s && !d.hab.includes(e.hab.n)) { d.hab.push(e.hab.n); ui.msg(`Наблюдение: ${e.hab.n.toLowerCase()}. Такие ${e.hab.t}`, 'good'); } } }

// ---------- жители ----------
const leave = f => { S.folk.splice(S.folk.indexOf(f), 1); R.H.sync(); };
export function talkFolk(f) {
  if (!f.sec || f.told || S.day - f.day < 1) return false; f.told = 1; const say = (t, a) => ui.dialog(`${f.n}, ${D.PROS[f.pro]?.[0].toLowerCase()}`, t, a), M = v => S.morale = clamp(S.morale + v, 0, 100), t = D.SECRETS[f.sec];
  ({ brother: () => say(t, [['Найдём', () => { const b = pick(W.buildings.filter(b => /flats|panel|house/.test(b.type) && b.x > 40 && !b.owner)) || W.buildings[12]; d.tips.push({ k: 'brother', b: b.id, x: b.x, z: b.z, until: now() + 240, t: `Брат: ${f.n} просит найти его. ${b.name} отмечен на карте`, n: f.n }); ui.msg('Место отмечено на карте', 'good'); M(3); }], ['Сейчас не время', () => M(-3)]]), deserter: () => say(t, [['Оставайся', () => { S.rel.gar = max(-100, S.rel.gar - 12); f.pro = 'hunt'; M(3); ui.msg(`${f.n} встаёт на охрану. Гарнизон в ярости`); }], ['Уходи', () => { S.rel.gar = min(100, S.rel.gar + 6); leave(f); }]]), teacher: () => say(t, [['С радостью', () => { S.pts++; M(5); ui.msg('Получено очко навыка', 'good'); }]]),
    thief: () => say(t, [['Простить', () => { if (random() < .65) { M(5); f.loyal = 1; ui.msg(`${f.n} больше не подведёт`, 'good'); } else { for (const k of ['can', 'tokens', 'parts']) S.stock[k] = floor((S.stock[k] || 0) * .6); leave(f); ui.msg(`${f.n} сбегает ночью с припасами`, 'bad'); } }], ['Выгнать', () => { M(-4); leave(f); }]]), sick: () => say(t, [[`Лечить (${R.count('serum') ? 'сыворотка' : '2 аптечки'})`, () => { if (R.count('serum')) R.take('serum', 1); else if (R.avail('medkit') > 1) R.pay({ medkit: 2 }); else { f.told = 0; return ui.msg('Лечить нечем', 'bad'); } f.sec = null; M(8); R.xp(40); ui.msg(`${f.n} идёт на поправку`, 'good'); }], ['Рискнуть и молчать', () => f.risk = 1], ['Изгнать', () => { M(-8); leave(f); }]]) })[f.sec](); return true;
}
function folkDawn() { const L = d.laws; if (L.night) S.rel.gar = min(100, S.rel.gar + 1); if (L.sick === 2) S.rel.zar = max(-100, S.rel.zar - 1); const s = S.folk.find(f => f.sec === 'sick' && S.day - f.day >= 4); if (s && random() < .6) { const more = random() < .5 && pick(S.folk.filter(f => f !== s && !f.post && f.job !== 'away')); const c = X.homes()[0]; leave(s); if (more) leave(more); S.morale = max(0, S.morale - 12); ui.dialog('Беда ночью', `${s.n}: обращение прямо в поселении. ${more ? `Вместе с соседями отбивались до рассвета. ${more.n} до утра не дожи${more.m === 'hero_f' ? 'ла' : 'л'}.` : 'Соседи едва отбились.'} Болезнь никто не заметил вовремя: разговаривай с людьми и держи врача.`); if (c && dist(c, X.hero) < 70) for (let i = 0; i < 3; i++) X.spawn(c.x + i, c.z + 2, 'zombie_m').seen = 9; } }

// ---------- слухи ----------
export const TIP = 10; export function buyTip(shop) {
  if (R.count('tokens') < TIP) return ui.msg('Не хватает жетонов', 'bad'); if (d.tips.length > 4) return ui.msg('Сначала проверь прежние слухи', 'bad'); R.take('tokens', TIP); const k = pick(['cache', 'captive', 'caravan']), lie = random() < (d.air ? .04 : .2); let x, z, b = null; if (k === 'captive') { b = pick(W.buildings.filter(b => !b.owner && b.id !== 'hut' && dist(b, X.hero) < 260)); x = b.x; z = b.z; } else for (let i = 0; i < 60; i++) { const a = random() * 6.28, q = 50 + random() * 170; x = clamp(X.hero.x + sin(a) * q, -440, 440); z = clamp(X.hero.z + cos(a) * q, -440, 440); if (W.isFree(x, z, .3) && !W.buildingAt(x, z, 2) && !W.inLake(x, z) && !X.zoneAt(x, z)) break; }
  const t = { cache: 'Тайник военных: ящик под брезентом', captive: `В здании «${b?.name}» кто-то заперт и зовёт на помощь`, caravan: 'Караван гильдии отбивается от мертвецов' }[k]; d.tips.push({ k, x, z, b: b?.id, lie, until: now() + (k === 'caravan' ? 20 : 48), t }); ui.dialog('Слух', t + '. Отмечено на карте. ' + (shop === 'gas' ? '«Если соврали, я ни при чём», — добавляет торговец.' : 'Поторопись: слухи стареют.'));
}
const tipEnd = t => d.tips.splice(d.tips.indexOf(t), 1); const guards = (t, n) => { for (let i = 0; i < n; i++) { const a = random() * 6.28; X.spawn(t.x + sin(a) * 6, t.z + cos(a) * 6, pick(['zombie_m', 'zombie_f', 'zombie_m'])).seen = 6; } };
function tips() { for (const t of [...d.tips]) { if (now() > t.until) { tipEnd(t); ui.msg('Слух устарел'); continue; } const q = dist(t, X.hero); if (q < 24 && !t.on) { t.on = 1; if (t.lie) { tipEnd(t); guards(t, 5); ui.msg('Засада! Слух оказался ложью', 'bad'); continue; } guards(t, { cache: 2, captive: 4, caravan: 7, brother: 3 }[t.k]); } if (t.k === 'caravan' && t.on && q < 30 && !X.foes.some(e => dist(e, t) < 20)) { tipEnd(t); S.rel.vok = min(100, S.rel.vok + 14); R.give([['fuel', 4], ['can', 4], ['tokens', 18]]); R.xp(60); ui.msg('Караван спасён, гильдия у тебя в долгу', 'good'); } } }

// ---------- войны фракций ----------
function war() {
  if (W.FAR || S.day < 3 || random() > .38) return; const pair = pick([['gar', 'zar'], ['gar', 'vok'], ['vok', 'zar']]), [a, v] = random() < .7 ? pair : [pair[1], pair[0]], F = D.FACTIONS, own = W.buildings.filter(b => S.b[b.id].o === v && !['medpoint', 'station', 'lab', 'lab2'].includes(b.id)), free = W.buildings.filter(b => !S.b[b.id].o && b.x > 30), take = own[0] || pick(free); if (!take) return; const grab = o => { S.b[take.id].o = o; R.H.sync(); };
  if (!own.length) { grab(a); return ui.msg(`${F[a].n} занимает: ${take.name}`); } const need = { can: 6, scrap: 6 }, G = R.town().jobs.guard;
  ui.dialog('Война соседей', `${F[a].n} нападает. ${F[v].n} просит помощи: под ударом ${take.name}.`, [['Послать припасы', () => { if (!R.pay(need)) { grab(a); S.rel[v] -= 3; return ui.msg('Нужно: ' + R.costText(need), 'bad'); } S.rel[v] = min(100, S.rel[v] + 12); S.rel[a] = max(-100, S.rel[a] - 6); random() < .6 ? ui.msg('Атака отбита с твоей помощью', 'good') : (grab(a), ui.msg('Здание потеряно, но помощь запомнят')); }], ...(G > 1 ? [['Послать охрану', () => { S.rel[v] = min(100, S.rel[v] + 20); S.rel[a] = max(-100, S.rel[a] - 14); if (random() < .3) { const f = S.folk.find(f => f.job === 'guard'); leave(f); ui.msg(`${f.n} не возвращается из боя`, 'bad'); } else ui.msg('Победа! О твоей охране говорят по всему краю', 'good'); R.xp(50); }]] : []), ['Не вмешиваться', () => { S.rel[v] = max(-100, S.rel[v] - 5); if (random() < .65) grab(a); }]]);
}
export function dawn() { tollDawn(); grow(); adapt(); folkDawn(); war(); }

// ---------- поезд ----------
const T = { g: null, gaps: [], cars: [] }, RZ = W.RAIL_Z;
export const hideTrain = v => { if (T.g) T.g.visible = !v; };
function makeTrain() { T.g?.removeFromParent(); T.gaps.forEach(m => m.removeFromParent()); T.g = new THREE.Group(); const l = part('loco', mat('lit')); T.g.add(l); [-14.6, -28].forEach(z => { const w = part('wagon', mat('prop')); w.position.z = z; T.g.add(w); }); Capers.trim(T.g); T.g.rotation.y = PI / 2; X.scene.add(T.g); T.gaps = []; W.RAIL_GAPS.forEach((g, i) => g.forEach(x => { const m = part(d.rail[i] ? 'rail' : 'rail_broken', mat('prop')); m.position.set(x, W.heightAt(x, RZ), RZ); m.rotation.y = PI / 2; X.scene.add(m); T.gaps.push(m); })); trainPose(); }
const trainPose = () => T.g.position.set(d.train.x, W.heightAt(clamp(d.train.x, -54, W.RAIL_END), RZ) + .2, RZ);
export const retrain = () => makeTrain(), blocked = to => Capers.wag('ram') ? -1 : W.RAIL_GAPS.findIndex((g, i) => !d.rail[i] && (g[0] - d.train.x) * (g[0] - to) < 0);
export function fixLoco() { if (!R.pay(D.LOCOFIX)) return; d.train.ok = 1; X.snd('crash', .4); ui.msg('Паровоз снова на ходу', 'good'); R.xp(80); }
export function go(i) { const to = D.STOPS[i][0]; if (abs(to - d.train.x) < 2) return ui.msg('Поезд уже здесь'); if (blocked(to) >= 0) return ui.msg('Путь разбит, сначала почини его', 'bad'); if (!R.pay({ fuel: 2 })) return ui.msg('Нужно 2 топлива', 'bad'); ui.close(); X.hero.ride = { to, v: 0, n: D.STOPS[i][1] }; X.hero.A.obj.visible = false; X.snd('groan', .2); }
export function ride(dt) { const h = X.hero, r = h.ride, q = r.to - d.train.x, dir = Math.sign(q); r.v += clamp(min(19, Math.sqrt(abs(q) * 3) + .3) - r.v, -9 * dt, 3 * dt); d.train.x += dir * r.v * dt; h.x = d.train.x; h.z = RZ; h.a = dir * PI / 2; h.noise = 20; const y = T.g.position.y; if (random() < dt * 22) X.puff(d.train.x + 3.3, y + 4.2, RZ, { life: 2.6, size: .5, grow: 2.2, vy: 2.2, vx: -dir * r.v * .4, a: .5, col: [.62, .62, .62] }); X.motor(true, r.v); for (const e of [...X.foes]) if (abs(e.z - RZ) < 1.8 && e.x > d.train.x - 34 && e.x < d.train.x + 6) X.hitFoe(e, 400, h.a, 1, 'car'); Capers.ride(dt, dir, r.v); if (abs(q) < .4) { Capers.arrived(); d.train.x = r.to; h.ride = null; h.x = r.to; h.z = RZ + 3; h.A.obj.visible = true; X.motor(false); ui.msg('Станция: ' + r.n, 'good'); R.save(); } trainPose(); }
export const atTrain = () => d && T.g && !X.hero.ride && abs(X.hero.z - RZ) < 5 && X.hero.x > d.train.x - 35 && X.hero.x < d.train.x + 7;
/** Поезд не проходим насквозь */
export function push(h) { if (h.ride || !d) return; if (abs(h.z - RZ) < 1.85 && h.x > d.train.x - 34.6 && h.x < d.train.x + 5.8) h.z = RZ + (h.z > RZ ? 1.85 : -1.85); }

// ---------- наследие ----------
export function heirs(turned) { return S.folk.slice(0, 3).map(f => [`${f.n}, ${D.PROS[f.pro]?.[0].toLowerCase()}`, () => heir(f, turned)]); }
function heir(f, turned) {
  const h = X.hero; d.past.push({ n: S.name, day: S.day, k: S.kills }); d.ghost = { n: S.name, x: h.x, z: h.z, m: S.model, look: S.look, inv: S.inv.map(s => ({ ...s })), turned }; S.inv = []; S.hot = []; S.wpn = null; S.name = f.n; S.model = f.m; S.look = f.look; S.folk.splice(S.folk.indexOf(f), 1); S.lvl = max(1, floor(S.lvl * .7)); S.xp = 0; for (const k in S.sk) S.sk[k] = floor(S.sk[k] * .7); const b = { med: 'vitality', mech: 'craft', agro: 'survival', wood: 'melee', hunt: 'guns' }[f.pro]; if (b) S.sk[b] = min(5, S.sk[b] + 2); d.inf = 0; S.morale = max(10, S.morale - 12); R.add('knife', 1); R.add('bandage', 2); R.add('can', 2); X.revive(1); ghostSpawn(); ui.dialog('Наследие', `${f.n} принимает поселение. ${d.ghost.n} бродит там, где всё закончилось, вместе со своими вещами. Место отмечено на карте.`);
}
function ghostSpawn() { const g = d.ghost; if (X.foes.some(e => e.ghost)) return; const e = X.spawn(g.x, g.z, g.m === 'hero_f' ? 'zombie_f' : 'zombie_m'); e.ghost = 1; e.hp = 150; }

// ---------- исследования ----------
export const canStudy = () => { const n = D.SCIENCE[d.res]; return !!n && R.town().med > 0 && R.avail('sample') >= n.c && (!n.note || S.notes.includes(n.note)); };
export function study() { const n = D.SCIENCE[d.res]; if (!canStudy()) return; R.pay({ sample: n.c }); d.res++; R.xp(60); ui.msg('Открыто: ' + n.n, 'good'); }
export function finish(k) {
  if (d.res < 5 || d.end) return; d.end = k; if (k !== 'sym') d.nodes = []; const rel = { cure: { zar: 25, vok: 25, gar: 20 }, sym: { zar: -40, vok: -40, gar: -40 }, burn: { zar: -35, vok: -5, gar: 60 } }[k]; for (const f in rel) S.rel[f] = clamp(S.rel[f] + rel[f], -100, 100); d.inf = k === 'sym' ? 60 : 0; if (k === 'burn') for (const n of W.nodes.values()) if (n.kind === 'tree' && !n.gone && random() < .33) { W.hideNode(n); S.gone[n.id] = 1e6; } sync(); R.H.sync(); R.check(); R.save(); ui.dialog(D.ENDS[k][0], { cure: 'Белый туман трое суток стоял над тайгой. Потом запели птицы. Мертвецы ложатся в траву один за другим, а люди впервые открывают окна. Край твой, и ему нужен город.', sym: 'Нити под кожей затихли. Ты слышишь лес целиком, каждую тропу, каждого, кто по ней идёт. Они больше не враги. Осталось объяснить это живым.', burn: 'Зарево видели за сто километров. К утру от грибницы осталась чёрная земля. Лес вырастет снова, а вот простят ли тебя, неизвестно.' }[k], [['Дальше']], k);
}
export const density = b => b * (d.end === 'cure' ? .35 : d.end === 'burn' ? .5 : 1) * (d.now ? 1.35 : 1), mark = () => [...d.tips.map(t => ({ ...t, c: '#ffc233' })), ...(d.ghost ? [{ ...d.ghost, c: '#fff' }] : [])];
export const questPos = id => id === 'pop' ? X.mateGoal() : id === 'myc' ? wild().map(n => [n.x, n.z, dist(n, X.hero)]).sort((a, b) => a[2] - b[2])[0] : null;

// ---------- действия рядом ----------
export function near(cand, f) {
  const h = X.hero; if (atTrain()) cand(1.1, { t: 'Поезд', do: () => ui.open('train') }); W.RAIL_GAPS.forEach((g, i) => { if (!d.rail[i] && abs(h.z - RZ) < 4.5 && h.x > g[0] - 7 && h.x < g[1] + 7) cand(.6, { t: 'Чинить путь', x: h.x, z: RZ, do: () => { if (!R.pay(D.RAILFIX)) return ui.msg('Нужно: ' + R.costText(D.RAILFIX), 'bad'); X.busy(1.4, 'Build', h.x, RZ); X.after(1.2, () => { d.rail[i] = 1; X.snd('chop'); makeTrain(); ui.msg('Участок пути восстановлен', 'good'); R.xp(40); }); } }); });
  for (const n of d.nodes) if (dist(n, h) < 8) if (n.tame || d.res > 0 && X.zoneAt(n.x, n.z) === 'me') cand(1.2, { t: n.tame ? 'Приручённый узел' : 'Узел грибницы', x: n.x, z: n.z, do: () => pact(n) }); else cand(1.2, { t: R.count('flask') ? 'Поджечь узел' : 'Нужна огнесмесь', x: n.x, z: n.z, do: () => R.count('flask') ? throwFire(n) : ui.msg('Огнесмесь: топливо и ткань, вкладка «Крафт»', 'bad') });
  for (const t of d.tips) if (t.on && dist(t, h) < (t.b ? 6 : 2.6)) { const clear = !X.foes.some(e => dist(e, h) < 12); if (t.k === 'cache') cand(.2, { t: 'Вскрыть тайник', x: t.x, z: t.z, do: () => { X.busy(1, 'Gather', t.x, t.z); tipEnd(t); X.after(.9, () => { R.give([...R.roll(D.LOOT.arms, 1.5), ...R.roll(D.LOOT.crate, 1.2), ['tokens', 12]]); R.xp(30); }); } }); if (/captive|brother/.test(t.k) && W.buildingAt(h.x, h.z)?.id === t.b) cand(.2, { t: clear ? 'Освободить' : 'Сначала добей всех', do: () => { if (!clear) return; tipEnd(t); const p = R.newcomers(1); if (t.k === 'brother') { p[0].sec = null; S.morale = min(100, S.morale + 10); } R.xp(50); ui.dialog(p[0].n, t.k === 'brother' ? `Ты от ${t.n}? Значит, живы… Я иду с тобой.` : 'Я уже и не ждал никого. Возьмёшь к себе?', [['Пойдём', () => R.join(p)], ['Дальше сам']]); } }); }
}
export function tick(dt) { air(dt); fires(dt); sense(dt); tips(); }

// Хитрая стройка, вторая партия: ров, подземный ход, канатка, водопровод, дом на дереве, Великий Самовар, происшествия на стройке.
// Состояние в S.d.wk = { site, last, wet }, стадия самовара лежит в самой постройке (p.s, p.at). Тексты в data.js
import * as THREE from 'three';
import * as W from './world.js';
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as ui from './ui.js';
import * as Fun from './fun.js';
import { part, mat } from './gfx.js';

const { hypot, sin, cos, min, max, abs, random, round, PI, atan2, ceil } = Math, dist = (a, b) => hypot(a.x - b.x, a.z - b.z), pick = L => L[random() * L.length | 0];
let X, d, ropes = [], links = [], key = '', ride = null, up = null, tick = 0, slow = 0; export const init = ctx => { X = ctx; };
const now = () => R.S.day * 24 + R.S.t, of = id => X.placed.filter(o => o.p.id === id), mood = n => { R.S.morale = max(0, min(100, R.S.morale + n)); }, chased = () => X.foes.some(e => e.seen > 0 && dist(e, X.hero) < 8);
/** Свободное место у подножия постройки, лучше со стороны a */
const foot = (o, a = o.p.a) => { for (const r of [1.2, 2.2, 3.4]) for (const k of [0, .7, -.7, 1.5, -1.5, 2.4, -2.4, PI]) { const x = o.x + sin(a + k) * (o.half + r), z = o.z + cos(a + k) * (o.half + r); if (W.isFree(x, z, .35) && !W.inLake(x, z) && !W.buildingAt(x, z)) return { x, z }; } return { x: o.x, z: o.z + o.half + 1 }; };

// ---------- ров ----------
function moats() {
  for (const o of X.placed) { if (o.p.id !== 'moat') continue; const s = sin(o.p.a), c = cos(o.p.a); for (const e of [...X.foes]) { const dx = e.x - o.x, dz = e.z - o.z; if (e.hop || e.ghost || abs(dx) > 2 || abs(dz) > 2 || abs(dx * c - dz * s) > 1.55 || abs(dx * s + dz * c) > .95) continue; e.slow = .5; if ((e.wet ||= now()) > now()) continue; e.wet = now() + .04; X.hitFoe2(e, 7); if (random() < .5) X.hitPlaced(o, 2); if (random() < .08) X.float(e.x, X.floorY(e.x, e.z) + 2, e.z, pick(['Хлюп', 'Чавк', 'Ой, кол']), '#a8c8b8', 1.4); if (!X.placed.includes(o)) return; } }
}

// ---------- подземный ход ----------
const SIDE = ['севернее', 'северо-восточнее', 'восточнее', 'юго-восточнее', 'южнее', 'юго-западнее', 'западнее', 'северо-западнее'], where = (o, q) => `${round(dist(o, q))} м ${SIDE[(round(atan2(q.x - o.x, -(q.z - o.z)) / (PI / 4)) + 8) % 8]}`;
function dive(o) {
  const L = of('tunnel').filter(q => q !== o).sort((a, b) => dist(a, o) - dist(b, o)).slice(0, 5); if (!L.length) return ui.msg('Пока это просто яма. Поставь второй люк, и будет ход', ''); if (L.length === 1) return crawl(L[0]);
  ui.dialog('Подземный ход', 'Внизу развилка. Стрелки на стенах рисовали разные люди и, кажется, назло друг другу.', [...L.map((q, i) => [`Люк: ${where(o, q)}`, () => crawl(q), i ? '' : 'pri']), ['Вылезти']]);
}
export function crawl(q, luck = random()) {
  const go = () => { if (!X.placed.includes(q)) return; const f = foot(q); X.hop(f.x, f.z, 'Свет. Воздух. Почти свобода'); X.hero.a = q.p.a; for (const e of X.foes) e.seen = 0; }; X.snd('swing'); if (luck > .3) return go();
  const [t, A] = pick(D.UNDER); ui.dialog('Под землёй', t, A.map(([b, r, dmg, get]) => [b, () => { if (dmg) X.hurt(dmg); for (const [k, n] of Object.entries(get || {})) R.add(k, n); if (R.S.h.hp > 0) { go(); ui.dialog('Под землёй', r + (dmg ? `\n\nЗдоровье −${dmg}` : '') + (get ? `\n\nТы несёшь: ${R.costText(get)}` : ''), [['Наружу']]); } }, '']));
}

// ---------- канатка ----------
const TOP = 7.1, sag = L => min(3, L / 26), high = (l, t) => l.y0 + (l.y1 - l.y0) * t - sag(l.L) * 4 * t * (1 - t);
/** Каждая вышка держит трос к двум ближайшим в 90 м */
function rig() {
  const Z = of('zip'), k = Z.map(o => o.x + ':' + o.z).join(); if (k === key) return; key = k; for (const m of ropes) { m.removeFromParent(); m.geometry.dispose(); } ropes = []; links = [];
  for (const a of Z) for (const b of Z.filter(q => q !== a && dist(q, a) < 90).sort((p, q) => dist(p, a) - dist(q, a)).slice(0, 2)) if (!links.some(l => l.a === b && l.b === a || l.a === a && l.b === b)) links.push({ a, b, L: dist(a, b), y0: a.y + TOP, y1: b.y + TOP });
  for (const l of links) { const P = Array.from({ length: 13 }, (_, i) => new THREE.Vector3(l.a.x + (l.b.x - l.a.x) * i / 12, high(l, i / 12), l.a.z + (l.b.z - l.a.z) * i / 12)), m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P), 24, .035, 5), rig.m ||= new THREE.MeshStandardMaterial({ color: '#2a2622', roughness: .8 })); m.castShadow = true; X.scene.add(m); ropes.push(m); }
}
export const lines = () => links;
function board(o) { rig(); const L = links.filter(l => l.a === o || l.b === o); if (!L.length) return ui.msg('Трос не дотянулся: нужна вторая вышка ближе 90 м', ''); const go = l => { ride = { l, back: l.b === o, t: 0 }; X.snd('swing'); }; if (L.length === 1) return go(L[0]); ui.dialog('Канатка', 'Два троса, одни штаны. Куда едем?', [...L.map((l, i) => [where(o, l.a === o ? l.b : l.a), () => go(l), i ? '' : 'pri']), ['Слезть']]); }
function glide(dt) {
  if (!ride) return; const h = X.hero, { l, back } = ride, end = back ? l.a : l.b; ride.t += dt * (5 + min(8, ride.t * l.L * .5)) / l.L; const t = min(1, ride.t), u = back ? 1 - t : t, ok = X.placed.includes(l.a) && X.placed.includes(l.b); h.x = l.a.x + (l.b.x - l.a.x) * u; h.z = l.a.z + (l.b.z - l.a.z) * u; h.a = atan2(end.x - (back ? l.b : l.a).x, end.z - (back ? l.b : l.a).z); h.hy = max(.2, high(l, u) - 2.1 - X.floorY(h.x, h.z)); h.busy = max(h.busy, .2); h.A.move('Idle');
  if (!ride.cry && t > .3) { ride.cry = 1; X.float(h.x, X.floorY(h.x, h.z) + h.hy + 2.4, h.z, pick(['Ю-ХУ!', 'МАМА!', 'Я ПТИЦА! Почти', 'Штаны! ШТАНЫ!']), '#ffd98a', 1.6); }
  if (t >= 1 || !ok || R.S.h.hp <= 0) { ride = null; h.hy = 0; const f = ok ? foot(end, h.a) : W.inLake(h.x, h.z) ? foot(X.placed.includes(end) ? end : l.a) : h; h.x = f.x; h.z = f.z; W.collide(h, h.r); if (!ok) X.hurt(15); X.snd('step'); }
}

// ---------- водопровод ----------
/** Трубы, до которых дошла вода от водокачки, и сколько домов от них пьёт */
export function flow() {
  const P = of('pipe'), Q = of('pumptower').slice(), on = new Set(); while (Q.length) { const q = Q.pop(); for (const p of P) if (!on.has(p) && dist(p, q) < (q.p.id === 'pumptower' ? 4.2 : 3.7)) { on.add(p); Q.push(p); } }
  W.piped.length = 0; W.piped.push(...on); return W.buildings.filter(b => b.owner === 'me' && W.piped.some(p => dist(p, b) < b.R + 3)).length;
}
function drink(o) { const c = o.p; if ((c.w || 0) > now()) return ui.msg('Бак набирается. Капает так медленно, что слышно каждую', ''); c.w = now() + 8; R.S.h.thi = 100; R.give([['water', 5]]); X.snd('drip'); ui.msg(d.wet ? `Домов с краном: ${d.wet}` : 'Дотяни трубы до домов: в каждом появится кран', ''); }

// ---------- дом на дереве ----------
const high9 = o => o.p.id === 'catwalk' ? 3 : 3.6, perch = o => o.p.id === 'catwalk' ? { x: o.x, z: o.z } : ({ x: o.x + sin(o.p.a) * 1.46, z: o.z + cos(o.p.a) * 1.46 });
function climb(o) { up = { o, off: 0 }; Object.assign(X.hero, perch(o), { a: o.p.a, hy: high9(o) }); up.z0 = X.view.want; X.view.want = max(X.view.want, 21); X.snd('step'); ui.msg('Здесь не достанут. Чтобы слезть, просто иди', ''); }
export function down() { if (!up) return; const h = X.hero, f = foot(up.o); h.hy = 0; h.x = f.x; h.z = f.z; X.view.want = up.z0; up = null; }
function sit(dt) {
  if (!up) return; if (up.to) { const h = X.hero, r = up.to, q = r.q; r.t += dt / r.T; if (!X.placed.includes(q) || R.S.h.hp <= 0) return down(); const t = min(1, r.t), s = min(.5, dist(r.a, q) * .02) * 4 * t * (1 - t); h.x = r.a.x + (q.x - r.a.x) * t; h.z = r.a.z + (q.z - r.a.z) * t; h.hy = r.y + (q.y - r.y) * t + 3 - s - X.floorY(h.x, h.z); h.A.move('Walk', 1.2); if (t >= 1) { up.o = q; up.to = null; } return; } const h = X.hero, o = up.o, p = perch(o); if (!X.placed.includes(o) || R.S.h.hp <= 0) return down(); up.off = hypot(h.x - p.x, h.z - p.z) > .01 ? up.off + dt : max(0, up.off - dt); if (up.off > .35) return down(); h.x = p.x; h.z = p.z; h.hy = o.y + high9(o) - X.floorY(p.x, p.z);
}

/** Мостки: помост держит доски к двум ближайшим в 26 м, по ним ходят над толпой */
let planks = [], pkey = ''; const pals = o => of('catwalk').filter(q => q !== o && dist(q, o) < 26).sort((a, b) => dist(a, o) - dist(b, o)).slice(0, 2), linked = o => of('catwalk').filter(q => q !== o && (pals(o).includes(q) || pals(q).includes(o)));
const next = o => { const h = X.hero; return linked(o).sort((a, b) => turn(h, a) - turn(h, b))[0]; }, turn = (h, q) => abs(((atan2(q.x - h.x, q.z - h.z) - h.a) % 6.283 + 9.425) % 6.283 - PI);
function stroll(q) { up.to = { q, t: 0, a: perch(up.o), y: up.o.y, T: max(.8, dist(up.o, q) / 3.4) }; X.hero.a = atan2(q.x - up.o.x, q.z - up.o.z); }
function lay9() {
  const Z = of('catwalk'), k = Z.map(o => o.x + ':' + o.z).join(); if (k === pkey) return; pkey = k; for (const m of planks) { m.removeFromParent(); m.geometry.dispose(); } planks = [];
  Z.forEach((a, i) => linked(a).forEach(b => { if (Z.indexOf(b) < i) return; const L = dist(a, b), A = atan2(b.x - a.x, b.z - a.z), n = ceil(L / .34); const m = new THREE.InstancedMesh(new THREE.BoxGeometry(1.05, .05, .29), lay9.m ||= new THREE.MeshStandardMaterial({ color: '#7d6246', roughness: .92 }), n + 2), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), S1 = new THREE.Vector3(1, 1, 1); for (let j = 0; j < n; j++) { const t = (j + .5) / n, s = min(.5, L * .02) * 4 * t * (1 - t); M.compose(V.set(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t + 2.96 - s, a.z + (b.z - a.z) * t), Q.setFromEuler(new THREE.Euler(0, A + sin(j * 9.1) * .05, 0)), S1.set(.92 + sin(j * 5.3) * .08, 1, 1)); m.setMatrixAt(j, M); }
    const Y = atan2(b.y - a.y, L); for (const s of [-1, 1]) { M.compose(V.set((a.x + b.x) / 2 + cos(A) * .5 * s, (a.y + b.y) / 2 + 3.8, (a.z + b.z) / 2 - sin(A) * .5 * s), Q.setFromEuler(new THREE.Euler(-Y, A, 0, 'YXZ')), S1.set(.045, .9, L / .29)); m.setMatrixAt(n + (s > 0 ? 1 : 0), M); } m.castShadow = m.receiveShadow = true; m.frustumCulled = false; X.scene.add(m); planks.push(m); }));
}
function nest() {
  const h = X.hero, n = X.foes.filter(e => !e.man && dist(e, h) < 60).length, b = W.buildings.filter(b => !b.owner && dist(b, h) < 140).sort((a, b) => dist(a, h) - dist(b, h))[0];
  ui.dialog('Штаб на дереве', `Отсюда видно всё. Мертвецов в округе: ${n}${n ? '. Они тоже тебя видят, но лестницу не осилили' : '. Подозрительно мало'}.${b ? ` Ближайшее ничьё здание: ${b.name}, ${where(h, b)}.` : ''}`, [['Спать до утра', () => { X.sleep('high'); mood(1); }, 'pri'], ['Слезть', down], ['Сидеть дальше']]);
}

// ---------- Великий Самовар ----------
function look(o) { const p = o.p, s = p.s || 0, k = s + (p.at ? '+' : ''); if (o.vis === k) return; o.vis = k; for (const m of o.bits || []) m.removeFromParent(); const L = []; for (let i = 1; i <= s; i++) L.push('wonder_' + i); if (s < 3) L.push('wonder_s'); o.bits = L.map(n => { const m = part(n, mat('lit')); o.mesh.add(m); return m; }); }
export function raise(o) {
  const p = o.p, s = p.s || 0, q = D.WONDER[s]; if (!q) return tea(o); if (p.at) return ui.msg(`${q.n}: ещё ${ceil(max(1, p.at - now()))} ч. Бригада просит не стоять над душой`, '');
  ui.dialog(`Великий Самовар: ${q.n.toLowerCase()}`, `Стадия ${s + 1} из 3. Нужно: ${R.costText(q.cost)}. Работы на ${q.h} часов.\n\n«Зачем он?», спрашивают люди. «Чтобы был», отвечаешь ты, и все почему-то соглашаются.`, [['Строить', () => { if (!R.haul(q.cost)) return ui.msg('Не хватает материалов на складе и в сумке', 'bad'); p.at = now() + q.h; X.snd('chop'); R.xp(40); look(o); R.save(); }, 'pri'], ['Позже']]);
}
function tea(o) { const p = o.p; if ((p.w || 0) > now()) return ui.msg('Кипит. Следующая кружка завтра', ''); p.w = now() + 20; const S = R.S; S.h.hp = R.maxHp(); S.h.st = S.h.thi = 100; mood(3); X.snd('drip'); Fun.mates(80).slice(0, 14).forEach((m, i) => { m.fest = { x: o.x + sin(i * .45) * 4.6, z: o.z + cos(i * .45) * 4.6, t: 22, clip: 'Cheer' }; }); ui.banner(['Чаепитие', 'Великий Самовар', 'Чай из всего, что растёт. Лучше не спрашивать', '#d8a040']); }
function wonders() {
  for (const o of X.placed) if (o.p.id === 'wonder') { const p = o.p; if (p.at && p.at <= now()) { const q = D.WONDER[p.s || 0]; p.s = (p.s || 0) + 1; delete p.at; X.snd('good'); mood(p.s === 3 ? 12 : 4); R.xp(80 * p.s); C.log(`Самовар: ${q.n.toLowerCase()} готово`); ui.banner([p.s === 3 ? 'Чудо посёлка' : 'Стройка века', p.s === 3 ? 'Великий Самовар закипел' : q.n, q.t, '#d8a040']); if (p.s === 3) for (const k in R.S.rel) R.S.rel[k] = min(100, R.S.rel[k] + 6); } look(o); }
}

// ---------- происшествия ----------
export function site(q = pick(D.SITE.filter(q => q.k !== d.last))) {
  const S = R.S, e = S.folk.length ? pick(S.folk).n : 'Кто-то из своих', T = s => s.replaceAll('{e}', e); d.last = q.k; d.site = S.day;
  ui.dialog(q.n, T(q.t), q.a.map(([b, r, f]) => [b, () => { mood(f.mor || 0); S.d.know += f.know || 0; const st = f.stock || {}; for (const k in st) S.stock[k] = max(0, (S.stock[k] || 0) + st[k]); if (f.fix) for (const b of Object.values(S.b)) if (b.o === 'me') b.c = 100; if (f.tent) X.Pl.auto('tent'); if (f.foes) for (let i = 0; i < f.foes; i++) { const p = X.free(X.hero.x, X.hero.z, 26); if (p) X.spawn(p.x, p.z, i % 2 ? 'zombie_f' : 'zombie_m').seen = 9; } X.sync(); const g = Object.entries(st).map(([k, n]) => `${ui.name(k)} ${n > 0 ? '+' : '−'}${abs(n)}`); if (f.mor) g.unshift(`настроение ${f.mor > 0 ? '+' : '−'}${abs(f.mor)}`); if (f.know) g.push(`знания +${f.know}`); ui.dialog(q.n, T(r) + (g.length ? '\n\n' + g.join(', ') : ''), [['Живём дальше']]); }, '']));
}
export function dawn() { if (!d || !R.S.d.town) return; const n = of('wonder').filter(o => o.p.s === 3).length; if (n) { mood(4); R.S.stock.tokens = (R.S.stock.tokens || 0) + 10; } if (R.S.folk.length > 2 && R.S.day - (d.site || 0) > 3 && random() < .4) X.after(5, () => site()); }

const USE = { tunnel: ['В подземный ход', dive], zip: ['Прокатиться', board], pumptower: ['Набрать воды', drink], treehouse: ['Залезть', climb], catwalk: ['Залезть', climb] };
export function cand(c, f) {
  if (!d) return; const h = X.hero; if (h.car || h.ride || ride) return; if (up?.o.p.id === 'catwalk') { const q = next(up.o); return q && c(-20, { t: 'По доскам', x: q.x, z: q.z, do: () => stroll(q) }); } if (up) return c(-20, { t: 'Штаб', x: h.x, z: h.z, do: nest });
  for (const o of X.placed) { if (abs(o.x - f.x) > 9 || dist(o, f) > o.half + 1.6) continue; const s = dist(o, f) - o.half + .3; if (o.p.id === 'wonder') c(s, { t: (o.p.s || 0) < 3 ? 'Строить чудо' : 'Пить чай', x: o.x, z: o.z, do: () => raise(o) }); const u = USE[o.p.id]; if (u) c(s, { t: u[0], x: o.x, z: o.z, do: () => chased() && o.p.id === 'pumptower' ? ui.msg('Не до воды!', 'bad') : u[1](o) }); }
}
export const busy = () => ride || up;
export function step(dt) { if (!d) return; glide(dt); sit(dt); if ((tick -= dt) < 0) { tick = .12; moats(); } if ((slow -= dt) < 0) { slow = 1.5; rig(), lay9(); wonders(); const n = flow(); if (n !== d.wet) { if (n > (d.wet || 0)) ui.msg(`Вода дошла. Домов с краном: ${n}`, 'good'); d.wet = n; } } }
export function enter() { d = R.S.d.wk = { site: 0, last: '', wet: 0, ...R.S.d.wk }; ride = up = null; key = '-'; slow = 0; const h = X.hero; h.hy = 0; if (W.inLake(h.x, h.z) && !W.ice.on) { const o = of('zip').sort((a, b) => dist(a, h) - dist(b, h))[0]; if (o) Object.assign(h, foot(o)); } }

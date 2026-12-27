// Правила игры: состояние, инвентарь, крафт, поселение, экономика, фракции, задания. Без графики.
import * as Season from './season.js';
import * as Estate from './estate.js';
import * as D from './data.js';
import { SITES, REG, FAR, SPAWN } from './world.js';
import { STATES } from './lands.js';
import * as C from './city.js';
import * as Ward from './ward.js';
import * as Clans from './clans.js'; import * as Care from './care.js'; import * as Trade from './trade.js'; import * as River from './river.js'; import * as Save from './save.js';

export let S = null;
export const H = { lost() {}, msg() {}, xp() {}, sync() {}, event() {}, quest() {}, squad: () => 0, honey: () => 1 };     // сообщения наружу (заполняет main.js)
const { min, max, floor, round, random } = Math, clamp = (v, a, b) => max(a, min(b, v)), pick = a => a[floor(random() * a.length)], ri = (a, b) => a + floor(random() * (b - a + 1));
const say = (t, k) => H.msg(t, k);

const def = s => ({ o: s[5] === 'me' ? null : s[5], l: 1, c: s[5] ? 85 : 42 + s[0].length * 7 % 25, k: [] });
export function newGame({ name, look, model, origin, trait }) {
  const o = D.ORIGINS[origin]; S = { v: 1, name, look, model, origin, trait, reg: REG, regs: {}, abroad: [], h: { ...(FAR ? SPAWN : { x: -121.2, z: -119.4 }), a: -.6, hp: 70, st: 100, hun: 62, thi: 66, regen: 0 }, xp: 0, lvl: 1, pts: 1, sk: Object.fromEntries(Object.keys(D.SKILLS).map(k => [k, o.sk[k] || 0])), inv: [], hot: [], wpn: null, day: 1, t: 7.4, q: 0, got: {}, notes: [], seen: ['wake'], kills: 0,
    b: Object.fromEntries(SITES.map(s => [s[0], def(s)])), built: [], put: [], gone: {}, rel: Object.fromEntries([...Object.entries(D.FACTIONS), ...Object.entries(STATES)].map(([k, f]) => [k, f.rel])), routes: [], folk: [], stock: {}, morale: 60, px: {}, cars: FAR ? [] : [{ t: 'uaz', x: -61, z: 11.5, a: 2.2, hp: 18, fuel: 0 }], raid: 3, d: deepState() }; garage();
  S.name = String(name || 'Выживший').slice(0, 14); for (const [k, n] of Object.entries(o.inv)) add(k, n); return S;
}
/** force === 1: копию снять обязательно (главарь, новый день) */
export const save = force => { if (S) try { if (!Save.write(JSON.stringify(S), force === 1)) throw 0; } catch { say('Не удалось сохранить: нет места', 'bad'); } };
export const peek = () => { try { const s = JSON.parse(localStorage.getItem(D.SAVE)); return s?.v === 1 ? s : null; } catch { return null; } };
export const load = () => { S = peek(); if (S) { const old = !S.d?.qv, was = S.d?.town === undefined; S.d = { ...deepState(), ...S.d }; S.d.auto = { ...deepState().auto, ...S.d.auto }; S.d.dip = { ...deepState().dip, ...S.d.dip }; S.reg ??= 0; S.regs ??= {}; S.abroad ??= []; { const NEW = { crane: 'towercrane', pier: 'jetty' }; for (const p of S.put) p.id = NEW[p.id] || p.id; for (const b of S.d.fun?.bp || []) for (const q of b.L) q[0] = NEW[q[0]] || q[0]; } for (const k in STATES) S.rel[k] ??= STATES[k].rel; for (const s of SITES) { const b = S.b[s[0]] ??= def(s); if (FAR && b.o !== 'me') b.o = def(s).o; } S.abroad = S.abroad.filter(s => S.b[s[0]] && regOf(s[0]) !== REG); for (const k in D.CONTACTS) if (S.d.con.includes(k)) S.rel[k] ??= D.CONTACTS[k].rel; if (S.d.qid) S.q = max(0, D.QUESTS.findIndex(q => q.id === S.d.qid)); else { const L = D.OLDQ; if (old && S.q > L.indexOf('pop')) S.q += 2; if (was) S.q = max(0, L.indexOf(L.filter(q => !['found', 'power'].includes(q))[S.q])); S.d.qdone = L.slice(0, S.q); S.q = 0; } if (was) { S.d.town = S.built.length || num('flag') || S.folk.length > 1 ? 1 : 0; } garage(); } return S; };
/** Брошенные машины, которые можно поднять. Старым сохранениям добавляются */
function garage() { if (REG || S.d.gar === D.CAR_SPOTS.length) return; S.d.gar = D.CAR_SPOTS.length; for (const [t, x, z, a, col] of D.CAR_SPOTS) if (!S.cars.some(c => c.t === t)) S.cars.push({ t, x, z, a, col, hp: 12 + t.length * 3, fuel: 0 }); }
export function deepState() { return { mail: [], mailOld: [], course: null, courseDay: 0, nodes: null, inf: 0, filt: 0, ash: { at: 24 + 24 + 15, len: 5 }, use: { gun: 0, melee: 0, car: 0, fire: 0 }, trait: null, res: 0, burnt: 0, sick: 0, laws: { sick: 0, food: 0, night: 0, work: 0 }, rail: [0, 0, 0, 0], train: { x: 54, ok: 0 }, tips: [], end: null, past: [], ghost: null, hab: [], qdone: [], sg: null, ...C.fresh() }; }

// ---------- инвентарь: ячейки {id, n, d — прочность} ----------
export let base = false; export const setBase = v => base = v;                 // герой на своей земле: доступны общие запасы
export const count = id => S.inv.reduce((a, s) => a + (s.id === id ? s.n : 0), 0), avail = id => count(id) + (base ? floor(S.stock[id] || 0) : 0);
export const weight = () => S.inv.reduce((a, s) => a + D.ITEMS[s.id].w * s.n, 0), maxW = () => 32 + S.sk.survival * 5 + (perk('mule') ? 20 : 0) + gear('bag') + H.squad(), maxHp = () => 100 + S.sk.vitality * 20 - (S.d.inf >= 50 && S.d.end !== 'sym' ? 15 : 0);
export function add(id, n = 1, d = 100) {
  if (n <= 0) return; const I = D.ITEMS[id]; if (I.wpn) for (let i = 0; i < n; i++) S.inv.push({ id, n: 1, d }); else { const s = S.inv.find(s => s.id === id); s ? s.n += n : S.inv.push({ id, n }); }
  if ((I.wpn || I.eat || I.med || I.use) && !S.hot.includes(id) && S.hot.length < 6) S.hot.push(id); S.got[id] = (S.got[id] || 0) + n; if (I.wpn && !S.wpn) S.wpn = id; check();
}
export function take(id, n = 1) { for (const s of D.ITEMS[id]?.wpn ? S.inv.filter(s => s.id === id).sort((a, b) => rich(a) + a.d - rich(b) - b.d) : [...S.inv]) { if (s.id !== id) continue; const k = min(n, s.n); s.n -= k; n -= k; if (!s.n) S.inv.splice(S.inv.indexOf(s), 1); if (!n) break; } if (S.wpn === id && !count(id)) S.wpn = null; if (!count(id) && !D.ITEMS[id].eat) S.hot = S.hot.filter(h => h !== id); }
export const has = cost => Object.entries(cost).every(([k, n]) => avail(k) >= n);
/** Везут караваном: со склада берут и вдали от дома */
export const total = id => count(id) + floor(S.stock[id] || 0);
export function haul(cost) { const b = base; base = true; const ok = pay(cost); base = b; return ok; }
export function pay(cost) { if (!has(cost)) return false; for (const [k, n] of Object.entries(cost)) { const m = min(n, count(k)); take(k, m); if (n > m) S.stock[k] -= n - m; } return true; }
/** Выбранный перк; сумма свойства k по надетому снаряжению */
/** Правила выживания, протез и память: то же, что вещи, только снять нельзя */
const capFx = k => { const c = S.d.cp; return !c ? 0 : [...c.on.map(i => D.RULES[i]), D.LIMBS[c.arm], ...c.sold.map(i => D.MEMS[i]), ...c.got.map(i => D.MEMBUY[i])].reduce((a, q) => a + (q?.fx[k] || 0), 0); };
/** Комплект трофеев: три вещи и пять */
const troFx = k => { const n = Object.values(S.d.eq).filter(id => D.ITEMS[id]?.tro).length; return (n > 2 && D.TROSET[3][k] || 0) + (n > 4 && D.TROSET[5][k] || 0); };
/** Наколка приживается: после RIPE убитых работает в полтора раза сильнее */
export const RIPE = 60, ripe = id => S.kills - (S.d.sh?.tk?.[id] ?? S.kills) >= RIPE; const tatFx = k => (S.d.sh?.tat || []).reduce((a, id) => a + (D.TATS[id]?.fx[k] || 0) * (ripe(id) ? 1.5 : 1), 0);
/** Постоянная польза ступеней навыка, остальное считают сами места действия: D.STEPS */
const skFx = k => k === 'hide' ? S.sk.survival > 1 && .1 : k === 'arm' ? S.sk.vitality > 2 && .06 : 0;
export const perk = id => S.d.perk.includes(id), gear = k => Object.values(S.d.eq).reduce((a, id) => a + (D.ITEMS[id]?.[k] || 0), 0) + S.d.perk.reduce((a, id) => a + (D.SYN[id]?.fx[k] || 0), 0) + (D.NATURE[S.trait]?.fx[k] || 0) + capFx(k) + troFx(k) + tatFx(k) + skFx(k), course = k => S.d.course === k;
export const plural = (n, a, b, c) => n % 10 === 1 && n % 100 !== 11 ? a : n % 10 > 1 && n % 10 < 5 && (n % 100 < 12 || n % 100 > 14) ? b : c;
export const freePerk = () => Object.keys(D.PERKS).flatMap(k => D.PERKS[k].map((L, i) => [k, i, L]).filter(([, i, L]) => S.sk[k] >= [3, 5][i] && !L.some(p => perk(p[0]))));
export function takePerk(id) { for (const [, , L] of freePerk()) if (L.some(p => p[0] === id)) { S.d.perk.push(id); say(`Перк: ${L.find(p => p[0] === id)[1]}`, 'good'); return true; } }
export function equip(id) { const sl = D.ITEMS[id].gear; if (!sl || !count(id)) return; take(id, 1); if (S.d.eq[sl]) add(S.d.eq[sl]); S.d.eq[sl] = id; say(`Надето: ${D.ITEMS[id].n}`, 'good'); }
export function strip(sl) { const id = S.d.eq[sl]; if (!id) return; delete S.d.eq[sl]; add(id); }
const rich = s => (s.m?.length || 0) * 40 + (s.u || 0) * 40, best = (a, b) => (b.d > 0) - (a.d > 0) || rich(b) + b.d - rich(a) - a.d;
export const weapon = () => S.inv.filter(s => s.id === S.wpn).sort(best)[0];
/** Характеристики ствола с деталями и доводкой. Считаются один раз на каждый набор */
const stats = new Map();
export function wstat(s) {
  const w = D.WEAPONS[s?.id] || D.WEAPONS.fists, M = s?.m || [], u = s?.u || 0, n = S.sk[w.gun ? 'guns' : 'melee']; if (!M.length && !u && n < 2) return w; const key = [s?.id, M, u, n].join(); if (stats.has(key)) return stats.get(key);
  const o = { ...w, cap: 1, load: 1, kb: 1, u }; if (w.gun) { if (n > 1) o.load = .75; if (n > 2) o.reach *= 1.1; if (n > 3) o.walk = 1; } else { if (n > 2) o.rate *= .9; if (n > 3 && w.wear) o.wear *= .67; } for (const id of M) for (const [k, v] of Object.entries(D.PARTS[id].fx)) { if (k === 'acc') o.acc = min(1, (o.acc || .8) + v); else if (k === 'crit' || k === 'bleed') o[k] = (o[k] || 0) + v; else if (/^(stun|odds|zap|walk)$/.test(k)) o[k] = max(o[k] || 0, v); else o[k] = (o[k] || 1) * v; }
  o.dmg *= 1 + u * .09; if (w.wear) o.wear *= 1 - u * .15; if (w.mag) o.mag = [round(w.mag[0] * o.cap), w.mag[1] * o.load]; stats.set(key, o); return o;
}
/** Что можно поставить в гнездо этого оружия */
export const partsFor = (id, slot) => { const F = D.FIT[id], q = F?.[slot]; if (!q) return []; const L = F.only?.[slot] || q[4]; return Object.keys(D.PARTS).filter(p => D.PARTS[p].s === slot && (L ? L.includes(p) : p !== 'shells')); };
export const partCost = (id, u) => { const c = u === undefined ? D.PARTS[id].cost : D.TUNE[u]; return S.sk.craft > 4 ? Object.fromEntries(Object.entries(c).map(([k, n]) => [k, Math.ceil(n / 2)])) : c; };
/** Поставить деталь: старая из того же гнезда разбирается, половина железа возвращается */
export function fitPart(s, p) { const q = D.PARTS[p]; if (!s || !partsFor(s.id, q.s).includes(p) || s.m?.includes(p) || q.lvl > S.sk.craft) return false; if (!pay(partCost(p))) return say('Не хватает материалов', 'bad'), false; unfit(s, q.s); (s.m ||= []).push(p); train('craft', 6); say(`${D.WEAPONS[s.id].n}: ${q.n.toLowerCase()}`, 'good'); return true; }
export function unfit(s, slot) { const p = s.m?.find(q => D.PARTS[q].s === slot); if (!p) return; s.m.splice(s.m.indexOf(p), 1); if (!s.m.length) delete s.m; for (const [k, n] of Object.entries(D.PARTS[p].cost)) if (n > 1) add(k, floor(n / 2)); s.c = undefined; }
export function tuneUp(s) { const u = s?.u || 0; if (!s || u > 2 || S.sk.craft < u + 1) return false; if (!pay(partCost(null, u))) return say('Не хватает материалов', 'bad'), false; s.u = u + 1; s.d = 100; train('craft', 10); say(`${D.WEAPONS[s.id].n}: доводка ${s.u}`, 'good'); return true; }
export function roll(table, luck = 1) { luck *= 1 + gear('luck') + (perk('loot') ? .35 : 0); const out = []; for (const [id, p, a, b] of table) if (random() < p * luck) out.push([id, D.ITEMS[id].wpn ? 1 : ri(a, b)]); return out; }
export function give(list) { for (const [id, n] of list) { add(id, n, D.ITEMS[id].wpn ? ri(35, 80) : undefined); say(`+${n} ${D.ITEMS[id].n}`, 'item'); } }
export function xp(n) { n = round(n * C.xpMul()); S.xp += n; if (S.lvl >= C.cap()) { const over = S.xp - D.xpFor(S.lvl); if (over > 0) { S.xp -= over; S.d.know += over / 10; if (S.d.capAt !== S.lvl) { S.d.capAt = S.lvl; say(`Уровень ${S.lvl}: предел для твоего жилья. Лишний опыт идёт в знания`); } } return; } while (S.lvl < C.cap() && S.xp >= D.xpFor(S.lvl)) { S.xp -= D.xpFor(S.lvl); S.lvl++; S.pts++; S.h.hp = maxHp(); say(`Уровень ${S.lvl}! Есть очко навыка`, 'good'); H.xp(); } }
/** Навык растёт от дела: бьёшь — ближний бой, чинишь — ремесло. Очки ускоряют, но не обязательны */
export function train(k, n = 1) { if (!S || S.sk[k] >= 5) return; const q = S.d.deed; q[k] = (q[k] || 0) + n; if (q[k] >= D.DEED[S.sk[k]]) { q[k] -= D.DEED[S.sk[k]]; S.sk[k]++; say(`${D.SKILLS[k].n}: ступень ${S.sk[k]}, набил руку`, 'good'); H.xp?.(); } }
export function learn(k) { if (S.pts < 1 || S.sk[k] >= 5) return; S.pts--; S.sk[k]++; }

/** Съесть или применить. Еда лечит постепенно (S.h.regen), бинты — сразу. */
export function use(id) {
  const I = D.ITEMS[id], k = (S.origin === 'medic' ? 1.5 : 1) * (C.tech('herbs') ? 1.25 : 1) * (I.med && C.tech('propolis') ? 1.5 : 1); if (!count(id)) return say('Закончилось: ' + I.n, 'bad'), false; const h = S.h;
  if (I.med) { if (h.hp >= maxHp()) return say('Ты здоров', ''), false; take(id); h.hp = min(maxHp(), h.hp + I.med * k); say(`${I.n}: +${round(I.med * k)} здоровья`, 'good'); return true; }
  if (I.cure) { if (S.d.inf < 1) return say('Ты не заражён'), false; take(id); S.d.inf = max(0, S.d.inf - I.cure); say(`Заражение снижено до ${round(S.d.inf)}%`, 'good'); return true; }
  if (I.eat) { if (id === 'herb') S.d.inf = max(0, S.d.inf - 6); take(id); h.regen += (I.eat.hp || 0) * k * (perk('gut') ? 1.5 : 1); h.hun = min(100, h.hun + (I.eat.hun || 0)); h.thi = min(100, h.thi + (I.eat.thi || 0)); S.ate = 1; say(`${I.n}: здоровье восстанавливается`, 'good'); check(); return true; } return false;
}
export function dropItem(id) { take(id, D.ITEMS[id].wpn ? 1 : count(id)); }
export function hot(id) { const i = S.hot.indexOf(id); if (i >= 0) S.hot.splice(i, 1); else { if (S.hot.length > 5) S.hot.pop(); S.hot.push(id); } }
const cheap = c => S.sk.craft > 2 || S.origin === 'mech' ? Object.fromEntries(Object.entries(c).map(([k, n]) => [k, max(1, floor(n * .75))])) : c;
export function fixWeapon(s) { const c = cheap(D.WEAPONS[s.id].fix); if (s.d >= 99 || !pay(c)) return say(s.d >= 99 ? 'Оружие цело' : 'Не хватает материалов', 'bad'); s.d = 100; say('Оружие починено', 'good'); return true; }
export const fixCost = s => cheap(D.WEAPONS[s.id].fix);
/** Клеймо: оружие, сделанное у верстака, помнит мастера. Дружба с ним делает вещь крепче, а память о погибшем — ценнее всего */
export const master = () => S.folk.filter(f => f.pro === 'mech' || f.job === 'craft').sort((a, b) => (b.fr || 0) - (a.fr || 0))[0];
export function mark(s) { if (!s?.by) return { dmg: 1, wear: 1, t: '' }; const f = S.folk.find(f => f.n === s.by), gone = !f && S.d.mem.some(q => q.n === s.by), k = f ? min(1, (f.fr || 0) / 100) : gone ? 1 : .2, p = round(k * 20); return { dmg: 1 + k * .2, wear: 1 - k * .5, t: `Клеймо: ${s.by}${gone ? ', вечная память' : ''}.${p ? ` Урон +${p}%, износ меньше на ${round(k * 50)}%.` : ' Подружись с мастером, и вещь станет крепче.'}` }; }
export function craft(r, at) { if ((r.lvl || 0) > S.sk.craft || (r.res || 0) > S.d.res || r.at && !at[r.at] || r.tech && !C.tech(r.tech)) return false; if (!has(r.cost)) return say('Не хватает материалов', 'bad'), false; if (perk('thrift') && random() < .25) say('Обошлось без материалов', 'good'); else pay(r.cost); add(r.id, D.ITEMS[r.id].wpn || D.ITEMS[r.id].gear ? 1 : perk('serial') && /ammo|shells|bolts|arrow|bandage|medkit|grenade/.test(r.id) ? Math.ceil((r.n || 1) * 1.5) : r.n || 1); const by = D.ITEMS[r.id].wpn && at.bench && master(); if (by) S.inv.findLast(s => s.id === r.id).by = by.n; say(`Готово: ${D.ITEMS[r.id].n}${by ? `. Клеймо: ${by.n}` : ''}`, 'good'); xp(5); check(); return true; }

// ---------- здания ----------
export const site = id => SITES.find(s => s[0] === id) || S.built.find(s => s[0] === id) || S.abroad.find(s => s[0] === id);
/** Участок мира, где стоит здание; here — вещь стоит на этом участке */
export const regOf = id => S.b[id]?.r ?? +(/^(?:c(\d+)_|r(\d))/.exec(id)?.slice(1).find(Boolean) || 0), here = p => (p.r || 0) === REG, near = () => mine().filter(s => regOf(s[0]) === REG);
/** Участок, где стоит главное поселение: там живут люди */
export const baseReg = () => { const m = mine(), h = m.find(s => s[1] === 'hall') || m[0]; return h ? regOf(h[0]) : S.put.find(p => p.id === 'flag')?.r || 0; };
/** Переезд на другой участок: местное складываем в коробку, тамошнее достаём. Страница потом перезапускается уже там */
export function travel(to, arr, car) {
  const d = S.d; S.regs[REG] = { gone: S.gone, cars: S.cars.filter(c => c !== car), nodes: d.nodes, tips: d.tips, far: d.far };
  for (const s of SITES) { const b = S.b[s[0]]; if (b.o === 'me') { if (!S.abroad.some(q => q[0] === s[0])) S.abroad.push(s.slice(0, 7)); } else if (b.o === def(s).o && b.l === 1 && !b.k.length && !b.f) delete S.b[s[0]]; }
  const n = S.regs[to] || {}; delete S.regs[to]; S.gone = n.gone || {}; S.cars = [...n.cars || [], ...(car ? [car] : [])]; Object.assign(d, { nodes: n.nodes || null, tips: n.tips || [], far: n.far, acts: [] }); S.reg = to; S.arr = arr; save();
}
export const mine = () => [...SITES, ...S.built, ...S.abroad].filter(s => S.b[s[0]].o === 'me');
const kindOf = {}; export const setKinds = kit => { for (const k in kit) if (kit[k].kind) kindOf[k] = kit[k].kind; C.setKit(kit); }; export const kind = type => D.KINDS[kindOf[type]] ? kindOf[type] : 'home';
export const less = c => { const m = (S.origin === 'builder' ? .75 : 1) * (C.tech('carp') ? .9 : 1) * (course('iron') ? .9 : 1) * (1 - C.off('build') * .15); return m < 1 ? Object.fromEntries(Object.entries(c).map(([k, n]) => [k, max(1, round(n * m))])) : c; };
export const buildCost = id => less(D.BUILD[id]?.cost || D.HOUSES[id].cost), upgCost = l => less(D.UPG[l - 1]), claimCost = () => less(D.CLAIM);
export function repairCost(b) { const k = (100 - b.c) / 100; return cheap({ wood: max(1, round(k * 14 * b.l)), scrap: max(1, round(k * 5 * b.l)) }); }
/** Занятые (не построенные) дома. Сколько их можно держать: один, а в посёлке ещё по одному на каждых трёх жителей */
export const held = () => [...SITES, ...S.abroad].filter(s => S.b[s[0]].o === 'me'), room = () => S.d.town ? 1 + floor(S.folk.length / 3) + S.put.filter(p => p.id === 'flag' && p.r).length : 1;
/** Отказ от здания: оно снова ничьё, улучшения остаются в нём */
export function leave(id) { S.b[id].o = null; say(`${site(id)[6] || C.nameOf(site(id)[1])}: больше не твоё`); H.sync(); H.left?.(id); save(); }
/** В главном доме стелют на полу, даже если это магазин: трое поместятся */
const nook = () => { const h = S.d.home && mine().find(s => s[0] === S.d.home); return h && !/home|barracks/.test(kind(h[1])) ? 3 : 0; };
/** Что нужно для посёлка: [готово, что, как] */
export function founding() { const h = mine().find(s => s[0] === S.d.home) || mine()[0], c = h ? round(S.b[h[0]].c) : 0, n = S.folk.length; return [[!!h, 'Своя крыша', 'Займи одно пустое здание: подойди и открой карточку сверху'], [c >= 80, `Крепкие стены: ${min(80, c)} из 80%`, 'Почини свой дом через его карточку'], [num('fire') > 0, 'Очаг', 'Стройка → Нужное → Костёр'], [num('workbench') > 0, 'Верстак', 'Стройка → Нужное → Верстак: без него нечем чинить и строить'], [n >= D.CREW, `Люди: ${min(D.CREW, n)} из ${D.CREW}`, 'Найди выживших и помоги им, места указаны справа'], ...Object.entries(D.STOCK).map(([k, q]) => [total(k) >= q, `${D.ITEMS[k].n}: ${min(q, floor(total(k)))} из ${q}`, D.STOCKT[k]])]; }
export const canFound = () => founding().every(q => q[0]);
export function claim(id) { const b = S.b[id]; if (b.o) return false; if (held().length >= room()) return say(S.d.town ? 'Некому держать ещё одно здание: нужно по три жителя на каждое' : 'Одному хватит одного дома', 'bad'), false; if (!pay(claimCost())) return say('Не хватает материалов', 'bad'), false; b.o = 'me'; say('Здание теперь твоё', 'good'); xp(20); H.sync(); H.claimed?.(id); check(); return true; }
export function repair(id) { const b = S.b[id]; if (b.c >= 100) return; if (!pay(repairCost(b))) return say('Не хватает материалов', 'bad'); b.c = 100; say('Здание отремонтировано', 'good'); xp(10); train('craft', 4); S.fixed = 1; H.sync(); check(); return true; }
/** Цена следующего уровня, если его можно строить; стройку по времени ведёт daily.js */
export function canUp(id) { const b = S.b[id]; if (b.l > 4 || b.o !== 'me') return null; if (b.c < 60) return say('Сначала почини здание', 'bad'), null; if (!has(upgCost(b.l))) return say('Не хватает материалов', 'bad'), null; return upgCost(b.l); }
export function raise(id) { const b = S.b[id]; b.l++; S.fixed = 1; say(`${C.nameOf(site(id)[1])}: ${b.l} уровень`, 'good'); xp(30 * (b.l - 1)); H.sync(); check(); return true; }
export function upgrade(id) { const c = canUp(id); return c && pay(c) && raise(id); }
/** Сумма баффов уровней по всем своим зданиям: по одному на каждый уровень со второго */
export const bf = key => mine().reduce((a, s) => { const b = S.b[s[0]]; if (b.l < 2 || b.c < 30) return a; for (const q of (D.LVL[kind(s[1])] || D.LVL.home).slice(0, b.l - 1)) if (q[0] === key) a += q[1]; return a + (spec(s[0])?.fx[key] || 0); }, 0);
/** Профиль здания: { v, fx } или null */
export const spec = id => { const b = S.b[id]; return b.sp ? D.SPEC[kind(site(id)[1])]?.[b.sp]?.[1] : null; };
export function setSpec(id, k) { const b = S.b[id]; if (b.o !== 'me' || b.l < 3 || b.sp === k || !D.SPEC[kind(site(id)[1])]?.[k]) return; if (!pay(D.SPECCOST)) return say('Не хватает материалов', 'bad'); b.sp = k; say(`Профиль: ${D.SPEC[kind(site(id)[1])][k][0]}`, 'good'); xp(25); H.sync(); return true; }
const cel = k => mine().filter(s => S.b[s[0]].cel?.k === k).length;   // подвалы, занятые под k
export const val = (k, f = (b, v) => v) => mine().reduce((a, s) => { const b = S.b[s[0]]; return kind(s[1]) === k ? a + f(b, D.KINDS[k].v[b.l - 1]) * (1 + (b.up || 0) * D.FLOOR_UP) * (D.BIG[s[1]] || 1) * (spec(s[0])?.v || 1) * (b.c < 30 ? .4 : 1) : a; }, 0), num = id => S.put.filter(p => p.id === id).length;
/** Ток: генератор тянет восемь нагрузок, цеха и больницы весят вдвое. Сеть работает без генератора */
export function power() {
  const grid = !!C.tech('grid'), g = S.put.filter(p => p.id === 'generator' && !p.off).reduce((a, p) => a + Estate.mul(p), 0), reg = baseReg(), load = mine().filter(s => regOf(s[0]) === reg).reduce((a, s) => a + (/factory|lab|clinic/.test(kind(s[1])) ? 2 : 1), 0) + num('turret') + S.put.filter(p => p.id === 'tower' && D.TOWERW[p.w]?.power).length, dam = River.watts(), cap = g * 8 + dam, rest = max(0, load - dam), burn = grid || !g || !rest ? 0 : round(max(.6, rest * .3) * 10) / 10;
  const why = grid ? '' : !g && !dam ? 'Генератора нет' : rest && g && (S.stock.fuel || 0) <= 0 ? 'Нет топлива на складе' : load > cap ? 'Перегрузка: нужен ещё генератор' : ''; return { on: !why, why, grid, load, cap, burn };
}
/** Что курс посёлка делает с выработкой за день */
const COURSE_FX = { war: { can: 1.1 }, gold: { tokens: 1.35 }, mind: { parts: 1.2, can: .9 }, bread: { can: 1.25, scrap: .9, stone: .9 }, iron: { wood: 1.25, stone: 1.25, scrap: 1.25 } };
/** Сводка поселения */
export function town() {
  const L = S.d.laws, j = k => S.folk.filter(f => f.job === k).length, e = k => S.folk.reduce((a, f) => a + (f.job === k ? D.PROS[f.pro]?.[1] === k ? (k === 'guard' ? 2 : 1.6) : 1 : 0) * (pal(f) ? 1.2 : 1), 0) * [1, 1, .8][L.work === 2 ? 2 : 0] * (L.work === 1 ? 1.25 : 1) * (L.food === 1 ? 1.2 : 1) * max(.3, 1 - S.d.sick * .18) * (S.d.now ? .5 : 1), law = [1, 1, .8][L.work === 2 ? 2 : 0] * (L.work === 1 ? 1.25 : 1) * (L.food === 1 ? 1.2 : 1) * max(.3, 1 - S.d.sick * .18) * (S.d.now ? .5 : 1), net = power(), lit = net.on, tem = C.temper(), pw = (S.d.town ? .85 + .3 * S.d.plan : 1) * (lit ? 1.25 : 1) * (C.tech('ai') ? 1.15 : 1) * (tem === 'hard' ? 1.1 : 1) * (1 + Clans.fx('work') * (Clans.fx('work') > 0 ? .08 : .1)) * (Clans.gov('martial') ? 1.05 : 1) * Care.work(), mor = (.5 + S.morale / 120) * D.WAGE[S.d.wage][4], craft = 1 + Ward.pow('craft') * .06 + bf('craft') / 100, homey = Ward.pow('home'), farm = Estate.sum('farm'), fk = Season.crop() * (1 + Ward.pow('farm') * .06) * (C.tech('agro') ? 1.25 : 1) * (S.cars.some(c => c.t === 'tractor' && c.hp >= 40) ? 1.25 : 1) * (C.tech('meadow') ? 1.3 : 1) * (1 + C.off('agro') * .2) * (1 + min(3, (S.d.nodes || []).filter(n => n.tame).length) * .2) * Care.soil() * (1 + Estate.proj('soil') * .08) * Estate.crops().food, farmCap = round(farm * 2) + (val('farm') ? 3 : 0), W = C.works(law * mor * pw * craft), day = { ...W.day }, put = (k, v) => { if (v) day[k] = (day[k] || 0) + v; }, homes = mine().filter(s => kind(s[1]) === 'home').length;
  const def = round(((j('guard') && e('guard') || 0) * 4 * (L.night ? 1.25 : 1) * (L.sick === 2 ? 1.15 : 1) + S.put.reduce((a, p) => a + (p.id === 'turret' && !lit ? 0 : Estate.defOf(p)), 0) + val('police') + val('barracks') * .6 + C.fsum('arms') + bf('def') + cel('bunk') * 6 + (S.routes.length ? 2 : 0) + S.d.union.length * 4 + S.d.dip.aid.length * 5) * (1 + .3 * (S.d.rim || 0)) * (1 + Clans.fx('arms') * .12) * (Clans.gov('martial') ? 1.3 : Clans.gov('trade') ? .85 : 1) * (1 + C.off('guard') * .25) * (1 + Ward.pow('guard') * .07) * (C.custom() === 'order' ? 1.15 : 1) * (course('war') ? 1.25 : course('gold') ? .9 : 1) * Care.guard() * (1 + Estate.proj('guard') * .06) * (S.sk.leader > 4 ? 1.1 : 1)), safe = 1 + min(.3, def / 200);
  put('wood', e('wood') * 7 * mor * pw); if (Season.winter() && !C.tech('heat')) put('wood', -S.folk.length * .4 * Care.wood()); if (L.boil) put('wood', -2); put('scrap', e('scrap') * 4 * mor * pw * craft); put('stone', e('scrap') * 1.2 * mor * pw); put('parts', (e('scrap') * .7 + val('garage') + C.fsum('bench')) * pw); put('can', (min(e('farm'), farmCap) * 4 * mor + val('farm')) * pw * fk + min(e('hunt'), 6) * 2.6 * mor + Estate.sum('greenhouse') * 7 * fk / Season.crop() + (C.tech('edible') ? S.d.sick * 3 : 0)); put('cloth', min(e('hunt'), 6) * .6 * mor); put('water', Estate.sum('well') * 14 + num('pumptower') * 30 + 2); put('fuel', val('gas') - net.burn); for (const k of ['fuel', 'parts', 'scrap', 'can', 'water', 'cloth']) put(k, bf(k)); if (cel('mush')) put('can', cel('mush') * 4); if (cel('still')) put('tokens', cel('still') * 7); put('honey', Estate.sum('apiary') * 3 * H.honey() * (C.tech('meadow') ? 2 : 1)); put('tokens', (bf('tokens') + Estate.sum('stall') * 5 + S.folk.length * .8 * mor * D.TAX[S.d.tax][1] * 2) * (1 + C.off('trade') * .25) * (1 + Ward.pow('trade') * .08) * (C.custom() === 'deal' ? 1.15 : 1) * (Clans.gov('trade') ? 1.25 : 1)); { const c = Estate.crops().out, y = Estate.yards().day; for (const k in c) put(k, c[k] * (k === 'tokens' ? 1 : fk)); for (const k in y) put(k, y[k]); } if (Clans.fx('new') > 0) put('tokens', Math.ceil(Clans.crowd('new').length / 3)); if (day.tokens > 0) day.tokens *= safe; if (num('turret')) put('ammo9', -4 * num('turret')); day.wood ??= 0; day.can ??= 0; day.tokens ??= 0;
  const eat = S.folk.length * (L.food === 2 ? 1 : 1.5) * (1 - C.fmax('stove') / 100) * (tem === 'kind' ? 1.05 : 1) * Care.eats();
  if (S.sk.leader > 3) for (const k of ['wood', 'stone', 'scrap']) if (day[k] > 0) day[k] *= 1.1;
  for (const [c, q] of Object.entries(COURSE_FX)) if (course(c)) for (const [k, v] of Object.entries(q)) if (day[k] > 0) day[k] *= v;
  return { eat, food: (day.can || 0) + (day.bread || 0), pay: C.payroll(), pow: law * mor * pw, busy: S.folk.filter(f => f.job !== 'free').length, pop: S.folk.length, day, mood: W.mood + Estate.yards().mood + Estate.proj('clean') * 2 + min(10 + min(14, S.folk.length * .25), S.put.reduce((a, p) => a + (D.BUILD[p.id].cheer || 0), 0)) + min(6, cel('still') * 2) + min(6, (S.d.wk?.wet || 0) * .8) + D.TAX[S.d.tax][2] + (C.tech('heat') ? 10 : 0) + ({ war: -4, bread: 4, iron: -3 }[S.d.course] || 0) + ({ kind: 6, hard: -6 }[tem] || 0), farmRoom: farmCap - j('farm'), beds: -Care.spooked() + nook() + floor(val('home')) + round(Estate.sum('tent') * 2) + val('barracks') + C.fsum('bed') + (C.tech('heat') ? homes : 0) + floor(homey) + bf('beds') + cel('bunk') * 3, cap: 100 + cel('store') * 150 + bf('cap') + round(Estate.sum('storage') * 100) + val('warehouse') + C.fsum('rack'), power: lit, net, def, safe, jobs: Object.fromEntries(Object.keys(D.JOBS).map(k => [k, j(k)])),
    drink: S.folk.length * 1.5, med: val('clinic') + S.put.filter(p => p.id === 'medtent' && !p.off).reduce((a, p) => Math.max(a, Estate.mul(p)), 0) + (val('clinic') ? C.fmax('med') : 0) + C.off('med'), slots: 1 + val('station') + (C.tech('roads') ? 1 : 0) + (C.off('trade') ? 1 : 0) };
}
/** Друг: с ним часто говорят и помнят, что он любит. Работает за двоих с пятой частью */
export const pal = f => (f.fr || 0) >= 60;
/** Из чего складывается настроение: [что, сколько] */
export const moodParts = T => [...Care.moods(), ...(S.d.buff || []).map(b => [b.n, b.v]), ['Спокойный быт', 36], ['Теснота и ссоры', -round(min(45, max(0, T.pop - 12) * .8))], ['Церковь', val('church')], ['Твоё лидерство', S.sk.leader * 5], ['Еда', S.hungry ? -24 : (S.stock.bread || 0) >= 1 ? 15 : 10], ['Вода', S.dry ? -22 : 6], ['Холод в домах', Season.winter() && !C.tech('heat') && (S.stock.wood || 0) < 1 ? -16 : 0], ['Жильё', T.beds < T.pop ? -18 : 6], ['Планировка', S.d.town ? round((S.d.plan - .5) * 16) : 0], ['Кровати и уют', C.fmoodBed()], ['Ухоженные здания', min(20, bf('mood'))], ['Друзья', min(8, S.folk.filter(pal).length * 2)], ['Обычай милосердия', C.custom() === 'mercy' ? 6 : 0], ['Музыка в эфире', S.d.air === 1 ? 6 : 0], ['Автобус ходит', S.d.bus.run ? 4 : 0], ['Память о празднике', S.day - (S.d.fair ?? -99) < 4 ? 8 : 0], ['Чувство защиты', min(12, T.def / 3)], [T.power ? 'Электричество' : 'Темнота по вечерам', T.power ? 6 : T.pop > 5 ? -5 : 0], ['Жилые районы', Ward.pow('home') * 2], ['Законы', [0, -7, -16][S.d.laws.food] + [0, -6][S.d.laws.night] + [0, -10, 8][S.d.laws.work]], ['Зарплата', D.WAGE[S.d.wage][2]], ['Старожилы', round(Clans.fx('old') * 5)], ['Военное положение', Clans.gov('martial') ? -9 : 0], ['Грибница рядом', C.tech('edible') ? 0 : -S.d.sick * 5], ['Красота, налоги и лавки', T.mood]];
export const hasBase = () => mine().length > 0 || num('flag') > 0;
function hour() {
  C.hour(); if (!hasBase()) return; const T = town(), st = S.stock; if (S.d.lit !== T.power) { if (S.d.lit) say(`Свет погас. ${T.net.why}`, 'bad'); S.d.lit = T.power; H.sync(); } for (const [k, v] of Object.entries(T.day)) if (v) st[k] = max(0, v < 0 ? (st[k] || 0) + v / 24 : clamp((st[k] || 0) + v / 24, 0, max(T.cap, st[k] || 0)));
  let eat = T.eat / 24; for (const k of ['bread', 'can']) { const n = min(eat, st[k] || 0); st[k] = (st[k] || 0) - n; eat -= n; } st.water = (st.water || 0) - T.drink / 24; const dry = st.water < 0; st.water = max(0, st.water);
  S.dry = dry && T.pop ? 1 : 0; S.hungry = eat > 1e-6 && T.pop ? 1 : 0; const goal = clamp(moodParts(T).reduce((a, q) => a + q[1], 0), 0, 100); S.morale += (goal - S.morale) * .08;
  if (T.pop && S.morale < 16 && random() < .12) { const f = S.folk.filter(f => !f.post && f.job !== 'away').pop(); if (!f) return; S.folk.splice(S.folk.indexOf(f), 1); say(`${f.n}: ушёл из поселения`, 'bad'); H.sync(); }
}
/** Путь цел и паровоз на ходу: гильдия возит товар поездом */
export const cargo = () => !!S.d.train?.ok && S.d.rail.every(Boolean);
/** Аварийный дом (ниже 25%) раз в несколько дней роняет этаж. Предупреждает экран деревни */
function ruin() { const s = mine().find(s => S.b[s[0]].c < 25 && random() < .22); if (!s || !S.d.town) return; const b = S.b[s[0]]; b.c = 8; if (b.l > 1) b.l--; S.morale = max(0, S.morale - 5); say(`${s[6] || C.nameOf(s[1])}: рухнула кровля${b.l < 3 && b.sp ? ', профиль потерян' : ''}. Чини аварийное вовремя`, 'bad'); if (b.l < 3) delete b.sp; C.log(`Обвал: ${(s[6] || C.nameOf(s[1])).toLowerCase()}`); }
function dawn() {
  if (S.d.infl) S.d.infl = S.d.infl > .02 ? S.d.infl * .92 : 0; for (const k in S.px) S.px[k] = 1 + (S.px[k] - 1) * .75; for (const r of S.routes) { const f = C.who(r), q = S.d.vol[r] || 1; if (Object.entries(f.want).every(([k, n]) => (S.stock[k] || 0) >= n * q)) { for (const [k, n] of Object.entries(f.want)) S.stock[k] -= n * q; for (const [k, n] of Object.entries(f.give)) S.stock[k] = (S.stock[k] || 0) + round(n * q * tradeMul() * (H.gain?.(r) ?? 1) * (r === 'vok' && cargo() ? 1.3 : 1)); S.d.know += (f.kn || 0) * q; S.rel[r] = min(100, S.rel[r] + 2); say(r === 'vok' && cargo() ? 'Товарный состав гильдии: груза на треть больше' : `Караван: ${f.n} привезла товар`, 'good'); } else say(`Каравану (${f.n}) нечего взять со склада`, 'bad'); }
  for (const b of Object.values(S.b)) if (b.o === 'me') b.c = max(5, b.c - (C.tech('mason') ? .5 : 1)); ruin(); C.dawn(); if (S.d.town) { train('leader', min(5, S.folk.length / 4)); if (S.d.auto.mend) { const n = C.mend(); if (n) say(`Жители залатали зданий: ${n}`, 'good'); } if (S.d.auto.jobs && !C.officer('premier')) C.assign(); } if (!S.d.town) { if (num('fire') && mine().length && S.folk.length < D.CREW && random() < .3) H.event('join', newcomers(1)); } else if (hasBase()) { const T = town(); if (T.beds > T.pop && S.morale > 35 && Care.trade() && random() < (C.tech('voice') || S.d.air === 2 ? 1 : [.75, .95, .4][S.d.laws.sick])) H.event('join', newcomers(min(T.beds - T.pop, 1 + (S.d.air === 2) + (random() < .4) + (S.day > 8 && random() < .4)))); }
  H.event('dawn'); save();
}
/** Выручка караванов: поезд, дороги, уложенное полотно */
export const tradeMul = () => Care.trade() * Trade.trade() * River.bumps() * (course('gold') ? 1.2 : 1) * (S.d.train.ok ? 1.5 : 1) * (C.tech('roads') ? 1.25 : 1) * (1 + min(.4, num('road') * .02)) * (S.d.dip.res?.k === 'trade' ? 1.25 : 1) * (1 + bf('trade') / 100);
/** Выигрыш за игры: чем чаще побеждаешь за день, тем меньше охотников ставить против тебя */
export const purse = n => { const w = S.d.win?.[0] === S.day ? S.d.win[1] : 0; S.d.win = [S.day, w + 1]; n = max(1, round(n * max(.2, .75 ** w))); add('tokens', n); return n; };
export const newcomers = n => { const used = new Set((S?.folk || []).map(f => f.n)); return Array.from({ length: n }, () => { const nm = pick(D.NAMES.filter(q => !used.has(q)).concat(used.size < D.NAMES.length ? [] : D.NAMES)); used.add(nm); const f = D.isFem(nm); return { n: nm, m: f ? 'hero_f' : 'hero_m', look: { hair: f ? 'hair_long' : 'hair_short', hairColor: pick(D.LOOK.hair), skin: pick(D.LOOK.skin), jacket: pick(D.LOOK.jacket), pants: pick(D.LOOK.pants) }, job: 'free', pro: pick(Object.keys(D.PROS)), sec: random() < .7 ? random() < [.18, .45, .05][S.d.laws.sick] ? 'sick' : pick(['brother', 'deserter', 'thief', 'teacher']) : null, day: S.day }; }); };
export function join(list) { S.folk.push(...list); S.morale = min(100, S.morale + 1); say(`В поселении ${S.folk.length} жит.`, 'good'); xp(15); train('leader', 6 * list.length); if (S.d.auto.jobs && S.d.town && !C.officer('premier')) C.assign(); H.sync(); check(); }
export const jobName = f => f.post ? D.OFFICES[f.post].n : f.ln ? { n: 'Горняк', w: 'Охрана рудника', d: 'Возчик', g: 'Охрана каравана' }[f.lr] : f.job === 'away' ? 'В вылазке' : f.job === 'mate' ? 'Идёт с тобой' : D.JOBS[f.job] || 'Отдых';
export function job(k, d) { if (d > 0) { const f = S.folk.find(f => f.job === 'free'); if (f) f.job = k; } else { const f = S.folk.find(f => f.job === k); if (f) f.job = 'free'; } H.sync(); }
export const store = (id, n) => { n = min(n, count(id), max(0, floor(town().cap - (S.stock[id] || 0)))); if (n > 0) { take(id, n); S.stock[id] = (S.stock[id] || 0) + n; } }, fetchIt = (id, n) => { n = min(n, floor(S.stock[id] || 0)); if (n > 0) { S.stock[id] -= n; add(id, n); } };
/** Ход времени. h — часы игры. */
export function time(h) { const a = S.t; S.t += h; for (let i = floor(a) + 1; i <= floor(S.t); i++) hour(); if (a < 6 && S.t >= 6 || S.t >= 30) dawn(); const eve = S.t >= 24; if (eve) { S.t -= 24; S.day++; } if (perk('spirit')) S.morale = max(40, S.morale); if (C.tech('vacc') && S.d.inf > 0) S.d.inf = max(0, S.d.inf - h * .8); if (eve) save(1); }
export function body(dt, run, inCar, chill) { const h = S.h, k = 24 / D.DAY * dt, v = 1 - S.sk.vitality * .07; h.hun = max(0, h.hun - 2.9 * k * v * (1 - gear('cozy') * .15) * (chill ? gear('cozy') ? 1.1 : 1.6 : 1) * (run ? 1.7 : 1)); h.thi = max(0, h.thi - 3.7 * k * v * (run ? 1.8 : 1) * (inCar ? 1 : 1 + Season.heat() * .5)); if (h.regen > 0) { const r = min(h.regen, 3.2 * dt); h.regen -= r; h.hp = min(maxHp(), h.hp + r); } else if (h.hun > 60 && h.thi > 60 && (S.d.inf < 75 || S.d.end)) h.hp = min(maxHp(), h.hp + (S.sk.vitality > 3 ? .5 : .25) * dt); if (h.hun <= 0 || h.thi <= 0) h.hp -= .8 * dt; h.st = clamp(h.st + (run && !inCar ? perk('runner') ? -5.5 : -11 : (h.thi > 5 ? 16 : 7) * (S.sk.vitality > 1 ? 1.3 : 1)) * dt, 0, 100); }

// ---------- торговля и фракции ----------
export const price = (id, sell) => { const k = (S.px[id] ?? 1) * (S.d.inf >= 50 && !sell ? 1.25 : 1) * (sell ? 1 : 1 + (S.d.infl || 0)), l = 1 + S.sk.leader * .04 + (perk('trade') ? .12 : 0); return max(1, sell ? floor(D.ITEMS[id].p * .55 * k * l) : Math.ceil(D.ITEMS[id].p * 1.15 * k / l)); };
export function buy(id, n = 1) { const p = price(id) * n; if (count('tokens') < p) return say('Не хватает жетонов', 'bad'); take('tokens', p); add(id, n); S.px[id] = min(2.2, (S.px[id] ?? 1) + .02 * n); train('leader', 1); return true; }
export function sell(id) { if (!count(id) || id === 'tokens') return; const p = price(id, 1); take(id, 1); add('tokens', p); S.px[id] = max(.35, (S.px[id] ?? 1) - .025); return true; }
export const GOODS = { gas: ['mask', 'filter', 'can', 'water', 'bandage', 'medkit', 'knife', 'machete', 'fireaxe', 'cleaver', 'wrench', 'pistol', 'uzi', 'ammo9', 'shells', 'shotgun', 'pump', 'smg', 'parts', 'fuel', 'cloth'], light: ['bull', 'ammo9', 'ammo7', 'shells', 'grenade', 'rifle', 'medkit', 'filter', 'water'], mine: ['stone', 'scrap', 'metal', 'sledge', 'shovel', 'flail', 'crowbar', 'fuel', 'parts', 'grenade'], lake: ['can', 'veg', 'water', 'spear', 'harp', 'fork', 'bow', 'arrow', 'cloth', 'herb'], monk: ['herb', 'honey', 'bread', 'water', 'bandage', 'serum', 'cloth'], air: ['fuel', 'parts', 'ammo7', 'flare', 'baton', 'smg', 'flamer', 'mask', 'filter'], bunker: ['serum', 'medkit', 'filter', 'mask', 'sniper', 'parts'], vok: ['filter', 'flask', 'arrow', 'grenade', 'parts', 'fuel', 'scrap', 'rifle', 'ammo7', 'ammo9', 'crossbow', 'bolts', 'junk', 'disc', 'medkit', 'can', 'wood', 'stone', 'sledge'], bar: ['ak', 'bull', 'gl', 'grenade', 'sniper', 'sabre', 'knuck', 'katana', 'smg', 'ammo7', 'ammo9', 'serum', 'medkit', 'honey', 'filter', 'parts'], zar: ['veg', 'can', 'water', 'wood', 'spear', 'herb', 'parts', 'cloth'] };
export function gift(f) { const c = C.who(f).want; if (!pay(c)) return say('Нужно: ' + costText(c), 'bad'); S.rel[f] = min(100, S.rel[f] + 9); say('Подарок принят, отношения лучше', 'good'); H.sync(); return true; }
export function route(f) { const i = S.routes.indexOf(f); if (i >= 0) return H.shut?.(f), S.routes.splice(i, 1), say('Торговый путь закрыт'); if (!S.d.town) return say('Торгуют с посёлком, а не с бродягой: сначала оснуй его', 'bad'); if (S.rel[f] < 30) return say('Нужны отношения от 30', 'bad'); if (S.routes.length >= town().slots) return say('Нужна станция: путей больше нельзя', 'bad'); S.routes.push(f); H.opened?.(f); say('Торговый путь открыт', 'good'); xp(40); check(); return true; }
export const costText = c => Object.entries(c).map(([k, n]) => `${D.ITEMS[k].n.toLowerCase()} ${n}`).join(', ');

// ---------- задания ----------
const DONE = { gather: () => (S.got.wood || 0) >= 6 && (S.got.stone || 0) >= 3, axe: () => S.got.axe, eat: () => S.ate, claim: () => mine().length, hall: () => C.hall(), tech: () => S.d.tech.length, fire: () => num('fire'), repair: () => S.fixed || mine().some(s => S.b[s[0]].c >= 80), car: () => S.cars[0].hp >= 40 && S.cars[0].fuel > 0, pop: () => S.folk.length >= D.CREW, found: () => S.d.town && !S.d.sg?.first, power: () => town().power, route: () => S.routes.length, free: () => false, signal: () => S.d.con.length, supply: () => Object.entries(D.SHIP.need).every(([k, n]) => total(k) >= n), convoy: () => S.d.ship, myc: () => S.d.burnt > 0, cure: () => S.d.end };
const SAGA = ['pocket', 'parents', 'efim', 'lesson', 'mole', 'night', 'flat', 'meat', 'deaf', 'driver', 'door', 'nurse', 'trade', 'farewell'];   /* эти задания закрывает saga.js */
export const doneQuest = id => SAGA.includes(id) ? !!S.d.sg?.did.includes(id) : D.NOTES[id] ? S.notes.includes(id) : DONE[id]();
const skip = () => { while (S.d.qdone.includes(D.QUESTS[S.q]?.id)) S.q++; };
export function check() { let q; skip(); while ((q = D.QUESTS[S.q]) && doneQuest(q.id)) { S.q++; skip(); S.d.qid = D.QUESTS[S.q]?.id; say(`Выполнено: ${q.n}`, 'good'); xp(30 + S.q * 10); add('tokens', 3 + S.q); H.quest(q.id, S.d.qid); } S.d.qid = D.QUESTS[S.q]?.id; }
// лавки государств торгуют своим; у ручных участков есть ещё четыре особые
for (const [k, s] of Object.entries(STATES)) GOODS[k] = [...new Set(s.goods.map(g => g === 'molotov' ? 'flask' : g))].filter(g => D.ITEMS[g]);
Object.assign(GOODS, { arms: ['ak', 'lmg', 'dmr', 'revolver', 'smg', 'shotgun', 'ammo7', 'ammo9', 'shells', 'grenade', 'rpg', 'rocket'], nord: ['can', 'bow', 'arrow', 'cloth', 'herb', 'fuel', 'medkit'], volc: ['flask', 'metal', 'stone', 'fuel', 'mask', 'filter'], ref: ['can', 'water', 'cloth', 'bandage', 'knife'] });

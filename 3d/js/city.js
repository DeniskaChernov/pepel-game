// Город: технологии и сплавы, мебель, должности и премьер, вылазки, дальние поселения, союз, предприятия. Состояние в S.d.
import * as D from './data.js';
import * as R from './game.js';
import { STATES } from './lands.js';
import * as Ward from './ward.js';
import * as Clans from './clans.js'; import * as Care from './care.js';
import * as States from './states.js';
import * as Toil from './toil.js';
import * as Estate from './estate.js';

const { min, max, floor, round, ceil, random } = Math, pick = a => a[floor(random() * a.length)], ri = (a, b) => a + floor(random() * (b - a + 1)), say = (t, k) => R.H.msg(t, k);
export const fresh = () => ({ town: 0, met: [], plan: .5, deed: {}, mem: [], pal: 1, tut: {}, hunted: 0, kid: null, windy: 0, know: 0, tech: [], tries: [], name: 'Рассвет', duty: { jobs: 1, build: 1, fix: 1, stock: 1, scout: 0, gifts: 0, study: 0 }, trips: [], con: [], union: [], uname: '', vol: {}, tax: 1, log: [], ev: 30, tid: 1, jobs: [], att: null, perk: [], eq: {}, auto: { gather: 0, loot: 1, eat: 1, heal: 1, fight: 0, store: 1, jobs: 1, mend: 1 }, lastD: 0, side: {}, trust: 0, ship: 0, fair: -99, bus: { ok: 0, at: 1, seen: [] }, air: 0, court: null, cust: { mercy: 0, order: 0, deal: 0 }, acts: [], evn: 0, told: [], bosses: {}, raids: 0, bandits: 0, seenDead: [], qv: 2, wage: 0, ord: {}, spoke: {}, gov: 'chief', kin: Clans.fresh(), dip: States.fresh(), land: 0, rim: 0 });
export const tech = id => R.S.d.tech.includes(id), who = id => D.FACTIONS[id] || D.CONTACTS[id] || STATE[id] || D.FOLKS[id] || D.FOLKS.any;
const STATE = Object.fromEntries(Object.entries(STATES).map(([k, s], i) => [k, { ...s, hex: s.c, c: 5 + i }]));
const mul = c => Object.fromEntries(Object.entries(c[0]).map(([k, n]) => [k, max(1, ceil(n * c[1]))]));

// ---------- мебель: число мест каждого вида берётся из моделей ----------
const slots = {}, titles = {}; export const nameOf = id => D.BUILD[id]?.n || titles[id] || id; export function setKit(kit) { for (const k in D.HOUSES) titles[k] = kit[k]?.title; for (const [k, m] of Object.entries(kit)) if (m.furn) { slots[k] = {}; for (const f of m.furn) slots[k][f[0]] = (slots[k][f[0]] || 0) + 1; if (/home|hall|barracks|clinic|food/.test(m.kind)) slots[k].cozy = 1; } }
export const furnOf = type => slots[type] || {}, furLvl = (id, t) => R.S.b[id].f?.[t] || 1;
const each = (t, f) => { for (const s of R.mine()) { const n = furnOf(s[1])[t]; if (n) f(D.FURN[t], furLvl(s[0], t) - 1, n); } };
export const fsum = t => { let a = 0; each(t, (F, l, n) => a += F.v[l] * n); return a; }, fmax = (t, base = 0) => { let a = base; each(t, (F, l) => a = max(a, F.v[l])); return a; };
export const fmoodBed = () => { let a = 0; each('bed', (F, l) => a = max(a, F.mood[l])); return a + min(12, fsum('cozy')); };
export function furCost(id, t) { const l = furLvl(id, t); return l > 2 ? null : R.less(mul([D.FURN[t].c[l - 1], .5 + .5 * furnOf(R.site(id)[1])[t]])); }
export function furUp(id, t) {
  const b = R.S.b[id], l = furLvl(id, t); if (b.o !== 'me' || l > 2) return; if (l > b.l) return say(`Сначала улучши само здание до ${l} уровня`, 'bad'); if (!R.pay(furCost(id, t))) return say('Не хватает материалов', 'bad');
  (b.f ||= {})[t] = l + 1; say(`${D.FURN[t].l[l]}: готово`, 'good'); R.xp(12); R.H.sync(); return true;
}

// ---------- уровень героя и знания ----------
/** Потолок уровня задают жильё и казарма: чем лучше дом, тем дальше растёт герой */
export function cap() { let c = 6; for (const s of R.mine()) { const k = R.kind(s[1]), l = R.S.b[s[0]].l; if (k === 'home') c = max(c, 7 + l * 4); if (k === 'barracks') c = max(c, 12 + l * 8); } return c; }
export const xpMul = () => (1 + fmax('train') / 100) * (1 + R.bf('xp') / 100);
export function learnXp(n) { const S = R.S; if (S.xp < n) return say('Не хватает опыта', 'bad'); S.xp -= n; S.d.know += n / 10; say(`+${n / 10} знаний`, 'good'); return true; }
export function learnPt() { const S = R.S; if (S.pts < 1) return; S.pts--; S.d.know += 15; say('+15 знаний', 'good'); }
export const know = () => (R.bf('know') + (R.S.folk.length ? 1 : 0) + (tech('write') ? 2 : 0) + R.val('lab') + R.val('school') + R.num('library') * 2 + fsum('lab') + fsum('desk') + off('sci') * 3 + Ward.pow('sci') * .7 + R.S.d.mem.filter(q => q.got).length * .5 + R.S.d.union.reduce((a, id) => a + (D.CONTACTS[id]?.kn || 0) * .5, 0)) * (1 + R.gear('mentor'));
export const techCost = id => D.ERACOST[D.TECH[id].e], open = id => (D.TECH[id].need || []).every(tech);
export function study(id) { const d = R.S.d, c = techCost(id); if (tech(id) || !open(id) || d.know < c) return; d.know -= c; d.tech.push(id); say(`Открыто: ${D.TECH[id].n}`, 'good'); R.xp(20); R.H.sync(); R.check(); return true; }
/** Сплав: попытка стоит 4 знания, удачная открывает третью технологию */
export function fuse(a, b) {
  const d = R.S.d, key = [a, b].sort().join('+'); if (a === b || d.know < 4) return say(d.know < 4 ? 'Нужно 4 знания' : 'Выбери две разные', 'bad'); if (d.tries.includes(key)) return say('Эту пару уже пробовали'); d.know -= 4; d.tries.push(key);
  const f = Object.entries(D.FUSE).find(([, f]) => [...f.of].sort().join('+') === key); if (!f) return say('Не сплавилось. Идеи не подошли друг другу', 'bad'), null; d.tech.push(f[0]); R.xp(60); say(`Сплав: ${f[1].n}`, 'good'); R.H.sync(); return f[0];
}
export const era = () => R.S.d.tech.reduce((a, t) => max(a, D.TECH[t]?.e ?? 0), 0);

// ---------- должности ----------
export const officer = k => R.S.folk.find(f => f.post === k), off = k => { const f = officer(k); return f ? D.OFFICES[k].pro && D.OFFICES[k].pro === f.pro || k === 'sci' && f.sec === 'teacher' ? 1.5 : 1 : 0; };
export const hall = () => R.mine().find(s => s[1] === 'hall'), seats = () => hall() ? fmax('council', 3) + (Clans.gov('council') ? 2 : Clans.gov('realm') ? 1 : 0) : 0, temper = () => officer('premier')?.tem;
export function appoint(k, i) { const S = R.S, old = officer(k), f = S.folk[i]; if (old) { delete old.post; old.job = 'free'; } if (f && f !== old) { if (!old && S.folk.filter(q => q.post).length >= seats()) return say('Мест в совете больше нет: улучши стол', 'bad'); f.post = k; f.job = 'post'; if (k === 'premier') f.tem ||= pick(Object.keys(D.TEMPER)); say(`${f.n}: ${D.OFFICES[k].n.toLowerCase()}`, 'good'); } R.H.sync(); }
export const log = t => { const l = R.S.d.log; l.unshift(`День ${R.S.day}. ${t}`); l.length = min(l.length, 9); };
/** Расставляет свободных по нуждам: еда, охрана, цеха, потом дерево и лом. Возвращает, сколько людей получили дело */
export function assign() {
  const S = R.S, st = S.stock, T0 = R.town(), free = () => S.folk.filter(f => f.job === 'free'), crops = T0.eat * (((st.can || 0) + (st.bread || 0)) < T0.eat * 4 ? 1.5 : 1.15) + 1, set = (job, pro) => { const L = free(), f = L.find(f => f.pro === pro) || L[0]; if (f) f.job = job; return !!f; }; let n = 0;
  while (free().length) { const T = R.town(), thin = T.day.can + (T.day.bread || 0) < crops, soon = k => (st[k] || 0) + (T.day[k] || 0) * 3, dry = T.pop > 6 && (soon('wood') < T.cap * .12 ? 'wood' : soon('stone') < T.cap * .06 ? 'scrap' : ''); if (T.farmRoom > 0 && thin) set('farm', 'agro'); else if (thin && T.jobs.hunt < 6) set('hunt', 'hunt'); else if (T.jobs.guard < max(1, round(T.pop / 6))) set('guard', 'guard'); else if (dry && T.jobs[dry] < T.pop / 3) set(dry, dry === 'wood' ? 'wood' : 'mech'); else if (T.jobs.craft < hands()) set('craft', 'mech'); else if (hands() > 1 && porters() < .9 && T.pop > 7) set('haul', 'scrap'); else { const wood = soon('wood') < min(soon('scrap') * 1.4, soon('stone') * 3); if (min(soon('wood'), soon('scrap'), soon('stone') * 2) > T.cap * 1.2 && T.jobs.guard < T.pop / 3) set('guard', 'guard'); else set(wood ? 'wood' : 'scrap', wood ? 'wood' : 'mech'); } if (++n > 200) break; } return n;
}
/** Мелкий ремонт со склада: посёлок сам латает свои дома, пока хватает материалов. Возвращает число починенных */
export function mend(lim = 70) { const S = R.S; let n = 0; for (const s of R.mine()) { const b = S.b[s[0]]; if (b.c >= lim) continue; const c = R.repairCost(b); if (!Object.entries(c).every(([k, v]) => (S.stock[k] || 0) >= v)) continue; for (const k in c) S.stock[k] -= c[k]; b.c = 100; n++; } return n; }
/** Утренняя рутина премьера: всё, что игрок не хочет делать руками */
function premier() {
  const S = R.S, d = S.d, st = S.stock, u = d.duty; if (!officer('premier')) return; const T0 = R.town(), safe = ceil(payroll() * 3 + S.folk.length);   // казна не ниже трёх зарплат
  /** Берёт материалы со склада, недостающее докупает за жетоны; возвращает, чего не хватило */
  const lack = c => Object.entries(c).filter(([k, n]) => (st[k] || 0) < n).map(([k, n]) => [k, ceil(n - (st[k] || 0))]), list = L => L.map(([k, n]) => `${D.ITEMS[k].n.toLowerCase()} ${n}`).join(', '), stockUp = c => { const L = lack(c), price = ceil(L.reduce((a, [k, n]) => a + n * D.ITEMS[k].p * 1.5, 0)); if (u.stock && price && price <= ((st.tokens || 0) - safe) * .7) { log(`Докуплено: ${list(L)}`); st.tokens -= price; for (const [k, n] of L) st[k] = (st[k] || 0) + n; } return lack(c); }, spend = c => { for (const k in c) st[k] -= c[k]; };
  if (u.jobs) { for (const f of S.folk) if (!f.post && f.job !== 'away') f.job = 'free'; assign(); log(`Люди расставлены: ${Object.entries(R.town().jobs).filter(j => j[1] && D.JOBS[j[0]] && j[0] !== 'free').map(j => `${D.JOBS[j[0]].toLowerCase()} ${j[1]}`).join(', ') || 'работников нет'}`); }
  if (u.build) { let left = 1 + ((st.tokens || 0) > safe + 120) + (['wood', 'scrap'].every(k => (st[k] || 0) > T0.cap * .6)); for (const id of wishes()) {   // не хватает материалов — ждёт два дня и берётся за следующее; нет места — сразу за следующее
      const c = R.buildCost(id), nm = nameOf(id), L = stockUp(c); if (L.length) { if (d.hold?.[0] !== id) d.hold = [id, S.day]; log(`${nm}: ждём ${list(L)}`); if (S.day - d.hold[1] < 2) break; continue; } if (R.H.event('build', id)) { spend(c); d.hold = null; log(`Построено: ${nm.toLowerCase()}`); if (!--left) break; continue; } log(`${nm}: нет места, расширяй границы`); }
    // раз в два дня, когда на складе есть запас, поднимает уровень самого простого дома
    if (S.day % 2 === 0) { const q = R.mine().filter(s => S.b[s[0]].l < 3 && !S.d.dl?.works?.some(w => w.id === s[0]) && S.b[s[0]].c >= 60).sort((a, b) => S.b[a[0]].l - S.b[b[0]].l)[0], c = q && R.upgCost(S.b[q[0]].l); if (c && Object.entries(c).every(([k, n]) => (st[k] || 0) >= n * 1.5 || n * D.ITEMS[k].p * 1.5 <= (st.tokens || 0) * .15) && !stockUp(c).length) { spend(c); S.b[q[0]].l++; log(`Улучшено: ${nameOf(q[1]).toLowerCase()}, уровень ${S.b[q[0]].l}`); } } }
  if (u.stock && !d.wage && (st.tokens || 0) > safe + S.folk.length * 6) { d.wage = 1; log('Казна полна: людям снова платят'); }
  if (u.fix) { let n = 0; for (const s of R.mine()) { const b = S.b[s[0]]; if (b.c < 80) { const c = R.repairCost(b); if (Object.entries(c).every(([k, v]) => (st[k] || 0) >= v)) { for (const k in c) st[k] -= c[k]; b.c = 100; n++; } } } for (const p of S.put) if (p.hp < Estate.hpOf(p) * .7 && st.wood >= 2) { st.wood -= 2; p.hp = Estate.hpOf(p); n++; } if (n) log(`Починено: ${n}`); }
  if (u.stock && T0.net.burn && (st.fuel || 0) < T0.net.burn * 2) { const n = min(6, floor(max(0, (st.tokens || 0) - safe / 2) / 7)); if (n > 0) { st.tokens -= n * 7; st.fuel = (st.fuel || 0) + n; log(`Закуплено топливо для генератора: ${n}`); } }
  if (u.stock) { const need = ceil(T0.eat * 3 - (st.can || 0)), sly = temper() === 'sly' ? 1.2 : 1; if (need > 0) { const n = min(need, floor((st.tokens || 0) / 6)); if (n > 0) { st.tokens -= n * 6; st.can = (st.can || 0) + n; log(`Закуплено еды: ${n}`); } else log('Еды мало, а жетонов на складе нет'); } for (const k of ['wood', 'stone', 'scrap', 'cloth']) { const n = floor((st[k] || 0) - T0.cap * .8); if (n > 4) { st[k] -= n; st.tokens = (st.tokens || 0) + round(n * D.ITEMS[k].p * .5 * sly); log(`Продано лишнее: ${D.ITEMS[k].n.toLowerCase()} ${n}`); } } for (const k of ['wood', 'stone', 'scrap']) if (S.put.some(p => D.BUILD[p.id].make?.inn[k])) { const p = D.ITEMS[k].p * 1.5, n = min(ceil(T0.cap * .3 - (st[k] || 0)), floor(((st.tokens || 0) - safe) * .4 / p)); if (n > 4) { st.tokens -= ceil(n * p); st[k] = (st[k] || 0) + n; log(`Сырьё цехам: ${D.ITEMS[k].n.toLowerCase()} ${n}`); } } if (temper() === 'sly' && random() < .3 && st.tokens > 10) { st.tokens = floor(st.tokens * .9); log('В кассе не сходится десятая часть…'); } }
  if (u.scout && d.trips.length < fmax('map', 0) && S.folk.length > 4 && ((st.can || 0) + (st.bread || 0)) > T0.eat * 1.5) { const k = T0.beds > T0.pop ? 'people' : (st.scrap || 0) < 20 ? 'city' : (st.wood || 0) < 30 ? 'wood' : 'archive'; if (send(k, min(2, floor(S.folk.length / 4)), 1)) log(`Отправлена вылазка: ${D.TRIPS[k].n.toLowerCase()}`); }
  if (u.gifts) { const id = [...Object.keys(D.FACTIONS), ...d.con].filter(f => S.rel[f] < 70 && S.rel[f] > -60).sort((a, b) => S.rel[a] - S.rel[b]).find(f => Object.entries(who(f).want).every(([k, n]) => (st[k] || 0) >= n * 3)); if (id) { for (const [k, n] of Object.entries(who(id).want)) st[k] -= n; S.rel[id] = min(100, S.rel[id] + 9); log(`Подарок: ${who(id).n}`); } }
  if (u.study) { const id = Object.keys(D.TECH).filter(t => !tech(t) && open(t)).sort((a, b) => techCost(a) - techCost(b))[0]; if (id && d.know >= techCost(id)) { study(id); log(`Изучено: ${D.TECH[id].n}`); } }
}

/** Чего посёлку не хватает сильнее всего; пусто, если всё есть. Палатки — только на первое время, дальше дома */
export function wishes() {
  const S = R.S, T = R.town(), st = S.stock, n = id => R.num(id), own = id => R.mine().filter(s => s[1] === id).length, food = (T.day.can || 0) + (T.day.bread || 0), L = [], add = (ok, ...id) => ok && L.push(...id), shop = (id, pop) => T.pop >= pop && n(id) < 1 + floor(T.pop / 25) && (!D.BUILD[id].tech || tech(D.BUILD[id].tech)) && Object.keys(D.BUILD[id].make.inn).every(k => k === 'grain' || (st[k] || 0) > T.cap * .12), homes = ['hut', 'izba', 'dacha', 'house', 'mansard', ...(tech('mason') ? ['brickhouse'] : []), ...((st.brick || 0) >= 20 ? ['town'] : [])];
  add((T.day.water || 0) < T.drink, 'well'); add(T.farmRoom <= 0 && food < T.eat * 1.2, 'farm'); add(T.beds <= T.pop, ...(n('tent') < 3 ? ['tent'] : []), ...homes.sort((a, b) => own(a) - own(b))); add(T.def < min(70, 6 + S.day * 2), 'tower');
  add(T.pop >= 5 && !T.net.grid && T.net.load > T.net.cap && n('generator') < 6, 'generator'); add(['wood', 'can', 'scrap'].some(k => (st[k] || 0) > T.cap * .85) && n('storage') < 5, 'storage'); add(T.pop >= 5 && !T.med && !n('medtent'), 'medtent'); add(T.pop >= 9 && T.med < 2 && !own('clinic'), 'clinic'); add(R.mine().length > 3 && !n('firepost'), 'firepost'); add(T.pop >= 12 && !n('icehouse'), 'icehouse'); add((S.d.care?.rat || 0) > 42 && n('dump') < 4, 'dump');
  add(T.pop >= 10 && n('lantern') < min(10, floor(T.pop / 4)), 'lantern'); L.push(...[['sawmill', 7], ['market', 11], ['field', 13], ['mill', 13], ['weaver', 16], ['kiln', 18], ['smelter', 22], ['pigsty', 15], ['smokehse', 16], ['joinery', 18], ['brewhse', 24]].filter(q => shop(...q)).map(q => q[0])); add(T.pop >= 15 && !own('shop'), 'shop'); add(T.pop >= 20 && !own('diner'), 'diner'); add(T.pop >= 8 && S.morale < 70 && !n('chapel'), 'chapel'); add(T.pop >= 14 && !n('library'), 'library'); add(S.morale < 85 && n('flowers') < 8, 'flowers'); add(n('lantern') < min(12, T.pop / 2), 'lantern'); add(n('bench') < min(6, T.pop / 5), 'bench'); return L.filter(id => !locked(id));
}
export const wants = () => wishes()[0] || '';
// ---------- вылазки ----------
const now = () => R.S.day * 24 + R.S.t;
/** Кого отрывать от дела первым: фермеров последними */
const TURN = ['free', 'wood', 'scrap', 'craft', 'guard', 'mate', 'farm'];
export function send(k, n, auto) {
  const S = R.S, d = S.d, T = D.TRIPS[k], L = S.folk.filter(f => !f.post && f.job !== 'away').sort((a, b) => TURN.indexOf(a.job) - TURN.indexOf(b.job)).slice(0, n); if (auto && L.some(f => f.job === 'farm')) return; if (!hall()) return say('Нужна ратуша', 'bad'); if (d.trips.length >= fmax('map', 0)) return !auto && say('Все группы в пути: улучши стол с картой', 'bad'); if (L.length < n) return !auto && say('Не хватает свободных людей', 'bad'); if ((S.stock.can || 0) < n * 2) return !auto && say(`Нужно ${n * 2} еды на складе`, 'bad');
  S.stock.can -= n * 2; const id = d.tid++; for (const f of L) { f.job = 'away'; f.trip = id; } d.trips.push({ id, k, n, auto, at: now(), until: now() + T.h * (tech('drones') ? .67 : 1) }); say(`Группа ушла: ${L.map(f => f.n).join(', ')}`, 'good'); R.H.sync(); return true;
}
function back(t) {
  const S = R.S, d = S.d, T = D.TRIPS[t.k], L = S.folk.filter(f => f.trip === t.id); d.trips.splice(d.trips.indexOf(t), 1); for (const f of L) { f.job = 'free'; delete f.trip; } if (!L.length) return;
  const risk = T.risk * (tech('ai') ? .5 : 1) * (1 - off('scout') * .3) * (1 - min(.45, L.filter(R.pal).length * .15)) / (1 + (L.length - 1) * .25), hurt = random() < risk; let k = (1 + (L.length - 1) * .7) * (1 + off('scout') * .3) * (tech('armored') ? 1.25 : 1) * (hurt ? .4 : 1), text = [];
  if (hurt && L.length > 1 && random() < .4) { const f = L[0]; S.folk.splice(S.folk.indexOf(f), 1); S.morale = max(0, S.morale - 8); R.H.lost(f, 'Не удалось вернуться из вылазки'); text.push(`${f.n}: не удалось вернуться`); } else if (hurt) text.push('Группу потрепали мертвецы, часть добычи брошена');
  for (const [id, p, a, b] of T.get) if (random() < p) { const n = max(1, round(ri(a, b) * k)); S.stock[id] = (S.stock[id] || 0) + n; text.push(`${D.ITEMS[id].n.toLowerCase()} +${n}`); } if (T.know) { const n = round(ri(...T.know) * k); d.know += n; text.push(`знания +${n}`); }
  if (T.far && !hurt) { const c = Object.keys(D.CONTACTS).find(c => !d.con.includes(c)); if (c) { meet(c); text.push(`найдено поселение: ${D.CONTACTS[c].n}`); } } const s = `${T.n}. ${text.join(', ') || (t.k === 'people' && !hurt ? 'Есть живые' : 'Вернулись ни с чем')}`; if (t.auto) { log(s); say('Вылазка вернулась', 'good'); } else R.H.event('news', ['Группа вернулась', s + '.']);
  if (t.k === 'people' && !hurt) R.H.event('join', R.newcomers(1 + (random() < .45))); R.xp(15); R.H.sync();
}

// ---------- радио, торговля, союз ----------
export function meet(id) { const S = R.S; if (!S.d.con.includes(id)) { S.d.con.push(id); S.rel[id] ??= D.CONTACTS[id].rel; } }
export const slotsTrip = () => fmax('map', 0), reach = () => fmax('radio', 0) + (tech('radio') ? 1 : 0);
/** Обычай посёлка: каких решений суда больше, но не меньше трёх */
export function custom() { const q = R.S.d.cust, k = Object.keys(q).sort((a, b) => q[b] - q[a])[0]; return q[k] >= 3 ? k : null; }
export function listen() { const d = R.S.d, id = Object.keys(D.CONTACTS).find(c => !d.con.includes(c) && D.CONTACTS[c].r <= reach()); if (d.heard === R.S.day) return say('Сегодня эфир уже слушали'); d.heard = R.S.day; if (id && random() < .75) { meet(id); say(`На связи: ${D.CONTACTS[id].n}`, 'good'); R.xp(15); return; } say(id ? 'Помехи. Попробуй завтра' : 'Новых голосов нет: улучши радиоузел', ''); }
export const talk = id => { const S = R.S, d = S.d; d.spoke ||= {}; if (d.spoke[id] === S.day) return say('Сегодня уже говорили'); d.spoke[id] = S.day; const v = 2 + S.sk.leader + round(off('dip') * 2); S.rel[id] = min(100, S.rel[id] + v); say(`${who(id).n}: отношения +${v}`, 'good'); };
export function volume(id, n) { R.S.d.vol[id] = max(1, min(3, (R.S.d.vol[id] || 1) + n)); }
/** Союз: поселение приносит дань, помогает в обороне и расширяет влияние */
export function ally(id) { const S = R.S, d = S.d, i = d.union.indexOf(id); if (i >= 0) { d.union.splice(i, 1); S.rel[id] -= 25; return say('Поселение вышло из союза'), R.H.sync(); } if (S.rel[id] < 65) return say('Нужны отношения от 65', 'bad'); if (rank().i < 2) return say('Союз собирают вокруг посёлка: нужно 6 жителей и ратуша', 'bad'); d.union.push(id); d.uname ||= `Союз ${d.name}`; say(`${who(id).n} вступает в союз`, 'good'); R.xp(80); R.H.sync(); }
/** Почему постройка ещё закрыта; пусто, если можно */
export function locked(id) { const n = D.SOLO.includes(id) ? 0 : D.STEP[id] || 1; if (!n) return ''; if (!R.S.d.town) return 'Сначала оснуй посёлок'; if (rank().i >= n) return ''; return `Откроется на ступени «${D.RANKS[n][0]}»`; }
export function rank() { const S = R.S, p = S.folk.length, need = i => [[p < D.RANKS[i][1], `жителей: ${p} из ${D.RANKS[i][1]}`]]; let i = 0; if (S.d.town) D.RANKS.forEach((r, k) => { if (p >= r[1]) i = k; }); if (S.d.town) i = max(i, 1); if (!hall()) i = min(i, 1); if (i === 4 && S.d.union.length < 2) i = 3; if (i === 3 && era() < 1) i = 2; return { i, n: D.RANKS[i][0], next: [[[1, 'основать посёлок']], [...need(2), [!hall(), 'ратуша']], [...need(3), [era() < 1, 'технология второй эпохи']], [...need(4), [S.d.union.length < 2, 'два участника союза']], []][i].filter(q => q[0]).map(q => q[1]).join(' и ') }; }
/** Радиус влияния здания в метрах сверх его размера */
export const influence = (type, l) => 5 + l * 4 + (type === 'hall' ? D.KINDS.hall.v[l - 1] + R.S.d.land * D.LANDSTEP + (Clans.gov('realm') ? 4 : 0) : 0) + rank().i * 2 + (tech('mason') ? 3 : 0) + R.S.d.union.length;

// ---------- предприятия ----------
export const choices = type => { const P = D.PRODUCE[R.kind(type)]; return P && Object.entries(P).filter(([, p]) => !p.tech || tech(p.tech)); };
export const made = s => { const P = D.PRODUCE[R.kind(s[1])]; if (!P) return null; const b = R.S.b[s[0]]; return P[b.p] || Object.values(P)[0]; };
export function produce(id, p) { R.S.b[id].p = p; R.H.sync(); }
/** Производства под открытым небом: смена делится по порядку постройки. k — загрузка, why — чего не хватает */
export const hands = () => R.S.put.reduce((a, p) => a + (p.off ? 0 : D.BUILD[p.id].make?.w || 0), 0);
/** Ближайший склад к точке: {d, at}. Годятся склад, база и ратуша */
export function depot(p) { let d = 1e9, at = null; for (const o of [...R.S.put.filter(o => o.id === 'storage'), ...R.mine().filter(s => s[1] === 'hall' || R.kind(s[1]) === 'warehouse').map(s => ({ x: s[2], z: s[3] }))]) { const q = Math.hypot(o.x - p.x, o.z - p.z); if (q < d) { d = q; at = o; } } return at && { d, at }; }
/** Сколько цехов успевают обойти носильщики, 0..1: один человек держит три */
export const porters = () => { const S = R.S, n = S.put.filter(p => !p.off && D.BUILD[p.id].make).length; return n ? min(1, S.folk.reduce((a, f) => a + (f.job === 'haul'), 0) * 3 * Care.haulK() / n) : 0; };
/** Доля смены, которая не ушла на ходьбу. До склада 12 м — всё идёт в дело, за 80 м теряется половина; дорога съедает половину потерь, носильщики почти все и добавляют десятую */
export function haul(p, road, help = porters()) { const q = depot(p), m = q ? q.d : 45, lost = min(1, max(0, m - 12) / 68) * .5 * (road ? .5 : 1) * (1 - help * .85); return { m: round(m), none: !q, k: (1 - lost) * (road ? 1.1 : 1) * (1 + help * .1) * (1 + Estate.proj('street') * .06) }; }
export function shops(pow = 1) {
  const S = R.S; let left = S.folk.reduce((a, f) => a + (f.job === 'craft' ? f.pro === 'mech' ? 1.5 : 1 : 0), 0); const roads = S.put.filter(p => /^(road|path)$/.test(p.id)), out = [], help = porters();
  S.put.forEach((p, i) => { const m = Estate.make(p); if (!m) return; const lack = Object.keys(m.inn).find(k => (S.stock[k] || 0) < 1), road = roads.some(r => (r.x - p.x) ** 2 + (r.z - p.z) ** 2 < 36); const way = haul(p, road, help); let k = 0, why = ''; if (p.off) why = 'Остановлено'; else if (m.idle) why = m.idle; else if (lack) why = `Нет сырья: ${D.ITEMS[lack].n.toLowerCase()}`; else if (left <= 0) why = 'Нет мастеровых'; else { k = min(1, left / m.w); left -= m.w * k; } out.push({ i, id: p.id, inn: m.inn, out: m.out, off: p.off, road, way, k: k * pow * way.k * m.k * (1 + Estate.proj('craft') * .06), near: Toil.note(p), why }); }); return out;
}
export const payroll = () => R.S.folk.reduce((a, f) => a + (f.post ? D.OFFICES[f.post].pay : 0), 0) + R.S.folk.length * D.WAGE[R.S.d.wage][1] * (1 + (R.S.d.infl || 0)) + (Clans.gov('realm') ? 12 : 0);
/** Межевание: граница у ратуши и флагов шире. Шаг открывает ступень поселения */
export const landWhy = () => { const n = R.S.d.land; return !R.S.d.town ? 'Сначала оснуй посёлок' : !D.LAND[n] ? 'Дальше уже чужая жизнь' : n > rank().i ? `Нужна ступень «${D.RANKS[min(4, n)][0]}»` : ''; };
export function moreLand() { const S = R.S; if (landWhy() || !R.pay(R.less(D.LAND[S.d.land]))) return say(landWhy() || 'Не хватает материалов', 'bad'); S.d.land++; R.xp(30 * S.d.land); say(`Граница отодвинута на ${D.LANDSTEP} м`, 'good'); log('Межевые столбы переставлены'); R.H.sync(); return true; }
/** Заказы склада: докупить до нижней отметки, продать выше верхней */
function trade() {
  const S = R.S, st = S.stock, k = 1 + off('trade') * .1; if (!S.routes.length && !R.num('stall') && !R.num('market')) return; for (const [id, o] of Object.entries(S.d.ord)) { const p = D.ITEMS[id].p, have = floor(st[id] || 0);
    if (o.hi && have > o.hi) { const n = have - o.hi; st[id] -= n; st.tokens = (st.tokens || 0) + round(n * p * .6 * k); log(`Продано по заказу: ${D.ITEMS[id].n.toLowerCase()} ${n}`); } else if (o.lo && have < o.lo) { const c = p * 1.2 / k, n = min(o.lo - have, floor((st.tokens || 0) / c)); if (n > 0) { st.tokens -= n * c; st[id] = (st[id] || 0) + n; log(`Докуплено: ${D.ITEMS[id].n.toLowerCase()} ${n}`); } } }
}
/** Дневной приход и расход предприятий. ok — хватает ли сырья на складе */
export function works(pow = 1) {
  const day = {}; let mood = 0; for (const w of shops(pow)) { for (const i in w.inn) day[i] = (day[i] || 0) - w.inn[i] * w.k; for (const o in w.out) day[o] = (day[o] || 0) + w.out[o] * w.k; } for (const s of R.mine()) { const p = made(s); if (!p) continue; const b = R.S.b[s[0]], f = R.kind(s[1]) === 'factory', k = D.KINDS[R.kind(s[1])].v[b.l - 1] * (1 + (b.up || 0) * D.FLOOR_UP) * (b.c < 30 ? .4 : 1) * (f ? D.FURN.mach.v[furLvl(s[0], 'mach') - 1] * (tech('auto') ? 1.5 : 1) * (tech('swarm') ? 2 : 1) * (R.power().on ? 1 : .35) : 1);
    if (!Object.keys(p.inn || {}).every(i => (R.S.stock[i] || 0) >= 1)) continue; for (const i in p.inn) day[i] = (day[i] || 0) - p.inn[i] * k; for (const o in p.out) day[o] = (day[o] || 0) + p.out[o] * k; mood += p.mood || 0; } return { day, mood: min(12, mood) };
}

// ---------- время ----------
export function hour() { const d = R.S.d; Toil.hour(); d.know += know() / 24; for (const t of [...d.trips]) if (now() >= t.until) back(t); }
/** Ученики: своя школа раз в восемь дней выпускает жителя выбранной профессии, если есть свободная койка */
export const hasSchool = () => R.mine().some(s => R.kind(s[1]) === 'school');
function school() {
  const S = R.S, d = S.d; if (!hasSchool() || !S.folk.length) { d.kid = null; return; } d.kid ||= { pro: 'med', at: S.day + 8 }; if (S.day < d.kid.at) return; const T = R.town(); if (T.pop >= T.beds) return say('Ученик готов к выпуску, но ему негде жить', 'bad');
  const f = R.newcomers(1)[0]; Object.assign(f, { pro: d.kid.pro, sec: null, loyal: 1, fr: 40 }); S.folk.push(f); d.kid.at = S.day + 8; S.morale = min(100, S.morale + 6); R.xp(40); log(`Школа: выпуск. ${f.n}, ${D.PROS[f.pro][0].toLowerCase()}`);
  R.H.dialog('Выпускной', `Восемь дней назад это был ребёнок с букварём. Сегодня ${f.n} получает рабочие рукавицы и профессию: ${D.PROS[f.pro][0].toLowerCase()}.\n\nПервый урок после конца света закончен.`, [['Поздравить']]); R.H.sync();
}
export function dawn() {
  const S = R.S, d = S.d, st = S.stock; premier(); school(); st.ammo9 = max(0, (st.ammo9 || 0) - R.num('turret') * 4); trade(); const pay = ceil(payroll()); if (pay) { if ((st.tokens || 0) >= pay) st.tokens -= pay; else { S.morale = max(0, S.morale - 5); d.wage = 0; say('Нечем платить людям: зарплаты отменены', 'bad'); } }
  if (d.air) { if (!hall()) d.air = 0; else if (!R.town().power && (st.fuel || 0) < 1) { d.air = 0; say('Передатчик замолчал: нет ни тока, ни топлива', 'bad'); } else { if (!R.town().power) st.fuel--; const L = D.AIR[d.air][2]; say(`В эфире: ${L[S.day % L.length]}`); } }
  if (d.air === 4) d.know += 2; Estate.dawn();
  const up = (d.air === 4) - (d.air === 3) + off('dip') + (tech('voice') ? 1 : 0); if (up) for (const id of [...Object.keys(D.FACTIONS), ...d.con]) S.rel[id] = max(-100, min(100, S.rel[id] + up)); for (const id of d.union) for (const [k, n] of Object.entries(who(id).give)) st[k] = (st[k] || 0) + ceil(n / 2);
}

/** Управлять городом можно из ратуши, а с радиосвязью, телефоном в доме или будкой — издалека */
export const remote = (spot) => !!hall() && (tech('radio') || spot);
// ---------- поручения с доски объявлений ----------
export function board(places) {
  const S = R.S, d = S.d; if (d.jobsD === S.day) return; d.jobsD = S.day; d.jobs = d.jobs.filter(j => j.got); while (d.jobs.length < 3) { const k = pick(['kill', 'bring', 'visit', 'hunt']), id = d.tid++; if (k === 'hunt') { const n = ri(...D.TASKS.hunt.of); d.jobs.push({ id, k, n, pay: n * 7, kn: 2 }); } else if (k === 'kill') { const n = ri(...D.TASKS.kill.of) + min(10, S.day); d.jobs.push({ id, k, n, pay: n * 2 + 6, kn: 2 }); } else if (k === 'bring') { const it = pick(Object.keys(D.TASKS.bring.items)), n = ri(...D.TASKS.bring.items[it]); d.jobs.push({ id, k, it, n, pay: round(n * D.ITEMS[it].p * 1.6) + 4, kn: 1 }); } else { const p = pick(places); d.jobs.push({ id, k, x: p[0], z: p[1], w: p[2], pay: 16, kn: 4 }); } }
}
export const taskText = j => j.k === 'bring' ? `Принеси: ${D.ITEMS[j.it].n.toLowerCase()} ${j.n}` : D.TASKS[j.k].t(j.k === 'kill' || j.k === 'hunt' ? j.n : j.w), taskDone = j => j.k === 'hunt' ? R.S.d.hunted - j.from >= j.n : j.k === 'kill' ? R.S.kills - j.from >= j.n : j.k === 'bring' ? R.avail(j.it) >= j.n : !!j.been;
export function task(id) { const S = R.S, j = S.d.jobs.find(j => j.id === +id); if (!j) return; if (!j.got) { j.got = 1; j.from = j.k === 'hunt' ? S.d.hunted : S.kills; return say('Поручение взято', 'good'); } if (!taskDone(j)) return; if (j.k === 'bring' && !R.pay({ [j.it]: j.n })) return; S.d.jobs.splice(S.d.jobs.indexOf(j), 1); R.add('tokens', j.pay); S.d.know += j.kn; S.morale = min(100, S.morale + 2); R.xp(25); say(`Поручение выполнено: +${j.pay} жетонов, +${j.kn} знания`, 'good'); return true; }

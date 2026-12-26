// Отряд: до четырёх жителей посёлка ходят с героем. Боец — обычный житель с job = 'mate': f.sx опыт, f.gun оружие. Приказ общий, лежит в S.d.sq
import * as W from './world.js';
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as ui from './ui.js';
import * as Car from './car.js';
import * as Dog from './dog.js';

const { hypot, sin, cos, min, max, floor, sqrt, random, atan2 } = Math, $ = id => document.getElementById(id), dist = (a, b) => hypot(a.x - b.x, a.z - b.z), pick = L => L[random() * L.length | 0], esc = s => String(s).replace(/[<>&"]/g, '');
export const LIMIT = 4, DOWN = 45, ORDERS = { follow: ['За мной', 'Держатся рядом и прикрывают'], hold: ['Держать место', 'Стоят, где стоят, и стреляют'], attack: ['В атаку', 'Сами ищут врага в 22 метрах от тебя'], quiet: ['Не стрелять', 'Идут тихо, огонь только в ответ'] };
const SAY = { up: ['Живой. Кажется', 'Спасибо. Штаны были новые', 'Я просто прилёг'], down: ['Меня зацепило!', 'Всё, я полежу', 'Скажите маме… что я в порядке!'], kill: ['Есть!', 'Минус один', 'Лежи, дедуля', 'Кто следующий?'], lvl: ['Кажется, я начинаю в этом разбираться'] };
/** Кто с чем приходит и чем полезен в пути */
const GUN = { hunt: 'rifle', guard: 'shotgun', mech: 'shotgun' }; export const KNACK = { med: 'лечит отряд и тебя', mech: 'чинит машину на стоянке', hunt: 'видит дальше', guard: 'крепче остальных', wood: 'несёт на 15 кг больше', agro: 'иногда находит еду' };
let X, S, aid = 0, find = 90, key = ''; export const init = ctx => { X = ctx; };
export const list = () => (R.S?.folk || []).filter(f => f.job === 'mate'), order = () => R.S.d.sq?.o || 'follow';
export const level = f => min(5, 1 + floor(sqrt((f.sx || 0) / 5))), maxHp = f => (130 + 22 * level(f)) * (f.pro === 'guard' ? 1.25 : 1) * (R.perk('squad') ? 1.4 : 1) * (R.S.sk.leader > 2 ? 1.15 : 1), man = f => X.men.find(m => m.folk === f && m.mate);
export const power = m => { const w = D.WEAPONS[m.gun]; return (.65 + (w?.dmg || 40) / 115) * (.88 + .12 * level(m.folk)) * (R.S.sk.leader > 1 ? 1.1 : 1); }, bag = () => list().reduce((a, f) => a + (f.pro === 'wood' ? 23 : 8), 0);
const say = (m, k) => X.float(m.x, X.floorY(m.x, m.z) + 2.2, m.z, pick(SAY[k]), '#f2e6c8', 2);

/** Привести людей на карте в соответствие со списком отряда */
export function sync() {
  list().forEach((f, i) => {
    for (const m of [...X.men]) if (m.folk === f && !m.mate) X.dismiss(m); let m = man(f);
    if (!m) { const a = random() * 6.28, gun = f.gun || GUN[f.pro] || 'pistol'; m = X.man({ model: f.m, look: f.look, x: X.hero.x + sin(a) * 2, z: X.hero.z + cos(a) * 2, f: 'me', n: f.n, folk: f, mate: i + 1, hp: maxHp(f), gun, hat: D.HATS[f.pro] }); m.A.backpack(true); }
    m.mate = i + 1;
  });
  for (const m of [...X.men]) if (m.mate && m.folk.job !== 'mate') X.dismiss(m);
}
export function join(f) { if (f.post) return ui.msg('У советника и так полно дел', 'bad'); if (list().length >= LIMIT) return ui.msg('В отряде уже четверо: больше не прокормить и не докричаться', 'bad'); f.job = 'mate'; sync(); X.peopleSync(); ui.msg(`${f.n} идёт с тобой: ${KNACK[f.pro] || 'умеет понемногу всё'}`, 'good'); return true; }
export function leave(f) { if (f.story) return ui.msg('Паша никуда не уйдёт. Не сейчас', ''); f.job = 'free'; sync(); X.peopleSync(); }

/** Место в строю: двое по бокам, двое сзади */
const slot = m => { const h = X.hero, i = m.mate - 1, s = i % 2 ? 1 : -1, b = i < 2 ? .9 : 2.5, w = i < 2 ? 1.7 : 1.1; return { x: h.x - sin(h.a) * b + cos(h.a) * w * s, z: h.z - cos(h.a) * b - sin(h.a) * w * s }; };
const foeNear = (m, r) => { let T = null, d0 = r; for (const L of [X.foes, X.men]) for (const e of L) { if (L === X.men && (e.down || !X.hostile(e))) continue; const d = dist(m, e); if (d < d0 && e.hp > 0 && W.clear(m.x, m.z, e.x, e.z)) { d0 = d; T = e; } } return T; };
/** Шаг бойца. Возвращает true, если всё решил сам, иначе работает обычный житель: стрельба с места и безделье */
export function step(m, dt) {
  const h = X.hero, o = order(), A = m.A, f = m.folk; m.max = maxHp(f); if (m.down > 0) { A.obj.visible = !h.car; if ((m.down -= dt) <= 0 && !((R.perk('squad') || f.story) && raise(m))) { m.dead = 1; X.killMan(m); } else if (m.down) X.pose(m, dt); return true; }
  if (h.car || h.ride) { A.obj.visible = false; m.x = h.x; m.z = h.z; m.a = h.a; if (h.car && o !== 'quiet') { const T = foeNear(m, 15); if (T) X.fireAt(m, T, 1); } return true; }
  if (m.hp < m.max && !X.foes.some(e => dist(e, m) < 14)) m.hp = min(m.max, m.hp + dt * 2); const d = dist(m, h); if (d < .01 || d > (o === 'hold' ? 95 : 45)) { m.x = h.x - sin(h.a) * 1.6 + random(); m.z = h.z - cos(h.a) * 1.6 + random(); W.collide(m, .3); }
  if (o === 'hold') return false; const go = (x, z, v) => { X.walk(m, x, z, v, dt); if (A.lock <= 0 || !A.fullLock) { const g = v > 3.4 ? 'Run' : 'Walk'; A.move(g, v / X.stride[g]); } X.pose(m, dt); return true; };
  if (o === 'attack') { if ((m.tt = (m.tt || 0) - dt) < 0) { m.tt = .4; m.T = d < 24 ? foeNear(m, 22) : null; } const T = m.T; if (T && T.hp > 0) { X.fireAt(m, T, 1); if (dist(m, T) > 9) return go(T.x, T.z, 4.6); return false; } }
  const q = slot(m), r = dist(m, q), busy = X.foes.some(e => dist(e, m) < 7); if (r > (m.go ? .55 : 1.9) && (!busy || d > 12)) { m.go = 1; const v = r > 7 ? 6.2 : r > 2.6 ? 4.2 : max(1.5, min(3.2, h.v || 1.6)); if (o !== 'quiet' && d > 4) { const T = foeNear(m, 11); if (T) X.fireAt(m, T, 1); } return go(q.x, q.z, v); } m.go = 0; return false;
}
/** Упал в бою: есть время поднять. Второй смерти нет, есть только первая и последняя */
export function fall(m) { if (m.dead || m.down > 0) return !m.dead; m.down = R.perk('squad') ? 14 : DOWN; m.hp = 1; m.A.do('Death', { full: true }); say(m, 'down'); ui.msg(`${m.n}: ранение. Подними за ${m.down} с, иначе всё`, 'bad'); X.snd('hurt'); return true; }
export function raise(m) { m.down = 0; m.hp = maxHp(m.folk) * .45; m.A.dead = false; m.A.lock = 0; m.A.move('Idle'); say(m, 'up'); return true; }
export function killed(m) { const f = m.folk, a = level(f); f.sx = (f.sx || 0) + 1; if (random() < .25) say(m, 'kill'); if (level(f) > a) { m.hp = maxHp(f); say(m, 'lvl'); ui.msg(`${f.n}: боевой уровень ${level(f)}`, 'good'); } }
export function cand(c, f) { for (const m of X.men) if (m.down > 0) { const q = dist(m, f); if (q < 1.8) c(q - 3, { t: `Поднять (${m.n})`, x: m.x, z: m.z, do: () => { const b = R.pay({ bandage: 1 }), t = b ? 1.2 : 3; X.busy(t, 'Gather', m.x, m.z); X.after(t - .1, () => { if (!(m.down > 0) || !X.men.includes(m)) return; raise(m); if (b) m.hp = maxHp(m.folk) * .8; m.folk.fr = min(100, (m.folk.fr || 0) + 8); R.xp(20); }); } }); } }

/** Окно отряда: приказ, люди, оружие, собака */
export function panel() {
  const L = list(), o = order(); ui.dialog('Отряд', `${L.length ? `С тобой ${L.length} из ${LIMIT}. Приказ: «${ORDERS[o][0]}». ${ORDERS[o][1]}.` : 'Ты один. Подойди к любому жителю посёлка и позови с собой: помещается четверо.'}`, [
    ...(L.length ? Object.entries(ORDERS).filter(([k]) => k !== o).map(([k, [n]]) => [n, () => { (R.S.d.sq ||= {}).o = k; for (const m of X.men) if (m.mate) m.T = null; ui.msg(`Приказ: ${n.toLowerCase()}`); }, '']) : []),
    ...L.map(f => [`${f.n}, ур. ${level(f)}`, () => card(f), '']), ...(Dog.own() ? [[Dog.own().n, () => Dog.panel(), '']] : []), ['Закрыть']]);
}
export function card(f) {
  const m = man(f), guns = R.S.inv.filter(s => D.WEAPONS[s.id]?.gun && !D.WEAPONS[s.id].saw && s.id !== R.S.wpn); ui.dialog(f.n, `${D.PROS[f.pro]?.[0] || 'Житель'}, боевой уровень ${level(f)}, убито: ${f.sx || 0}. Здоровье ${m ? Math.max(1, Math.round(m.hp)) : 0} из ${Math.round(maxHp(f))}. В руках: ${D.WEAPONS[m?.gun]?.n.toLowerCase() || 'ничего'}.\n\nВ пути ${KNACK[f.pro] || 'умеет понемногу всё'}. Патроны у бойцов свои, не спрашивай откуда.`, [
    ...guns.slice(0, 4).map(s => [`Дать: ${D.WEAPONS[s.id].n.toLowerCase()}`, () => arm(f, s.id), '']), ...(f.gun ? [['Забрать оружие', () => { R.add(f.gun, 1); f.gun = null; refit(f); }, '']] : []), ['Ступай домой', () => leave(f), ''], ['Назад', panel]], { ...f });
}
export function arm(f, id) { if (!R.count(id)) return; R.take(id, 1); if (f.gun) R.add(f.gun, 1); f.gun = id; refit(f); ui.msg(`${f.n} берёт: ${D.WEAPONS[id].n.toLowerCase()}`, 'good'); }
const refit = f => { const m = man(f); if (!m) return; m.gun = f.gun || GUN[f.pro] || 'pistol'; m.A.hold(m.gun); m.A.mode = D.WEAPONS[m.gun].mode; };

/** Умения в пути и плашки здоровья на экране */
export function tick(dt) {
  if (!R.S) return; const L = X.men.filter(m => m.mate && !(m.down > 0)), h = X.hero, S = R.S, pro = p => L.find(m => m.folk.pro === p);
  if (L.length) {
    if ((aid -= dt) < 0) { aid = 12; if (pro('med')) { if (S.h.hp < R.maxHp() * .7) { S.h.hp = min(R.maxHp(), S.h.hp + 12); X.float(h.x, X.floorY(h.x, h.z) + 2.2, h.z, '+12', '#7bd06a'); } for (const m of L) m.hp = min(m.max || 150, m.hp + 20); } const q = Car.car; if (pro('mech') && q && !h.car && dist(q.s, h) < 9 && q.s.hp < 80) { q.s.hp = min(80, q.s.hp + 4); Car.pose(q); } }
    if (pro('agro') && !X.zoneAt(h.x, h.z) && h.v > .5 && (find -= dt) < 0) { find = 150 + random() * 120; R.give([[pick(['herb', 'can', 'water']), 1]]); }
  }
  const all = X.men.filter(m => m.mate), b = Dog.own(), e = $('squad'), k = all.map(m => m.n + Math.round(max(0, m.hp) / maxHp(m.folk) * 12) + (m.down > 0 ? 'x' : '')).join() + (b ? b.n + Math.round(b.hp / Dog.maxHp() * 12) + b.lives + (b.food < 25) : '') + order(); if (k === key) return; key = k; e.hidden = !all.length && !b;
  const row = (n, v, bad) => `<span class="${bad ? 'bad' : ''}"><b>${esc(n.split(' ')[0])}</b><i class="bar hp"><u style="transform:scaleX(${max(0, min(1, v))})"></u></i></span>`; e.innerHTML = all.map(m => row(m.n, m.hp / maxHp(m.folk), m.down > 0)).join('') + (b ? row(b.n, b.hp / Dog.maxHp(), b.down || b.food < 25) : '');
}
export function enter() { S = R.S; key = ''; const L = list(); for (const f of L.slice(LIMIT)) f.job = 'free'; sync(); }

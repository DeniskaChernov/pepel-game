// Семьи: люди присматриваются друг к другу, женятся, ждут детей. Дети растут у всех на глазах и выбирают ремесло.
// Здесь же мир отвечает герою: жители окликают его сами. Состояние в S.d.kin = { kids, love, wed, wait }
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as ui from './ui.js';
import * as Fun from './fun.js';

const { random, floor, round, min, max, hypot, atan2, sin, cos } = Math, pick = L => L[random() * L.length | 0], day = () => R.S.day, fem = f => D.isFem(f.n); let X, d = null, tick = 0, quiet = 0; export const init = c => { X = c; };
const who = n => R.S.folk.find(f => f.n === n), first = n => n.split(' ')[0], mood = n => { R.S.morale = max(0, min(100, R.S.morale + n)); };
const GIRL = ['Соня', 'Маша', 'Ника', 'Василиса', 'Кира', 'Злата', 'Уля', 'Ева'], BOY = ['Миша', 'Стёпа', 'Тихон', 'Лёва', 'Гриша', 'Макар', 'Петя', 'Савва'], GROWN = 14;
export function enter() {
  d = R.S.d.kin = { kids: [], love: [], wed: [], wait: [], ...R.S.d.kin }; tick = 3; const old = R.S.d.care?.kids; if (old?.length) { for (const k of old) birth(null, null, max(0, GROWN - (k.at - day())), k.pro); R.S.d.care.kids = []; }
  seed();
}
/** Двое сирот приходят, когда набралось хотя бы четверо взрослых */
function seed() {
  if (!d.kids.length && !d.seed && R.S.folk.length > 3) { d.seed = 1; birth(null, null, 5, 'mech', 'Гришка', 0); birth(null, null, 4, 'med', 'Варежка', 1); }
}
function birth(ma, pa, g = 0, pro, n, girl = random() < .5) { const used = new Set(d.kids.map(k => k.n)), hair = (ma || pa)?.look?.hairColor || pick(D.LOOK.hair); const k = { n: n || pick((girl ? GIRL : BOY).filter(q => !used.has(q))) || 'Малой', girl: girl ? 1 : 0, ma: ma?.n || '', pa: pa?.n || '', g, pro: pro || (random() < .5 ? ma : pa)?.pro || 'agro', hair, jacket: pick(['#4a7a9a', '#b0503c', '#6a8a4a', '#8a6aa8', '#c08a3a']) }; d.kids.push(k); return k; }
export const adopt = (n, girl, g) => d && birth(null, null, g, undefined, n, girl); export const count = () => d?.kids.length || 0, state = () => d;
const single = f => !d.wed.some(w => w.includes(f.n)) && !d.love.some(l => l[0] === f.n || l[1] === f.n) && !/away|mate/.test(f.job);

// ---------- утро: любовь, свадьбы, дети ----------
export function dawn() {
  if (!d) return; seed(); const S = R.S, T = R.town(), L = S.folk; for (const w of [...d.wed]) { const a = who(w[0]), b = who(w[1]); if (a && b) continue; d.wed.splice(d.wed.indexOf(w), 1); d.wait = d.wait.filter(q => q.ma !== w[0]); const q = a || b; if (q) { mood(-3); C.log(`${q.n}: потеря. На дверь дома повязана чёрная лента`); } } d.love = d.love.filter(l => who(l[0]) && who(l[1]));
  if (S.d.town && d.love.length < 3) { const a = pick(L.filter(f => single(f) && fem(f))), b = pick(L.filter(f => single(f) && !fem(f))); if (a && b && random() < .5) { d.love.push([a.n, b.n, 0]); C.log(`${first(b.n)} носит воду ${first(a.n)}. Колодец при этом у самого дома`); } }
  for (const l of d.love) { l[2] += random() < S.morale / 100 ? 1 : 0; if (l[2] === 2) C.log(`${first(l[0])} и ${first(l[1])} ходят под одним плащом. Дождя не было неделю`); } const ready = d.love.find(l => l[2] >= 4); if (ready) X.after(9, () => ask(ready));
  for (const q of [...d.wait]) if (day() >= q.at) { d.wait.splice(d.wait.indexOf(q), 1); const a = who(q.ma), b = who(q.pa); if (a) X.after(6, () => born(a, b)); }
  if (d.wed.length && d.kids.length + d.wait.length < 8 && T.pop < T.beds + 2 && T.food > T.eat && S.morale > 45 && random() < .3) { const w = pick(d.wed.filter(w => !d.wait.some(q => q.ma === w[0]) && d.kids.filter(k => k.ma === w[0]).length < 3)); if (w) { d.wait.push({ ma: w[0], pa: w[1], at: day() + 5 }); mood(2); C.log(`${first(w[0])} просит солёного огурца. ${first(w[1])} всё понял и сел`); ui.msg(`${w[0]} и ${w[1]} ждут ребёнка`, 'good'); } }
  const v = C.hasSchool() ? 1.5 : 1; for (const k of [...d.kids]) { const was = k.g; k.g += v; if (was < 3 && k.g >= 3) C.log(`${k.n} уже бегает. Догнать не смог никто`); if (was < 9 && k.g >= 9) C.log(`${k.n} теперь спорит со взрослыми. И обидно, что по делу`); if (k.g >= GROWN) { if (T.pop >= T.beds) { k.g = GROWN - .5; ui.msg(`${k.n}: вырос ребёнок, а кровати нет`, 'bad'); } else { X.after(8, () => grown(k)); break; } } }
}
function ask(l) {
  const a = who(l[0]), b = who(l[1]); if (!a || !b || !d.love.includes(l)) return; const wed = (t, m, c, fun) => { if (c && !R.haul(c)) return ui.msg('На складе столько нет', 'bad'); d.love.splice(d.love.indexOf(l), 1); d.wed.push([a.n, b.n, day()]); a.fr = min(100, (a.fr || 0) + 20); b.fr = min(100, (b.fr || 0) + 20); mood(m); R.xp(50); C.log(`Свадьба: ${a.n} и ${b.n}`); ui.msg(t, 'good'); X.snd('good'); if (fun) party(a, b); };
  ui.dialog('Двое у порога', `${b.n} мнёт шапку. ${a.n} держит его за рукав, чтобы не сбежал.\n\n«Начальник, распиши нас. Попа съели, загс сгорел, остался ты».`, [['Гулять всем посёлком (еда 12)', () => wed('Гармонь нашлась, слух нет. Танцевали все', 8, { can: 12 }, 1)], ['Расписать тихо', () => wed('Расписались в журнале учёта патронов. Между строк', 3)], ['Подождите до весны', () => { l[2] = 1; mood(-2); ui.msg(`${b.n} кивает и молча надевает шапку`, ''); }]], b);
}
/** Свадьба на глазах: пара посередине, гости вокруг */
function party(a, b) { const H0 = X.homes()[0], o = X.placed.filter(o => o.p.id === 'fire').sort((p, q) => H0 ? hypot(p.x - H0.x, p.z - H0.z) - hypot(q.x - H0.x, q.z - H0.z) : 0)[0] || H0; if (!o) return; const L = Fun.mates(90).slice(0, 14).sort((p, q) => /** @type {any} */([a, b].includes(q.folk)) - /** @type {any} */([a, b].includes(p.folk))); L.forEach((m, i) => { const g = i < 2 ? .5 : 2.3 + (i % 3) * .5, k = i < 2 ? i * Math.PI : i * 2.4; m.fest = { x: o.x + sin(k) * g + (i < 2 ? 2 : 0), z: o.z + cos(k) * g + (i < 2 ? 2 : 0), t: 38, clip: 'Dance' }; }); }
function born(a, b) {
  const doc = R.S.folk.some(f => f.pro === 'med') || C.officer('med'), k = birth(a, b); a.hurt = max(a.hurt || 0, day() + 2); mood(6); R.xp(60); const alt = pick((k.girl ? GIRL : BOY).filter(n => n !== k.n)), set = n => { k.n = n; C.log(`Родился ребёнок: ${n}. Мама ${a.n}${b ? `, папа ${b.n}` : ''}`); };
  ui.dialog(k.girl ? 'Девочка' : 'Мальчик', `${doc ? 'Врач вышел под утро, вымыл руки и впервые за месяц засмеялся.' : 'Врача нет. Принимали всем домом, по картинкам из школьного учебника.'}\n\n${a.n} спит. ${b ? `${b.n} держит свёрток так, будто внутри граната.` : 'Свёрток передают по кругу и дышат в сторону.'}\n\nКак назовём?`, [[k.n, () => set(k.n)], [alt, () => set(alt)], ['Пусть решает мать', () => { set(pick([k.n, alt])); mood(1); }]]); R.H.sync();
}
function grown(k) {
  if (!d.kids.includes(k)) return; const f = R.newcomers(1)[0], par = [who(k.ma), who(k.pa)].filter(Boolean), opts = [...new Set([...par.map(p => p.pro), k.pro, C.hasSchool() ? 'med' : 'hunt', 'mech'])].slice(0, 3);
  const go = p => { d.kids.splice(d.kids.indexOf(k), 1); Object.assign(f, { n: R.S.folk.some(q => q.n === k.n) ? k.n + ' Младший' : k.n, m: k.girl ? 'hero_f' : 'hero_m', pro: p, sec: null, loyal: 1, fr: 50, look: { ...f.look, hair: k.girl ? 'hair_long' : 'hair_short', hairColor: k.hair } }); R.S.folk.push(f); mood(4); R.xp(40); C.log(`${f.n}: первый рабочий день`); R.H.sync(); };
  ui.dialog('Больше не ребёнок', `${k.n} стоит в отцовской куртке. Рукава подвёрнуты трижды.\n\n«Я наигрался. Дай дело».${par[0] ? `\n\n${par[0].n} отвернулся и чинит то, что не ломалось.` : ''}`, opts.map(p => [D.PROS[p][0], () => go(p)]));
}
/** Кто из детей выходит играть: имя, рост и куртка у каждого свои */
export const show = () => (d?.kids || []).filter(k => k.g >= 3).slice(0, 4).map(k => [k.g >= 9 ? 'k_teen' : k.girl ? 'k_girl' : 'k_boy', k.n, k.hair, k.jacket, '#4a4a44', k]);
export const about = k => k.ma || k.pa ? `Родители: ${[k.ma, k.pa].filter(Boolean).join(' и ')}.` : 'Родителей не помнит. Говорит, что помнит, но путается в цвете глаз.';

// ---------- оклик: люди видят, в каком ты виде ----------
const WORK = { wood: ['Дерево не мертвяк, сдачи не даст', 'Ещё одно такое полено, и я {сам|сама} лягу в штабель', 'Топор тупой, зато я {острый|острая}'], scrap: ['Нашёл магнитолу. Поёт только шипение', 'Кто бросил такую машину? А, вот он, под сиденьем', 'Лом нынче честнее людей'], farm: ['Морковь взошла! Кривая, но наша', 'Земля холодная. Как бывшая', 'Не наступай, там будущий суп'], craft: ['Подержи тут. Нет, не тут. Всё, отпусти', 'По чертежу так не бывает, а у меня стоит', 'Молоток видел? Палец его видел'], hunt: ['Тихо. Ужин спугнёшь', 'Кабан был вот такой. Ушёл, правда, на своих', 'Следы свежие. И не звериные'], haul: ['С дороги, спина не казённая!', 'Склад в одну сторону, счастье в другую', 'Я раньше фуры {грузил|грузила}. Теперь {сам|сама} фура'], guard: ['Стой, кто… А, ты', 'За забором тихо. Мне это не нравится', 'Пять патронов на смену. Считаю вслух, чтобы не скучно'], free: ['Я не бездельничаю, я в резерве', 'Дай работу, а то начну петь', 'Хороший день. Подозрительно хороший'] };
function line(m) {
  const S = R.S, f = m.folk, h = S.h, L = [], add = (w, ...t) => { for (let i = 0; i < w; i++) L.push(...t); }, w = d.wed.find(w => w.includes(f.n)), mate = w && first(w[0] === f.n ? w[1] : w[0]);
  if (h.hp < 35) add(5, 'На тебе лица нет. И рукава', 'К врачу иди, герой хренов!', 'Кровь-то твоя? Вот и я думаю, что твоя'); if (h.hun < 25) add(3, 'У тебя живот урчит громче мертвяков', 'Поешь. Герой в обмороке нам не нужен'); if (R.weight() > R.maxW()) add(3, 'Ты бы ещё печку с собой носил');
  if ((f.hurt || 0) >= day()) add(4, 'Заживает. Чешется, зараза', 'Лежать велели. А кто работать будет?'); if (S.morale < 30) add(4, 'Люди шепчутся, что пора уходить. Я пока слушаю', 'Вчера считали банки. Считать было быстро', 'Весело у нас. Обхохочешься и повесишься'); else if (S.morale > 75) add(2, 'Сегодня смеялись в столовой. Я уж {забыл|забыла}, как это звучит', 'Живём, чёрт возьми!');
  if (w && day() - w[2] < 4) add(5, '{Женатый человек|Замужняя женщина} идёт! Дорогу!'); else if (w) add(1, `Если увидишь, что ${mate} без шапки, скажи мне`); if (d.wait.some(q => q.pa === f.n)) add(5, 'Я стану отцом. Дыши. Это я себе', 'Люльку сколотил. Вышел гроб, переделываю'); if (d.wait.some(q => q.ma === f.n)) add(5, 'Толкается. Весь в отца, тому тоже не лежится', 'Если кто ещё спросит, не тяжело ли мне, получит лопатой'); const kid = d.kids.find(k => k.ma === f.n || k.pa === f.n); if (kid) add(2, `${kid.n} опять спросил, где кончается забор`.replace('спросил', kid.girl ? 'спросила' : 'спросил'));
  if ((f.fr || 0) > 60) add(3, 'Скажи слово, и я пойду за тобой хоть в тот лес', 'Береги себя. Это приказ снизу'); else if ((f.fr || 0) < 0) add(4, 'Идёшь? Ну и иди', 'Я всё помню, начальник'); if (S.t > 21 || S.t < 5) add(3, 'Не спится? И правильно, снится всякое', 'Ночью каждый куст с зубами'); if (S.raid - day() < 1) add(3, 'Собаки с утра молчат. Готовься', 'Чую гостей. Запах такой, гостевой'); add(2, ...(WORK[f.job] || WORK.free)); return pick(L).replace(/\{([^|]*)\|([^}]*)\}/g, (_, a, b) => fem(f) ? b : a);
}
export function step(dt) {
  quiet -= dt; if (!d || (tick -= dt) > 0) return; tick = .6; const h = X.hero; if (quiet > 0 || h.car || h.ride || X.foes.some(e => e.seen > 0 && hypot(e.x - h.x, e.z - h.z) < 26)) return; const t = floor((day() * 24 + R.S.t) / 5);
  const m = X.men.find(m => m.folk && !m.mate && !m.run && !m.hid && !m.asleep && m.hail !== t && m.A.lock <= 0 && hypot(m.x - h.x, m.z - h.z) < 5.5); if (!m) return; m.hail = t; quiet = 7 + random() * 6; const s = line(m); if (m.folk.job !== 'guard') m.a = atan2(h.x - m.x, h.z - m.z); X.float(m.x, X.floorY(m.x, m.z) + 2.45, m.z, s, '#f2e6c8', 2.2 + s.length * .045); m.A.do((m.folk.fr || 0) < 0 ? 'Shrug' : pick(['Wave', 'Nod', 'Talk']), { fade: .25 });
}

// ---------- страница ----------
export const PAGES = {
  kin() {
    if (!d) return ['Семьи', '', '']; const { esc, btn } = ui, S = R.S, bar = (v, c) => `<i class="bar" style="--c:${c}"><u style="width:${round(min(1, v) * 100)}%"></u></i>`, age = k => k.g < 3 ? 'в люльке' : k.g < 9 ? 'носится по двору' : 'подросток', v = C.hasSchool() ? 1.5 : 1;
    return ['Семьи', `Пар ${d.wed.length}, детей ${d.kids.length}${d.wait.length ? `, ждут ${d.wait.length}` : ''}`, `<div class="two"><div class="list one"><h3 class="t">Дети</h3>${d.kids.map(k => `<div class="row np"><div><b>${esc(k.n)}</b><p>${age(k)}, вырастет через ${Math.ceil((GROWN - k.g) / v)} дн. ${esc(about(k))}</p>${bar(k.g / GROWN, 'var(--grn)')}</div></div>`).join('') || '<p class="dim">Детей пока нет. Нужны женатые пары, свободные кровати, еда и настроение выше 45.</p>'}</div>
      <div class="list one"><h3 class="t">Пары</h3>${d.wed.map(w => { const q = d.wait.find(q => q.ma === w[0]); return `<div class="row np"><div><b>${esc(w[0])} и ${esc(w[1])}</b><p>${q ? `Ждут ребёнка, осталось ${max(0, q.at - S.day)} дн.` : `Вместе ${S.day - w[2]} дн.`}</p></div></div>`; }).join('') || '<p class="dim">Женатых пока нет.</p>'}${d.love.length ? '<h3 class="t">Присматриваются</h3>' : ''}${d.love.map(l => `<div class="row np"><div><b>${esc(l[0])} и ${esc(l[1])}</b><p>${['Делают вид, что незнакомы', 'Здороваются первыми', 'Ходят под одним плащом', 'Все уже знают, кроме них'][min(3, l[2])]}</p>${bar(l[2] / 4, '#e08a9a')}</div></div>`).join('')}<p class="dim">${C.hasSchool() ? 'Школа работает: дети взрослеют в полтора раза быстрее.' : 'Со школой дети взрослеют в полтора раза быстрее.'}</p></div></div>`];
  },
};

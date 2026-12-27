// Тело помнит, как ты живёшь: зараза, мороз и зной, щетина, бессонница, мокрая одежда, седина. Рисует это шейдер в anim.js, здесь только правила
import * as R from './game.js';
import * as ui from './ui.js';
import * as Season from './season.js';

const { max, min } = Math, ramp = (a, b, x) => max(0, min(1, (x - a) / (b - a))), clock = () => R.S.day * 24 + R.S.t;
/** Главы, после которых седеют */
const HARD = ['parents', 'night', 'flat', 'meat', 'farewell'];
const mem = () => R.S.d.fl ||= { shave: R.S.day, slept: clock() };
export const slept = () => { mem().slept = clock(); }, shave = () => { mem().shave = R.S.day; };
/** [зараза, тепло от −1 до 1, щетина, мокрый, круги под глазами, седина] */
export function look({ man, beard, wet, inside }) {
  const S = R.S, m = mem(), cold = inside ? 0 : Season.snow(), weak = ramp(.35, .1, S.h.hp / R.maxHp()) + ramp(20, 4, S.h.hun) * .6;
  return [S.d.end === 'cure' ? 0 : ramp(12, 95, S.d.inf || 0), max(-1, max(cold * .8, inside ? 0 : Season.heat() * .7) - weak), man && !beard ? ramp(.5, 6, S.day - m.shave + S.t / 24) : 0, inside ? 0 : wet, ramp(19, 42, clock() - m.slept), HARD.filter(k => S.d.sg?.did?.includes(k)).length * .11];
}
let t = 0, hack = 12, X; export const init = ctx => { X = ctx; }; export function step(dt, h, wet, inside) {
  const A = h.A; if (!A) return; if ((t -= dt) < 0 || !A.fleshTo) {   /* новое тело после смены внешности */ t = .5; A.fleshTo = look({ man: !/_f$/.test(A.model), beard: A.look?.beard, wet, inside }); const m = mem(); if (A.fleshTo[4] > .6 && m.tip !== R.S.day) { m.tip = R.S.day; ui.msg('Ты давно не спал, под глазами черно. Кровать ждёт', ''); } }
  if (A.L) A.L.cold = inside || h.car ? 0 : max(0, Season.snow() - R.gear('cozy') * .7) * (h.v > 3 ? .3 : 1); const inf = A.fleshTo[0];
  if (inf > .3 && !h.car && (hack -= dt) < 0) { hack = 16 + Math.random() * 26 * (1.3 - inf); A.cough = 1.25; X.snd('cough', .8); h.noise = max(h.noise || 0, 11); const m = mem(); if (!m.hack) { m.hack = 1; ui.msg('Кашель от заразы слышат мертвецы. Отвар и баня помогают', 'bad'); } }
  const f = A.flesh ||= [...A.fleshTo]; for (let i = 0; i < 6; i++) f[i] += (A.fleshTo[i] - f[i]) * min(1, dt * (i === 3 ? .5 : 1.5));
}

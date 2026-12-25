// Звуки тел: шаги по поверхности, шорох одежды, голоса мёртвых и живых. Всё сочиняется из одного куска шума и пилы
const { random, min, max, abs, hypot, exp } = Math, clamp = (v, a, b) => max(a, min(b, v)), rnd = (a, b) => a + random() * (b - a);
let ac = null, buf = null, out = null, on = 0;   // on — сколько голосов звучит: лишние молчат, телефон цел
export const ear = { x: 0, z: 0 };
export function open(ctx, mute) { if (!ctx || ctx.state !== 'running' || mute) return false; if (ac !== ctx) { ac = ctx; const n = ac.sampleRate; buf = ac.createBuffer(1, n, n); const a = buf.getChannelData(0); for (let i = 0; i < n; i++) a[i] = random() * 2 - 1; const c = ac.createDynamicsCompressor(); c.threshold.value = -16; c.ratio.value = 5; c.connect(ac.destination); out = c; } return true; }
/** Куда звучать: лево и право по экрану, дальше — тише и глуше */
function place(p, v) {
  const g = ac.createGain(); let far = 0; if (p) { const dx = p.x - ear.x, dz = p.z - ear.z, d = hypot(dx, dz); far = d; v /= 1 + (d / 6) ** 2; if (v < .004) return null; const s = ac.createStereoPanner?.(); if (s) { s.pan.value = clamp((dx - dz) * .707 / 12, -.8, .8); g.connect(s).connect(out); } else g.connect(out); } else g.connect(out);
  g.gain.value = v * 3; return { g, far };
}
function hiss(to, t, d, v, type, f, q = .8, f2) { const s = ac.createBufferSource(), l = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = buf; l.type = type; l.frequency.setValueAtTime(f, t); if (f2) l.frequency.exponentialRampToValueAtTime(f2, t + d); l.Q.value = q; g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(v, t + min(.008, d * .2)); g.gain.exponentialRampToValueAtTime(.0008, t + d); s.connect(l).connect(g).connect(to); s.start(t, random() * .8, d + .02); }
function thud(to, t, f, d, v) { const o = ac.createOscillator(), g = ac.createGain(); o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(f * .5, t + d); g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(.001, t + d); o.connect(g).connect(to); o.start(t); o.stop(t + d + .01); }
/** Пятка и носок: две части шага, у каждой поверхности свои */
const FLOOR = {
  grass: (g, t, k) => { hiss(g, t, .09, .16 * k, 'bandpass', rnd(620, 900), .7); hiss(g, t + .05, .11, .07 * k, 'highpass', rnd(2600, 3600)); },
  dirt: (g, t, k) => { hiss(g, t, .08, .26 * k, 'lowpass', rnd(420, 620)); hiss(g, t + .045, .07, .06 * k, 'bandpass', rnd(1500, 2200)); },
  road: (g, t, k) => { hiss(g, t, .045, .22 * k, 'lowpass', rnd(1300, 1900)); thud(g, t, rnd(100, 130), .05, .13 * k); hiss(g, t + .06, .04, .07 * k, 'bandpass', rnd(2200, 3000), 1.4); },
  wood: (g, t, k) => { thud(g, t, rnd(130, 175), .1, .28 * k); hiss(g, t, .05, .12 * k, 'lowpass', 700); if (random() < .07) thud(g, t + .06, rnd(310, 420), .22, .025); },
  snow: (g, t, k) => { hiss(g, t, .1, .17 * k, 'bandpass', rnd(1500, 1900), 1.6, 900); hiss(g, t + .07, .12, .13 * k, 'bandpass', rnd(2300, 2900), 1.8, 1500); },
  water: (g, t, k) => { hiss(g, t, .2, .24 * k, 'bandpass', rnd(600, 800), 1, 1400); hiss(g, t + .07, .22, .1 * k, 'highpass', 2400); },
  wet: (g, t, k) => { FLOOR.road(g, t, k * .8); hiss(g, t + .02, .13, .13 * k, 'bandpass', rnd(900, 1300), 1.1, 2100); },
};
/** m — мировая точка (null: это герой), hard 0..1: шаг, бег, грузный мертвец */
export function step(floor, p, hard = .5) { if (!ac || on > 9) return; const c = place(p, p ? .75 : 1); if (!c) return; const t = ac.currentTime, k = .5 + hard * .8; FLOOR[floor](c.g, t, k * rnd(.8, 1.15)); if (!p && random() < .35) hiss(c.g, t + .03, .14, .025 * k, 'bandpass', rnd(2600, 3800), 1.2); free(.4); }
const free = s => { on++; setTimeout(() => on--, s * 1000); };
/** Голос: пила через два резонанса рта. o: f высота, d длина, v громкость, mouth [f1, f2] в начале и в конце, rough хрип */
function voice(to, t, o) {
  const s = ac.createOscillator(), w = ac.createOscillator(), wg = ac.createGain(), g = ac.createGain(); s.type = 'sawtooth'; s.frequency.setValueAtTime(o.f, t); s.frequency.linearRampToValueAtTime(o.f * (o.up || 1.1), t + o.d * .35); s.frequency.exponentialRampToValueAtTime(o.f * (o.end || .7), t + o.d);
  w.frequency.value = o.rough ? rnd(19, 31) : 5; wg.gain.value = o.f * (o.rough || .01); w.connect(wg).connect(s.frequency); g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(o.v, t + o.d * (o.atk || .25)); g.gain.exponentialRampToValueAtTime(.001, t + o.d);
  for (const i of [0, 1]) { const b = ac.createBiquadFilter(); b.type = 'bandpass'; b.Q.value = 5; b.frequency.setValueAtTime(o.mouth[0][i], t); b.frequency.linearRampToValueAtTime(o.mouth[1][i], t + o.d * .7); s.connect(b).connect(g); } g.connect(to); s.start(t); w.start(t); s.stop(t + o.d + .02); w.stop(t + o.d + .02);
  if (o.rough) hiss(to, t + o.d * .1, o.d * .8, o.v * .3, 'bandpass', o.mouth[0][1], 1.5, o.mouth[1][1]);
}
const A = [700, 1150], O = [430, 820], U = [320, 700], E = [480, 1750], I = [300, 2200];
/** Мертвец: ворчит в покое, рычит, когда заметил, хрипит, когда бьёт. Высота своя у каждого */
export function groan(p, mood, seed = .5, kind = '') {
  if (!ac || on > 9) return; const c = place(p, mood === 'idle' ? .5 : .85); if (!c) return; const t = ac.currentTime, big = kind === 'zombie_b' ? .62 : kind === 'zombie_f' ? 1.55 : 1, f = (68 + seed * 34) * big;
  if (mood === 'idle') voice(c.g, t, { f, d: rnd(1.1, 2.2), v: .34, mouth: [U, random() < .5 ? O : A], rough: .16, atk: .4, end: .8 }); else if (mood === 'see') { voice(c.g, t, { f: f * 1.35, d: rnd(.8, 1.3), v: .6, mouth: [O, A], rough: .22, up: 1.5, end: .8 }); } else { voice(c.g, t, { f: f * 1.6, d: rnd(.35, .6), v: .6, mouth: [A, E], rough: .3, atk: .1, end: .6 }); } free(1.4);
}
/** Живая речь без слов: слоги бормочут под текст разговора. Вопрос заканчивается вверх, ругань громче */
export function babble(text, who = {}) {
  if (!ac || on > 9) return; const t0 = ac.currentTime + .05, c = place(null, .5), fem = /_f$|^f_|nana|dress/.test(who.m || ''), kid = who.kid, h = [...(who.n || 'x')].reduce((a, q) => a + q.charCodeAt(0), 0) % 17 / 17, f = (kid ? 290 : fem ? 185 : 98) * (1 + h * .3), n = clamp(text.length / 14 | 0, 3, 11), ask = /\?\s*$/.test(text), loud = /!/.test(text) ? 1.35 : /…/.test(text) ? .7 : 1; let t = t0;
  for (let i = 0; i < n; i++) { const d = rnd(.07, .15) * (loud < 1 ? 1.4 : 1), L = [A, O, U, E, I]; voice(c.g, t, { f: f * rnd(.9, 1.14) * (ask && i > n - 3 ? 1.25 : 1) * (1 - i / n * .1), d, v: .2 * loud, mouth: [L[random() * 5 | 0], L[random() * 5 | 0]], atk: .3, end: .92 }); if (random() < .4) hiss(c.g, t + d * .8, .035, .035, 'highpass', 3600); t += d + (random() < .16 ? .13 : .025); } free(min(2, n * .15));
}
/** Усилие и боль героя */
export function grunt(who, k) { if (!ac || on > 9) return; const c = place(null, .55), f = /_f$/.test(who) ? 230 : 125, t = ac.currentTime; voice(c.g, t, k === 'pain' ? { f: f * 1.2, d: .28, v: .5, mouth: [A, O], rough: .06, atk: .08, end: .65 } : { f, d: .14, v: .22, mouth: [U, O], atk: .15, end: .8 }); if (k !== 'pain') hiss(c.g, t, .14, .05, 'bandpass', 1300); free(.3); }

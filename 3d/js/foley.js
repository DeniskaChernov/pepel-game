// Звуки тел, оружия и вещей. Главное — готовые записи из snd/sfx.mp3 (их считает tools/sound.py), а пока они не загрузились или не открылись, всё сочиняется здесь из шума и пилы
import { VOX } from './data.js';
const { random, min, max, abs, hypot, exp } = Math, clamp = (v, a, b) => max(a, min(b, v)), rnd = (a, b) => a + random() * (b - a);
let ac = null, buf = null, out = null, on = 0;   // on — сколько голосов звучит: лишние молчат, телефон цел
export const ear = { x: 0, z: 0 };
// ---------- записи ----------
let box = null, map = {}, t0 = 0, asked = 0; const fam = {}, SR = 32000;
export async function load() {
  if (asked++) return; try { const u = f => f + (window.FV?.[f] ? '?v=' + window.FV[f] : ''), [j, b] = await Promise.all([fetch(u('snd/sfx.json')).then(r => r.json()), fetch(u('snd/sfx.mp3')).then(r => r.arrayBuffer())]), C = window.OfflineAudioContext || window.webkitOfflineAudioContext, q = await new C(1, 1, SR).decodeAudioData(b), a = q.getChannelData(0), n = q.sampleRate; let i = 0; while (i < n && abs(a[i]) < .3) i++; if (i >= n) throw 0; t0 = i / n;   // щелчок-метка: декодеры сдвигают запись по-разному
    for (const k in j) (fam[k.replace(/\d+$/, '')] ||= []).push(k); map = j; box = q; } catch { asked = 9; }
}
export const has = k => box && (fam[k] || map[k]);
/** Сыграть запись. o: p точка мира, v громкость, rate скорость, at задержка, loop петля. Далёкое глуше: воздух съедает верх */
export function play(k, o = {}) {
  if (!ac || !box || on > 14 && !o.loop) return null; const L = fam[k], id = map[k] ? k : L && L[random() * L.length | 0], m = map[id]; if (!m) return null; const c = o.loop ? { g: ac.createGain(), far: 0 } : place(o.p, (o.v ?? .5) / 3); if (!c) return null; const s = ac.createBufferSource(), t = ac.currentTime + (o.at || 0); s.buffer = box; s.playbackRate.value = o.rate || 1; let to = c.g;
  if (c.far > 9) { const l = ac.createBiquadFilter(); l.type = 'lowpass'; l.frequency.value = 14000 / (1 + (c.far / 11) ** 1.6); l.connect(c.g); to = l; } s.connect(to); if (o.loop) { c.g.connect(ac.destination); c.g.gain.value = o.v ?? 0; s.loop = true; s.loopStart = t0 + m[0]; s.loopEnd = t0 + m[0] + m[1]; s.start(t, t0 + m[0]); } else { s.start(t, t0 + m[0], m[1]); free(min(1.2, m[1] / s.playbackRate.value)); } return { s, g: c.g };
}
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
export function step(floor, p, hard = .5) { if (!ac || on > 9) return; if (has('road')) { play(floor === 'wet' ? 'road' : floor, { p, v: (p ? .5 : .34) * (.5 + hard * .8), rate: rnd(.9, 1.12) * (hard > .95 && p ? .8 : 1) }); if (floor === 'wet') play('water', { p, v: .16, rate: 1.3 }); return; } const c = place(p, p ? .75 : 1); if (!c) return; const t = ac.currentTime, k = .5 + hard * .8; FLOOR[floor](c.g, t, k * rnd(.8, 1.15)); if (!p && random() < .35) hiss(c.g, t + .03, .14, .025 * k, 'bandpass', rnd(2600, 3800), 1.2); free(.4); }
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
  if (!ac || on > 9) return; if (has('zidle')) { const g = kind === 'zombie_b' ? .72 : /zombie_f|z_(dress|lady|nana|kimono)/.test(kind) ? 1.42 : 1, k = kind === 'zombie_b' && mood === 'see' ? 'zbig' : { idle: 'zidle', see: 'zsee', hit: 'zbite', die: 'zdie' }[mood]; play(k, { p, v: mood === 'idle' ? .42 : .8, rate: (k === 'zbig' ? 1 : g) * (.88 + seed * .26) * rnd(.96, 1.04) }); return; } if (mood === 'die') return; const c = place(p, mood === 'idle' ? .5 : .85); if (!c) return; const t = ac.currentTime, big = kind === 'zombie_b' ? .62 : kind === 'zombie_f' ? 1.55 : 1, f = (68 + seed * 34) * big;
  if (mood === 'idle') voice(c.g, t, { f, d: rnd(1.1, 2.2), v: .34, mouth: [U, random() < .5 ? O : A], rough: .16, atk: .4, end: .8 }); else if (mood === 'see') { voice(c.g, t, { f: f * 1.35, d: rnd(.8, 1.3), v: .6, mouth: [O, A], rough: .22, up: 1.5, end: .8 }); } else { voice(c.g, t, { f: f * 1.6, d: rnd(.35, .6), v: .6, mouth: [A, E], rough: .3, atk: .1, end: .6 }); } free(1.4);
}
/** Живая речь без слов: слоги бормочут под текст разговора. Вопрос заканчивается вверх, ругань громче */
export function babble(text, who = {}) {
  if (!ac || on > 9) return; const t0 = ac.currentTime + .05, c = place(null, .5), fem = /_f$|^f_|nana|dress/.test(who.m || ''), kid = who.kid, h = [...(who.n || 'x')].reduce((a, q) => a + q.charCodeAt(0), 0) % 17 / 17, vx = VOX[who.vo] || VOX[0], f = (kid ? 290 : fem ? 185 : 98) * (who.vo === undefined ? 1 + h * .3 : 1.1 * vx[1]), n = clamp(text.length / 14 | 0, 3, 11), ask = /\?\s*$/.test(text), loud = /!/.test(text) ? 1.35 : /…/.test(text) ? .7 : 1; let t = t0;
  for (let i = 0; i < n; i++) { const d = rnd(.07, .15) * (loud < 1 ? 1.4 : 1), L = [A, O, U, E, I]; voice(c.g, t, { f: f * rnd(.9, 1.14) * (ask && i > n - 3 ? 1.25 : 1) * (1 - i / n * .1), d, v: .2 * loud, mouth: [L[random() * 5 | 0], L[random() * 5 | 0]], atk: .3, end: .92 }); if (random() < .4) hiss(c.g, t + d * .8, .035, .035, 'highpass', 3600); if (vx[2]) hiss(c.g, t, d, .05, 'bandpass', 900); t += d + (random() < .16 ? .13 : .025); } free(min(2, n * .15));
}
/** Выстрелы: щелчок, тело, хвост эха и железо затвора. У каждого оружия свой набор */
const GUN = { pistol: [.03, .13, 1900, 150, .4, .7], revolver: [.035, .2, 1500, 110, .7, .9], shotgun: [.05, .3, 900, 78, .9, 1], rifle: [.03, .22, 2300, 105, 1.1, .95], ak: [.025, .15, 1700, 120, .55, .8], smg: [.018, .08, 2400, 175, .25, .55], sniper: [.04, .34, 1500, 70, 1.8, 1.15], lmg: [.028, .17, 1400, 98, .6, .9] };
const LOUD = { smg: .5, uzi: .45, minigun: .42, pistol: .6, sniper: .95, shotgun: .85, pump: .85, sil: .3, bow: .4, crossbow: .45, harp: .5 }, CASE = /^(pistol|smg|uzi|ak|bull|dmr|lmg|minigun|sil)$/;
export function shot(id, vol = 1, p = null) {
  if (has('shot_' + id)) { play('shot_' + id, { p, v: (LOUD[id] || .7) * vol, rate: rnd(.95, 1.05) }); if (!p && CASE.test(id)) play('case', { v: .1, at: rnd(.3, .45), rate: rnd(.85, 1.15) }); return; }
  if (!ac || on > 12) return; const [a, b, f, low, tail, v] = GUN[id] || GUN.pistol, c = place(null, .5 * vol * v); if (!c) return; const t = ac.currentTime, k = rnd(.93, 1.07);
  hiss(c.g, t, a, 1.1, 'highpass', 2900 * k); hiss(c.g, t, b, 1.2, 'lowpass', f * k, .8, f * .3); thud(c.g, t, low * k, b * 1.1, 1.1); hiss(c.g, t + .05, tail, .16, 'lowpass', 780, .5, 220); if (tail > .8) hiss(c.g, t + .19, tail * .7, .09, 'bandpass', 520, .6, 260);
  if (id === 'shotgun') for (const q of [.36, .5]) hiss(c.g, t + q, .05, .22, 'bandpass', q > .4 ? 1500 : 2300, 3); if (id === 'rifle' || id === 'sniper') for (const q of [.4, .58]) hiss(c.g, t + q, .04, .16, 'bandpass', q > .5 ? 1900 : 2900, 4); if (/smg|ak|pistol|lmg/.test(id)) hiss(c.g, t + .07, .03, .06, 'highpass', 5200); free(b + .3);
}
/** Удар героя по телу: лезвие режет, железо ломает, кулак бьёт глухо */
export function strike(k, vol = 1) {
  if (has(k)) { play(k, { v: .62 * vol, rate: rnd(.92, 1.08) }); return; }
  if (!ac || on > 12) return; const c = place(null, .42 * vol); if (!c) return; const t = ac.currentTime;
  if (k === 'edge') { hiss(c.g, t, .11, .5, 'bandpass', 4200, 1.6, 1100); hiss(c.g, t + .04, .16, .5, 'bandpass', rnd(420, 620), 2.2, 240); thud(c.g, t + .02, 120, .1, .4); } else if (k === 'blunt') { thud(c.g, t, rnd(95, 125), .16, .95); hiss(c.g, t, .05, .55, 'bandpass', rnd(1100, 1600), 2.5); hiss(c.g, t + .035, .05, .3, 'bandpass', rnd(2000, 2700), 4); } else { thud(c.g, t, rnd(140, 175), .1, .7); hiss(c.g, t, .07, .42, 'lowpass', 700); } free(.3);
}
/** Усилие и боль героя */
export function grunt(who, k) { if (!ac || on > 9) return; { const f = /_f$/.test(who) ? 'f' : 'm', q = f + (k === 'pain' ? 'pain' : k === 'die' ? 'die' : 'hey'); if (has(q)) { play(q, { v: k === 'pain' ? .55 : k === 'die' ? .7 : .28, rate: rnd(.95, 1.06) }); return; } } const c = place(null, .55), f = /_f$/.test(who) ? 230 : 125, t = ac.currentTime; voice(c.g, t, k === 'pain' ? { f: f * 1.2, d: .28, v: .5, mouth: [A, O], rough: .06, atk: .08, end: .65 } : { f, d: .14, v: .22, mouth: [U, O], atk: .15, end: .8 }); if (k !== 'pain') hiss(c.g, t, .14, .05, 'bandpass', 1300); free(.3); }
/** Перезарядка длиной T секунд: щелчки ложатся на движения рук */
export function reload(id, T = 1.4) {
  const c = (k, at, v = .4) => play(k, { v, at: at * T, rate: rnd(.95, 1.06) }); if (/^(bow|harp|disc|crossbow|flare|gl)$/.test(id)) return void c('wind', .2);
  if (/shotgun|pump/.test(id)) { for (let i = 0; i < 4; i++) c('shellin', .12 + i * .17); return void c('slide', .85, .5); } if (id === 'revolver') { c('magout', .08); for (let i = 0; i < 3; i++) c('shellin', .3 + i * .15, .3); return void c('drum', .76); } c('magout', .1); c('magin', .56, .5); c('slide', .82, .5);
}

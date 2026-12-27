// Музыка и звуки мира. Настроение задаёт main.js: меню, дорога, город, ночь, посёлок, бой, главарь, прощание. Темы лежат в snd/ (их считает tools/sound.py); колыбельная, вальс и всё, что не загрузилось, сочиняется на ходу
const { random, min, max, PI } = Math, hz = n => 440 * 2 ** ((n - 69) / 12), pick = a => a[random() * a.length | 0];
let ac = null, out, mus, amb, wet, wind, rain, at = 0, bar = 0, tick = 0, cur = '', on = localStorage.getItem('pepel3d-mu') !== '0';
export const music = () => on, toggle = () => { on = !on; localStorage.setItem('pepel3d-mu', on ? '1' : '0'); if (ac) mus.gain.setTargetAtTime(on ? 1 : 0, ac.currentTime, .4); };
/** Лады: аккорды по тактам, ноты мелодии, длина такта, глубина баса */
const SONG = {
  day: { bar: 7, ch: [[57, 64, 67, 72], [53, 60, 64, 69], [55, 62, 67, 71], [52, 59, 64, 67]], mel: [69, 72, 74, 76, 79, 81], p: .55, cut: 900, v: .05 },
  home: { bar: 5.5, ch: [[60, 64, 67, 71], [57, 64, 67, 72], [53, 60, 65, 69], [55, 62, 65, 71]], mel: [72, 74, 76, 79, 81, 84], p: .8, cut: 1300, v: .05 },
  night: { bar: 9, ch: [[50, 57, 60, 65], [46, 53, 58, 62], [48, 55, 58, 63], [45, 52, 57, 60]], mel: [62, 65, 69, 70], p: .28, cut: 480, v: .06 },
  fight: { bar: 2.4, ch: [[45, 52, 57], [45, 52, 58], [43, 50, 55], [41, 48, 53]], mel: [], p: 0, cut: 700, v: .045, beat: 8 },
  /* колыбельная: простая мелодия, как из музыкальной шкатулки; звучит в воспоминаниях и у могил */
  lull: { bar: 4.2, ch: [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62], [57, 60, 64], [50, 53, 57], [52, 56, 59], [57, 60, 64]], mel: [], p: 0, cut: 900, v: .034, tune: [76, 0, 74, 72, 69, 0, 72, 0, 69, 0, 72, 77, 76, 0, 0, 0, 79, 0, 77, 76, 72, 0, 74, 0, 74, 0, 71, 74, 71, 0, 0, 0, 76, 0, 74, 72, 69, 0, 72, 0, 74, 0, 77, 74, 69, 0, 0, 0, 71, 0, 72, 74, 76, 0, 71, 0, 69, 0, 0, 0, 0, 0, 0, 0] },
  waltz: { bar: 1.9, ch: [[57, 60, 64], [52, 59, 62], [53, 57, 60], [55, 59, 62], [57, 60, 64], [50, 53, 57], [52, 56, 59], [57, 60, 64]], mel: [69, 71, 72, 74, 76, 77, 80, 81], p: .8, cut: 1600, v: .028, waltz: 1 },
};
// ---------- записанные темы ----------
const TR = { title: ['title'], day: ['road', 'title'], city: ['city'], home: ['home', 'road'], night: ['night'], fight: ['fight'], boss: ['boss'], sad: ['sad'] }, VOL = { fight: .62, boss: .66, night: .7, city: .6 }, file = {}; let now1 = null, rest = 0, bad = 0, turn = 0, hotT = 0;   // hotT — бой ещё звучит пять секунд после последнего врага, иначе темы дёргаются

/** Тему берём целиком в память (700 КБ) и играем обычным проигрывателем: разжатая в звук она заняла бы 20 МБ */
const fetchTrack = n => file[n] ||= fetch(`snd/${n}.mp3${window.FV?.[`snd/${n}.mp3`] ? '?v=' + window.FV[`snd/${n}.mp3`] : ''}`).then(r => r.ok ? r.blob() : Promise.reject()).then(b => URL.createObjectURL(b)).catch(() => { file[n] = null; bad = ac.currentTime + 30; return null; });
function drop(T, tau) { if (!T) return; T.g.gain.setTargetAtTime(0, ac.currentTime, tau); T.off = 1; setTimeout(() => { T.a.pause(); T.a.removeAttribute('src'); T.a.load(); T.n.disconnect(); T.g.disconnect(); }, tau * 5000 + 200); }
async function cue(k) {
  const T = { k }, L = TR[k]; now1 = T; const u = await fetchTrack(L[turn++ % L.length]); if (now1 !== T || !u) { if (now1 === T) now1 = null; return; } T.a = new Audio(u); T.n = ac.createMediaElementSource(T.a); T.g = ac.createGain(); T.g.gain.value = 0; T.n.connect(T.g).connect(mus);
  try { await T.a.play(); } catch { bad = ac.currentTime + 1e6; T.n.disconnect(); if (now1 === T) now1 = null; return; } if (now1 !== T) { drop(T, .05); return; } T.g.gain.setTargetAtTime(VOL[k] || .8, ac.currentTime, k === 'fight' || k === 'boss' ? .15 : .9);
}
/** Держать нужную тему. Бой обрывает прежнюю сразу и сам не смолкает, спокойные темы отдыхают между повторами */
function track(k, now) {
  const hot = k === 'fight' || k === 'boss', T = now1; if (T && T.k !== k) { if (T.g) drop(T, hot ? .2 : 1.2); now1 = null; rest = 0; } if (now1?.a && (now1.a.ended || now1.a.duration - now1.a.currentTime < (hot ? 2.2 : .1))) { drop(now1, .5); now1 = null; rest = hot ? 0 : now + 10 + random() * 16; }
  if (!now1 && now > rest) cue(k);
}
export const playing = () => now1?.a && !now1.a.paused ? now1.k + ' запись' : cur;
function noise(sec) { const b = ac.createBuffer(1, ac.sampleRate * sec, ac.sampleRate), a = b.getChannelData(0); let q = 0; for (let i = 0; i < a.length; i++) { q = q * .96 + (random() * 2 - 1) * .2; a[i] = q; } for (let i = 0, n = ac.sampleRate * .3 | 0; i < n; i++) a[i] = a[i] * i / n + a[a.length - n + i] * (1 - i / n); return b; }
function loop(buf, type, f, q) { const s = ac.createBufferSource(), l = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = buf; s.loop = true; l.type = type; l.frequency.value = f; l.Q.value = q; g.gain.value = 0; s.connect(l).connect(g).connect(amb); s.start(); return { l, g }; }
function build(ctx) {
  ac = ctx; out = ac.createGain(); out.connect(ac.destination); mus = ac.createGain(); mus.gain.value = on ? 1 : 0; mus.connect(out); amb = ac.createGain(); amb.connect(out);
  const N = ac.sampleRate * 2.4 | 0, ir = ac.createBuffer(2, N, ac.sampleRate); for (const c of [0, 1]) { const a = ir.getChannelData(c); for (let i = 0; i < N; i++) a[i] = (random() * 2 - 1) * (1 - i / N) ** 3; } wet = ac.createConvolver(); wet.buffer = ir; const w = ac.createGain(); w.gain.value = .55; wet.connect(w).connect(mus);
  const b = noise(5); wind = loop(b, 'bandpass', 320, .7); rain = loop(b, 'highpass', 2200, .3); at = ac.currentTime + .4;
}
function note(n, t, len, v, type, cut, soft, to = mus) {
  const o = ac.createOscillator(), l = ac.createBiquadFilter(), g = ac.createGain(); o.type = type; o.frequency.value = hz(n); o.detune.value = random() * 10 - 5; l.type = 'lowpass'; l.frequency.value = cut; g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(v, t + soft); g.gain.setValueAtTime(v, t + max(soft, len * .5)); g.gain.exponentialRampToValueAtTime(.0001, t + len); o.connect(l).connect(g); g.connect(to); g.connect(wet); o.start(t); o.stop(t + len + .05);
}
function thump(t, v) { const o = ac.createOscillator(), g = ac.createGain(); o.frequency.setValueAtTime(110, t); o.frequency.exponentialRampToValueAtTime(38, t + .16); g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(.001, t + .22); o.connect(g).connect(mus); o.start(t); o.stop(t + .25); }
function play(S, t) {
  const C = S.ch[bar % S.ch.length], L = S.bar;
  if (S.waltz) { note(C[0] - 12, t, L * .4, S.v * 1.6, 'triangle', 700, .02); for (const k of [1, 2]) for (const n of C) note(n, t + L * k / 3, L * .22, S.v * .6, 'square', 1100, .02); for (let i = 0; i < 6; i++) if (random() < (i % 2 ? .35 : S.p)) { const n = S.mel.filter(m => C.some(c => (m - c) % 12 === 0)); note(i % 2 ? pick(S.mel) : pick(n.length ? n : S.mel), t + L * i / 6, L * .3, S.v, 'sawtooth', S.cut, .03); } return; }
  for (const n of C) { note(n, t, L * 1.35, S.v * .55, 'sawtooth', S.cut * .6, L * .3); note(n + .08, t, L * 1.35, S.v * .7, 'triangle', S.cut, L * .25); } note(C[0] - 12, t, L * 1.1, S.v * 1.7, 'sine', 400, L * .1);
  if (S.tune) for (let i = 0; i < 8; i++) { const n = S.tune[(bar % 8) * 8 + i]; if (n) { note(n, t + L * i / 8, 1.9, S.v * 1.5, 'sine', 3200, .006); note(n + 12, t + L * i / 8, .7, S.v * .35, 'triangle', 4200, .004); } }
  if (S.beat) for (let i = 0; i < S.beat; i++) { const q = t + L * i / S.beat; if (i % 4 === 0 || i === 6) thump(q, .34); note(C[0] - 12 + (i % 3 === 2 ? 12 : 0), q, .2, S.v * 1.8, 'sawtooth', 520, .01); }
  for (let i = 0; i < 8; i++) if (random() < S.p * (i % 2 ? .35 : .7)) note(pick(S.mel), t + L * i / 8 + random() * .04, 2.4, S.v * .8, 'triangle', 1900, .012);
}
/** Птица днём, сверчок ночью, далёкий вой: редкие звуки поверх ветра */
function life(m) {
  const t = ac.currentTime + .05, one = (f, f2, d, v, k) => { const o = ac.createOscillator(), g = ac.createGain(); o.type = k || 'sine'; o.frequency.setValueAtTime(f, t + d[0]); o.frequency.exponentialRampToValueAtTime(f2, t + d[0] + d[1]); g.gain.setValueAtTime(.0001, t + d[0]); g.gain.linearRampToValueAtTime(v, t + d[0] + d[1] * .3); g.gain.exponentialRampToValueAtTime(.0001, t + d[0] + d[1]); o.connect(g); g.connect(amb); o.start(t + d[0]); o.stop(t + d[0] + d[1] + .02); };
  if (m.rain || m.ash || m.fight) return; if (m.night > .6) { if (random() < .5) for (let i = 0; i < 5; i++) one(4300, 4200, [i * .07, .05], .006); if (random() < .012) { one(260, 520, [0, .9], .02, 'triangle'); one(520, 300, [.85, 1.5], .018, 'triangle'); } }
  else if (m.wood && random() < .3) { const f = 2300 + random() * 1800, n = 2 + random() * 4 | 0; for (let i = 0; i < n; i++) one(f * (1 + random() * .2), f * (.75 + random() * .5), [i * .13, .1], .012); }
}
/** Зовёт main.js каждый кадр; m: night 0..1, fight, rain, ash, wood, home, inside, waltz, film */
export function step(ctx, mute, dt, m) {
  if (!ctx || ctx.state !== 'running') return; if (!ac) build(ctx); const now = ac.currentTime; tick -= dt; if (tick > 0) return; tick = .5; out.gain.setTargetAtTime(mute ? 0 : 1, now, .1); if (mute) { at = now + .3; return; }
  const q = m.inside ? .35 : 1; wind.g.gain.setTargetAtTime((m.ash ? .3 : .1 + .06 * Math.sin(now * .23)) * q, now, 1.2); wind.l.frequency.setTargetAtTime(280 + 160 * Math.sin(now * .31) + (m.ash ? 260 : 0), now, 1); rain.g.gain.setTargetAtTime(m.rain * .22 * q, now, 1); rain.l.frequency.setTargetAtTime(m.inside ? 700 : { roof: 3100, water: 1200 }[m.on] || 2000, now, .8);   /* по железу звонко, по воде глухо */ life(m);
  if (m.fight) hotT = now + 5; const k = m.lull ? 'lull' : m.title ? 'title' : m.boss ? 'boss' : m.fight || now < hotT && !m.sad ? 'fight' : m.sad ? 'sad' : m.waltz ? 'waltz' : m.home && m.night < .8 ? 'home' : m.night > .55 ? 'night' : m.city ? 'city' : 'day'; if (k !== cur) { if (k === 'fight' || cur === 'fight' || k === 'lull') at = min(at, now + .25); if (k === 'lull') bar = 0; cur = k; } if (!on) { at = now + .3; if (now1?.g) drop(now1, .3); now1 = null; return; } if (TR[k] && now > bad) { at = now + .3; return track(k, now); } if (now1) { if (now1.g) drop(now1, .8); now1 = null; } if (at < now) at = now + .1;
  while (at < now + .7) { const Z = SONG[k] || SONG[{ title: 'home', boss: 'fight', sad: 'lull', city: 'night' }[k]]; play(Z, at); at += Z.bar; bar++; if ((k === 'day' || k === 'night') && bar % 8 === 0) at += 14 + random() * 16; }
}

# Звук игры целиком из формул: python tools/sound.py [sfx|имена тем] → 3d/snd/. Чужих записей нет, поэтому лицензии ни у кого просить не надо.
# sfx.mp3 — все короткие звуки подряд, sfx.json — где какой лежит. В начале щелчок-метка: декодеры mp3 сдвигают запись, игра находит щелчок и считает от него.
import json, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.signal import butter, sosfilt, lfilter, fftconvolve

SR = 44100; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '3d', 'snd'); R = np.random.default_rng(7); PI2 = 2 * np.pi
N = lambda s: int(s * SR)
T = lambda s: np.arange(N(s)) / SR
noise = lambda s: R.standard_normal(N(s))
dec = lambda s, k: np.exp(-T(s) / k)
def filt(x, f, kind, o=2): return sosfilt(butter(o, np.clip(np.array(f) / (SR / 2), 1e-4, .98), kind, output='sos'), x)
lp = lambda x, f, o=2: filt(x, f, 'low', o); hp = lambda x, f, o=2: filt(x, f, 'high', o); bp = lambda x, a, b, o=2: filt(x, [a, b], 'band', o)
def ring(x, f, q): w = PI2 * f / SR; r = np.exp(-w / (2 * q)); return lfilter([1 - r], [1, -2 * r * np.cos(w), r * r], x)
def mix(*L):
    n = max(int(a * SR) + len(x) for a, x in L); y = np.zeros(n)
    for a, x in L: i = int(a * SR); y[i:i + len(x)] += x
    return y
def fade(x, a=.002, b=.02): x = x.copy(); i, j = max(1, N(a)), max(1, N(b)); x[:i] *= np.linspace(0, 1, i); x[-j:] *= np.linspace(1, 0, j); return x
norm = lambda x, v=.9: x / (np.abs(x).max() + 1e-9) * v
def glide(f, s): f = np.interp(T(s), np.linspace(0, s, len(f)), f) if np.ndim(f) else np.full(N(s), float(f)); return PI2 * np.cumsum(f) / SR
def tail(x, s, v, f=2200, taps=((.047, .5), (.083, .38), (.139, .3), (.21, .2), (.33, .13))):
    """Эхо улицы: отдельные отражения от домов и длинный глохнущий хвост"""
    h = np.zeros(N(s)); h[0] = 1; d = lp(noise(s), f) * dec(s, s / 4.2) * .02
    for t, a in taps:
        if t < s: i = N(t); w = lp(R.standard_normal(260) * np.exp(-np.arange(260) / 60), f); h[i:i + 260] += w[:len(h) - i] * a * .5
    return fftconvolve(x, h + d * 1.0 * v * 8, 'full')[:len(x) + N(s)] * 1.0

# ---------- выстрелы ----------
def speaker(x):   # динамик телефона не играет ниже 200 Гц: без середины выстрел в нём превращается в щелчок
    y = hp(x, 65); return norm(np.tanh(norm(y * .55 + bp(y, 500, 2400) * 1.5 + hp(y, 2400) * 2.2, 1.5)))
def blast(crack, body, f, low, tl, tv, drive=2.2, mech=None):
    """Ударная волна, тело, низ и хвост. crack с, body с, f Гц, low Гц"""
    s = body * 5 + .05; t = T(s); w = np.maximum(0, 1 - t / crack) * np.exp(-t / crack) * 1.4 - .25 * np.exp(-t / (crack * 3)) * (t > crack)
    x = w * 3 + hp(noise(s), 2600) * np.exp(-t / (crack * 1.6)) * .8 + lp(noise(s), f) * np.exp(-t / body) * 1.5 + lp(noise(s), f * .35) * np.exp(-t / (body * 2)) * 1.4
    x += np.sin(glide(low * (.45 + 1.4 * np.exp(-t / .018)), s)) * np.exp(-t / (body * 1.3)) * 1.5
    x = np.tanh(x * drive) ; L = [(0, x * .8)] + [(a, m) for a, m in (mech or [])]; return fade(speaker(tail(mix(*L), tl, tv)), .0005, tl * .4)
def metal(f, s=.12, v=.3, n=5, q=60):   # железка по железке
    x = R.standard_normal(N(s)) * dec(s, .0025); y = sum(ring(x, f * k * R.uniform(.97, 1.03), q) * a for k, a in zip([1, 1.62, 2.41, 3.3, 4.7][:n], [1, .8, .6, .45, .3])); return fade(norm(y + x * .1, v), .0003, .01)
def click(f=2600, s=.04, v=.35): return norm(bp(noise(s), f * .6, min(18000, f * 2)) * dec(s, .006), v)
def silent(f=1500): s = .3; t = T(s); x = lp(noise(s), f) * np.exp(-t / .035) + hp(noise(s), 3000) * np.exp(-t / .012) * .35 + np.sin(glide(150 * np.exp(-t / .05) + 60, s)) * np.exp(-t / .04) * .6; return fade(norm(tail(mix((0, x), (.05, metal(2100, .1, .5))), .25, .4)), .0008)
def twang(f, s, noise_v=.5): t = T(s); x = sum(np.sin(PI2 * f * k * t + k) * np.exp(-t * k * 9) / k for k in (1, 2, 3, 5)) + bp(noise(s), 900, 5200) * dec(s, .03) * noise_v; return fade(norm(x), .0005)
def whoosh(s, a, b, v=1, peak=.45):
    t = T(s); e = np.exp(-((t - s * peak) / (s * .2)) ** 2); m = np.linspace(0, 1, len(t)); x = noise(s); return fade(norm((bp(x, a * .7, a * 1.6) * (1 - m) + bp(x, b * .7, b * 1.6) * m) * e, .8 * v), .005, .03)

def shots():
    m = lambda f, a=.055, v=.22: [(a, metal(f, .1, v * 2)), (a + .035, click(3200, .03, v))]
    rack = [(.34, metal(1500, .12, .9)), (.36, click(1700, .07, .8)), (.5, metal(1900, .1, .9)), (.51, click(2300, .06, .9))]
    yield 'shot_pistol', blast(.0011, .042, 3400, 105, .55, .55, 2.4, m(2600)); yield 'shot_revolver', blast(.0016, .06, 2900, 82, .9, .75, 2.8)
    yield 'shot_shotgun', blast(.0026, .085, 2100, 58, 1.1, .85, 3.2); yield 'shot_pump', blast(.0026, .08, 2300, 62, 1.05, .8, 3.2, rack)
    yield 'shot_rifle', blast(.0014, .065, 3900, 72, 1.5, 1, 2.8, [(.42, metal(2300, .09, .5)), (.5, click(2900, .05, .5)), (.62, metal(2000, .09, .6)), (.64, click(2300, .05, .5))])
    yield 'shot_ak', blast(.0014, .052, 3300, 84, .75, .75, 3, m(1700, .06, .3)); yield 'shot_bull', blast(.0012, .046, 4000, 92, .7, .7, 2.8, m(2900)); yield 'shot_dmr', blast(.0015, .062, 3600, 74, 1.3, .95, 3, m(2100, .07, .3))
    yield 'shot_smg', blast(.0009, .03, 3900, 128, .4, .45, 2.2, m(3000, .045)); yield 'shot_uzi', blast(.0009, .027, 4400, 140, .34, .4, 2.2, m(3500, .04, .3)); yield 'shot_sniper', blast(.002, .1, 3100, 50, 2.2, 1.25, 3.4)
    yield 'shot_lmg', blast(.0016, .058, 3000, 70, .7, .75, 3.2, m(1500, .055, .34)); yield 'shot_minigun', blast(.001, .026, 3800, 95, .3, .4, 2.6)
    s = .5; t = T(s); yield 'shot_gl', fade(norm(tail(np.sin(glide(110 * np.exp(-t / .06) + 55, s)) * np.exp(-t / .07) + lp(noise(s), 900) * np.exp(-t / .03) * .9, .5, .5)), .001)
    x = lp(noise(.5), 1400) * dec(.5, .06) + np.sin(glide(90 * dec(.5, .05) + 45, .5)) * dec(.5, .08); yield 'shot_junk', norm(tail(mix((0, np.tanh(x * 3)), *[(R.uniform(.01, .3), metal(R.uniform(900, 4200), .16, .35)) for _ in range(9)]), .6, .6))
    s = .9; t = T(s); yield 'shot_flare', fade(norm(mix((0, blast(.0012, .03, 2600, 120, .2, .3) * .8), (.03, bp(noise(s), 1200, 6000) * np.exp(-t / .3) * (1 - np.exp(-t / .02)) * .8))), .001, .2)
    yield 'shot_harp', norm(mix((0, twang(95, .4)), (0, lp(noise(.2), 1800) * dec(.2, .03)), (.01, whoosh(.22, 1800, 700, .5, .2)))); yield 'shot_bow', norm(mix((0, twang(160, .3, .35)), (.01, whoosh(.2, 2600, 1200, .5, .25)))); yield 'shot_crossbow', norm(mix((0, twang(125, .3, .8)), (0, metal(1300, .12, .5)), (.01, whoosh(.2, 2400, 1100, .5, .25))))
    s = .7; t = T(s); saw = sum(np.sin(PI2 * f * t * (1 + .1 * np.exp(-t / .1))) for f in (1890, 2710, 4130)) * np.exp(-t / .22) * .25; yield 'shot_disc', fade(norm(mix((0, twang(80, .4, 1)), (0, saw), (.01, whoosh(.5, 3000, 1500, .7, .2)))), .001, .1)
    yield 'shot_sil', silent()
    s = .5; t = T(s); x = np.sign(np.sin(glide(120 + 30 * np.sin(PI2 * 60 * t), s))) * (R.random(N(s)) > .35) * np.exp(-t / .16); yield 'zap', fade(norm(hp(x, 700) + bp(noise(s), 3000, 9000) * np.exp(-t / .07)), .001, .05)
    yield 'empty', norm(mix((0, click(2400, .03, .7)), (.012, metal(3100, .06, .4))), .6)

def mech():
    yield 'magout', norm(mix((0, click(1900, .04, .6)), (.03, bp(noise(.13), 900, 3600) * np.hanning(N(.13)) * .3), (.15, metal(1300, .09, .5))), .7)
    yield 'magin', norm(mix((0, bp(noise(.09), 1200, 4200) * np.hanning(N(.09)) * .3), (.09, metal(1100, .11, .9)), (.092, click(1500, .05, .9))), .8)
    yield 'slide', norm(mix((0, bp(noise(.07), 1500, 6000) * np.hanning(N(.07)) * .4), (.05, metal(2100, .1, .7)), (.14, metal(2600, .1, 1)), (.142, click(2100, .05, 1))), .8)
    yield 'shellin', norm(mix((0, click(1500, .05, .6)), (.05, metal(1700, .08, .5)), (.08, click(2400, .04, .8))), .7); yield 'drum', norm(mix(*[(i * .045, click(2900, .03, .6 + .05 * i)) for i in range(6)], (.3, metal(1500, .12, 1))), .75)
    yield 'wind', norm(mix(*[(i * .07, click(1700, .04, .7)) for i in range(6)], (.45, metal(1900, .1, .9))), .7)
    for i in range(3): yield f'case{i}', norm(mix(*[(a, metal(R.uniform(3800, 6200), .16, v, 4, 120)) for a, v in ((0, 1), (R.uniform(.1, .16), .55), (R.uniform(.22, .3), .3))]), .6)

# ---------- удары ----------
def flesh(s=.22): t = T(s); g = bp(noise(s), 250, 1500) * (np.interp(t, np.linspace(0, s, 26), R.random(26)) ** 2) * np.exp(-t / .06); return norm(g + lp(noise(s), 420) * np.exp(-t / .03) * .8)
def crack(): return norm(mix(*[(R.uniform(0, .05), bp(noise(.03), 1100, 5200) * dec(.03, .004) * R.uniform(.4, 1)) for _ in range(7)]))
def thump(f, s=.2, k=.05): t = T(s); return np.sin(glide(f * (1 + 1.2 * np.exp(-t / .015)), s)) * np.exp(-t / k)
def hits():
    for i in range(3): yield f'edge{i}', fade(norm(mix((0, hp(noise(.09), 3200) * dec(.09, .014) * .5), (.01, flesh(.26) * .9), (.0, thump(115, .16, .035) * .7), (.03, metal(R.uniform(2600, 3600), .1, .12)))), .0005)
    for i in range(3): yield f'blunt{i}', fade(norm(mix((0, thump(R.uniform(78, 104), .24, .06) * 1.2), (0, lp(noise(.12), 1600) * dec(.12, .018)), (.012, crack() * .45), (.02, flesh(.2) * .5))), .0005)
    for i in range(2): yield f'fist{i}', fade(norm(mix((0, thump(150, .16, .035)), (0, bp(noise(.09), 500, 2600) * dec(.09, .012) * .9))), .0005)
    for i in range(2): yield f'gore{i}', fade(norm(mix((0, flesh(.42)), (.04, crack() * .5), (.09, flesh(.3) * .7), (.2, bp(noise(.25), 400, 1200) * np.hanning(N(.25)) * R.random() * .3))), .001, .08)
    for i in range(3): yield f'chop{i}', fade(norm(mix((0, bp(noise(.09), 700, 3200) * dec(.09, .01)), (0, thump(R.uniform(190, 240), .16, .03) * .9), (.0, ring(noise(.18) * dec(.18, .003), R.uniform(520, 640), 9) * 3))), .0005)
    for i in range(2): yield f'pick{i}', norm(mix((0, metal(R.uniform(2700, 3300), .3, .7, 5, 90)), (0, bp(noise(.08), 1500, 7000) * dec(.08, .008) * .8), *[(R.uniform(.05, .22), click(R.uniform(2500, 5000), .02, .16)) for _ in range(6)]))
    for i in range(2): yield f'swing{i}', whoosh(.26, 700, R.uniform(1500, 1900), .8)
    yield 'heavy', whoosh(.42, 300, 850, .9); yield 'dash', whoosh(.3, 420, 900, .8)
    for i in range(2): yield f'clank{i}', norm(mix((0, metal(R.uniform(700, 1100), .5, .9, 5, 70)), (0, click(2100, .05, .6))))
    for i in range(2): yield f'hammer{i}', norm(mix((0, metal(R.uniform(1500, 1900), .16, .55)), (0, thump(230, .12, .025)), (0, click(2600, .04, .6))))

# ---------- голоса ----------
def voice(s, f, mouth, rough=.03, breath=.08, amp=None, sub=0, drive=1):
    """Связки и рот. f — высоты по времени, mouth — гласные [(F1, F2, F3)…] по времени, rough — хрип, sub — второй голос октавой ниже"""
    n = N(s); t = T(s); f0 = np.interp(t, np.linspace(0, s, len(f)), f); jit = lp(R.standard_normal(n), 45) * 6 * rough + np.sin(PI2 * 5.2 * t) * .008; ph = np.cumsum(f0 * (1 + jit)) / SR; p = ph % 1
    g = np.where(p < .6, .5 - .5 * np.cos(np.pi * p / .6), np.maximum(0, 1 - (p - .6) / .09)); src = np.diff(g, prepend=0) * SR / f0.mean() * .12
    if sub: q = (ph / 2) % 1; src += np.diff(np.where(q < .5, q, 0), prepend=0) * SR / f0.mean() * .12 * sub
    src *= 1 + rough * 5 * lp(R.standard_normal(n), 70) * 3; src += noise(s)[:n] * breath * (.4 + g); y = np.zeros(n); M = np.array(mouth, float); K = 24; e = np.linspace(0, n, K + 1).astype(int)
    for j, (bw, a) in enumerate(((70, 1), (95, .75), (150, .4), (220, .22))):   # каждая форманта едет по времени короткими окнами
        F = np.interp(np.linspace(0, 1, K), np.linspace(0, 1, len(M)), M[:, j] if j < M.shape[1] else np.full(len(M), 3600.)); zi = np.zeros(2)
        for i in range(K): w = PI2 * F[i] / SR; r = np.exp(-np.pi * bw / SR); o, zi = lfilter([(1 - r * r) * 1.2], [1, -2 * r * np.cos(w), r * r], src[e[i]:e[i + 1]], zi=zi); y[e[i]:e[i + 1]] += o * a
    a = np.interp(t, np.linspace(0, s, len(amp or [0, 1, .8, 0])), amp or [0, 1, .8, 0]); return fade(norm(np.tanh(norm(y * a, 1.6) * drive)), .006, .05)
A, O, U, E, I, M_ = (730, 1090, 2440), (570, 840, 2410), (320, 800, 2240), (530, 1840, 2480), (290, 2250, 3000), (280, 1000, 2100)
def voices():
    for i in range(4): h = R.uniform(62, 88); yield f'zidle{i}', voice(R.uniform(1.1, 1.8), [h, h * 1.18, h * .95, h * .8], [U, O, A if i % 2 else O, U], .11, .25, [0, .8, 1, .6, 0], .8, 1.6)
    for i in range(3): h = R.uniform(95, 125); yield f'zsee{i}', voice(R.uniform(.9, 1.3), [h, h * 1.7, h * 1.5, h * .8], [O, A, A, U], .16, .35, [0, 1, .9, .7, 0], .9, 2.6)
    for i in range(3): h = R.uniform(120, 160); yield f'zbite{i}', voice(.5, [h, h * 1.4, h * .7], [E, A, O], .2, .4, [.2, 1, .8, 0], .7, 3)
    for i in range(3): h = R.uniform(90, 120); yield f'zdie{i}', voice(1.1, [h * 1.3, h, h * .6, h * .45], [A, O, U, M_], .14, .45, [.4, 1, .6, .4, 0], .8, 1.8)
    yield 'zbig', voice(1.7, [46, 60, 52, 38], [O, A, O, U], .15, .3, [0, 1, 1, .6, 0], 1, 2.6); yield 'zscream', voice(1.5, [520, 980, 900, 620], [E, A, A, E], .12, .5, [.1, 1, 1, .7, 0], .5, 2.4)
    for i in range(4): h = R.uniform(150, 185); yield f'mpain{i}', voice(R.uniform(.24, .42), [h, h * 1.25, h * .8], [[A, O, E, O][i], A, [O, U, O, M_][i]], .035, .15, [.3, 1, .6, 0], 0, 1.5)
    for i in range(3): h = R.uniform(290, 340); yield f'fpain{i}', voice(R.uniform(.24, .4), [h, h * 1.3, h * .85], [[A, E, O][i], A, E], .025, .16, [.3, 1, .6, 0], 0, 1.3)
    for i in range(2): h = R.uniform(125, 145); yield f'mhey{i}', voice(.2, [h, h * 1.1, h * .8], [U, O, M_], .03, .5, [.2, 1, 0]); yield f'fhey{i}', voice(.18, [h * 2, h * 2.2, h * 1.7], [U, O, M_], .02, .5, [.2, 1, 0])
    yield 'mdie', voice(1.2, [190, 210, 140, 90], [A, A, O, M_], .06, .3, [.5, 1, .7, .3, 0], 0, 1.6); yield 'fdie', voice(1.1, [360, 420, 290, 190], [A, A, E, M_], .05, .3, [.5, 1, .7, .3, 0], 0, 1.4); yield 'scream', voice(1.3, [430, 760, 700, 480], [A, A, A, E], .05, .2, [.2, 1, 1, .7, 0], 0, 2)
    yield 'sob', norm(mix(*[(i * .5, voice(.34, [330 - i * 18, 390 - i * 20, 250], [M_, E, M_], .03, .5, [0, 1, 0]) * (.9 - i * .15)) for i in range(3)])); yield 'laugh', norm(mix(*[(i * .17, voice(.14, [250 - i * 9, 200 - i * 9], [A, A], .06, .4, [.2, 1, 0]) * (1 - i * .1)) for i in range(7)]))
    s = 2; yield 'whisper', fade(norm(sum(ring(noise(s) * np.abs(lp(noise(s), 5)) * 30, f, 7) for f in (900, 1900, 3300))), .2, .4)
    for i in range(2): h = R.uniform(260, 330); yield f'bark{i}', voice(.2, [h, h * 1.6, h * .7], [O, A, O], .16, .3, [.6, 1, .1, 0], .7, 3)
    yield 'howl', norm(tail(voice(2.6, [240, 420, 470, 460, 330], [U, O, U, U, U], .01, .06, [0, .8, 1, .9, 0]), .8, .7)); yield 'growl', voice(1, [70, 82, 74], [O, U, O], .3, .5, [0, 1, 1, 0], 1, 2.6)
    for i in range(2): yield f'caw{i}', voice(.32, [560, 640, 480], [A, E, A], .24, .5, [.4, 1, .7, 0], .5, 3)

# ---------- шаги ----------
def steps():
    def one(kind):
        g = lambda s, a, b, k, v: bp(noise(s), a, b) * (R.random(N(s)) ** 3 if kind in ('snow', 'grass') else 1) * dec(s, k) * v
        if kind == 'grass': return mix((0, lp(noise(.09), 500) * dec(.09, .02) * .7), (0, g(.14, 1500, 7000, .035, .7)), (.06, g(.13, 2200, 8000, .04, .4)))
        if kind == 'dirt': return mix((0, lp(noise(.1), 520) * dec(.1, .022)), (.0, thump(85, .1, .02) * .5), (.05, g(.08, 1200, 4200, .016, .25)))
        if kind == 'road': return mix((0, thump(R.uniform(110, 140), .07, .012) * .7), (0, g(.05, 700, 3400, .008, 1)), (.055, g(.05, 1200, 5200, .012, .5)))
        if kind == 'wood': return mix((0, thump(R.uniform(120, 170), .16, .035)), (0, ring(noise(.18) * dec(.18, .004), R.uniform(300, 420), 8) * 2.4), (.05, g(.05, 800, 3000, .01, .3)))
        if kind == 'snow': return mix((0, g(.13, 900, 3600, .045, 1)), (.07, g(.14, 1500, 5200, .04, .8)), (0, lp(noise(.1), 400) * dec(.1, .03) * .5))
        w = sum(np.sin(glide(np.linspace(a, a * 1.9, 5), .12)) * dec(.12, .02) * .12 for a in R.uniform(500, 1300, 3)); return mix((0, bp(noise(.24), 500, 3800) * np.hanning(N(.24)) ** .5 * dec(.24, .07)), (.05, w), (.09, w * .7))
    for k in ('grass', 'dirt', 'road', 'wood', 'snow', 'water'):
        for i in range(4): yield f'{k}{i}', fade(norm(one(k), .8), .001, .03)

# ---------- вещи, мир ----------
def world():
    def bell(f, s, v=1): t = T(s); return sum(np.sin(PI2 * f * k * t) * np.exp(-t * (3 + k * 2.2)) * a for k, a in ((1, 1), (2.01, .5), (3.02, .22), (4.7, .1))) * v
    boom = lambda s, k: (lambda t: norm(tail(np.tanh(3 * (np.sin(glide(70 * np.exp(-t / .12) + 32, s)) * np.exp(-t / .3) * 1.4 + lp(noise(s), 1500) * np.exp(-t / .09) + lp(noise(s), 320) * np.exp(-t / .35) * 1.6 + hp(noise(s), 2500) * np.exp(-t / .03) * .7)), 1.6, k)))(T(s))
    debris = lambda n, a, b, s: mix(*[(R.uniform(.02, s), metal(R.uniform(a, b), .1, R.uniform(.05, .25), 3, 20)) for _ in range(n)])
    yield 'boom0', fade(speaker(boom(1, 1)), .001, .6); yield 'boom1', fade(speaker(mix((0, boom(.8, .8)), (.2, debris(26, 700, 3000, 1.1) * .6))), .001, .5)
    yield 'crash', fade(norm(mix((0, lp(noise(.4), 1900) * dec(.4, .07)), (0, thump(75, .3, .09)), (.02, debris(18, 400, 2200, .5)))), .001, .1); yield 'woodfall', fade(norm(mix((0, thump(62, .5, .13) * 1.2), (0, lp(noise(.5), 900) * dec(.5, .1)), *[(R.uniform(0, .4), crack() * R.uniform(.2, .6)) for _ in range(9)])), .001, .1)
    yield 'glass', fade(norm(mix((0, hp(noise(.1), 3500) * dec(.1, .01)), *[(R.uniform(0, .5) ** 1.5, metal(R.uniform(3200, 9000), .2, R.uniform(.1, .6), 4, 160)) for _ in range(26)])), .001, .1)
    s = .7; t = T(s); cr = np.sin(glide(180 + 260 * np.interp(t, np.linspace(0, s, 9), R.random(9)), s)); yield 'door', fade(norm(mix((0, bp(np.sign(cr) * (R.random(N(s)) > .2), 500, 2600) * np.hanning(N(s)) * .35), (.6, thump(105, .25, .05)), (.6, click(1500, .06, .7)))), .01)
    yield 'knock', norm(mix(*[(i * .27, mix((0, thump(165, .14, .03)), (0, bp(noise(.05), 500, 2500) * dec(.05, .007)))) for i in range(3)])); yield 'box', norm(mix((0, bp(noise(.2), 700, 4200) * np.hanning(N(.2)) * .35), (.1, click(1300, .06, .5)), (.22, bp(noise(.22), 900, 5200) * np.hanning(N(.22)) * .3), (.33, metal(1700, .1, .3))), .7)
    yield 'item', norm(mix((0, bp(noise(.09), 1200, 6000) * np.hanning(N(.09)) * .4), (.05, bell(880, .22) * .35)), .55); yield 'ui', norm(mix((0, click(3000, .02, .5)), (0, np.sin(PI2 * 620 * T(.05)) * dec(.05, .01) * .6)), .4)
    yield 'good', fade(norm(mix((0, bell(587, .7)), (.1, bell(880, .8)), (.2, bell(1175, .7) * .5)), .5), .002, .2); yield 'bad', fade(norm(mix((0, lp(bell(196, .5), 1200)), (.13, lp(bell(147, .6), 1000))), .6), .004, .2); yield 'coin', norm(mix((0, metal(4200, .25, .7, 4, 160)), (.07, metal(5100, .3, .6, 4, 180))), .5)
    yield 'eat', norm(mix(*[(i * .19, bp(noise(.11), 700, 4600) * R.random(N(.11)) ** 3 * np.hanning(N(.11))) for i in range(3)]), .6); yield 'drink', norm(mix(*[(i * .24, np.sin(glide([240, 420, 300], .13)) * np.hanning(N(.13))) for i in range(3)]), .5)
    s = 1.1; t = T(s); yield 'flame', fade(norm(lp(noise(s), 1100) * (1 - np.exp(-t / .05)) * np.exp(-t / .4) + bp(noise(s), 2000, 6000) * (R.random(N(s)) > .995) * 6), .01, .2)
    s = 1.2; t = T(s); yield 'horn', fade(norm(sum(np.tanh(2 * np.sin(PI2 * f * t)) for f in (349, 440)) * np.interp(t, [0, .02, .9, 1.2], [0, 1, 1, 0])), .01, .1); s = 3; t = T(s); yield 'siren', fade(norm(lp(np.tanh(3 * np.sin(glide(np.array([300, 640, 640, 300]), s))), 2400)), .2, .5)
    yield 'skid', fade(norm(bp(noise(.6), 900, 1500, 3) + ring(noise(.6), 1150, 30) * 5), .02, .2); s = .9; t = T(s); yield 'drip', norm(tail(np.sin(glide([900, 1500, 1300], .06)) * dec(.06, .012), .8, .8)); yield 'saw', fade(norm(np.sign(np.sin(glide(95 + 12 * np.sin(PI2 * 9 * T(.4)), .4))) * .5 + bp(noise(.4), 1800, 6200) * .7), .01, .05)
    s = 4.6; t = T(s); roll = lp(noise(s), 150) * (np.exp(-t / 1.3) + .5 * np.exp(-((t - 1.1) / .35) ** 2) + .35 * np.exp(-((t - 2.1) / .5) ** 2)); hit = mix((0, crack()), (.05, crack() * .8), (.13, crack() * .5)); yield 'thunder', fade(norm(mix((0, norm(hit) * .55), (.02, norm(roll)), (.02, norm(lp(noise(1.1), 900) * np.exp(-T(1.1) / .22)) * .7))), .002, .8)
    yield 'cough', fade(norm(mix(*[(a, (bp(noise(.2), 380, 2100) * np.exp(-T(.2) / .05) + .5 * lp(noise(.2), 420) * np.exp(-T(.2) / .07)) * v) for a, v in ((0, 1), (.24, .75), (.62, .9), (.84, .5))])), .002, .06)
    yield 'crunch', fade(norm(mix(*[(R.uniform(0, .16), crack() * R.uniform(.4, 1)) for _ in range(5)])), .001, .05)
    s = 5; t = T(s); yield 'rumble', fade(norm(lp(noise(s), 105) * (.5 * np.exp(-((t - .8) / .5) ** 2) + np.exp(-((t - 1.8) / .7) ** 2) + .45 * np.exp(-((t - 3.2) / .8) ** 2))), .3, 1.2)
    s = 1.6; t = T(s); yield 'heli', fade(norm(lp(noise(s), 420) * np.exp(-((t * 11) % 1) / .16)), .1, .3); yield 'tram', norm(mix((0, metal(1480, .8, .9, 5, 260)), (.22, metal(1480, .9, .8, 5, 260))), .7); yield 'thunder', fade(norm(lp(noise(3.4), 260, 3) * np.interp(T(3.4), [0, .05, .3, .6, .9, 1.5, 3.4], [0, 1, .4, .9, .5, .4, 0])), .01, .8)
    # петли: движок на холостых, печной огонь, рой мух. Конец сходится с началом
    def loop(x, k=.12): j = N(k); w = np.linspace(0, 1, j); y = x[:-j].copy(); y[:j] = y[:j] * w ** .5 + x[-j:] * (1 - w) ** .5; return norm(y, .7)
    f = 28; s = 40 / f; t = T(s); ph = (t * f) % 1; k = np.floor(t * f).astype(int) % 4; w = np.exp(-ph * 5) * np.array([1, .82, .93, .76])[k]; yield 'engine', norm(np.tanh(2.2 * (lp(noise(s), 900) * w * 1.2 + np.sin(PI2 * f * t) * .9 + np.sin(PI2 * f * 2 * t + 1) * .6 + np.sin(PI2 * f * .5 * t) * .5 + np.sin(PI2 * f * 3 * t) * .25)), .7)
    s = 3.1; yield 'fire', loop(lp(noise(s), 380) * .8 + bp(noise(s), 1500, 7000) * (lp((R.random(N(s)) > .9994) * 60., 300) + .02) * 2); s = 1.7; t = T(s); yield 'flies', loop(sum(np.sin(glide(f + 14 * lp(noise(s), 3) * 12, s)) * (.6 + lp(noise(s), 2) * 9) for f in (178, 203, 231)))

# ---------- птицы, лягушки, насекомые ----------
def chirp(f, s, v=1, h=.25, buzz=0):   # свист птичьей гортани: высота бежит по точкам f, h — вторая гармоника, buzz — дрожь
    t = T(s); ph = glide(f, s); x = np.sin(ph) + h * np.sin(2 * ph) + h * h * np.sin(3 * ph); return x * np.hanning(N(s)) ** .6 * (1 - buzz * (.5 + .5 * np.sin(PI2 * 47 * t))) * v
def fauna():
    u = R.uniform
    for i in range(2): h = u(400, 440); yield f'coo{i}', fade(norm(lp(mix(*[(a, voice(d, [h * k, h * k * 1.12, h * k * .92], [U, U, U], .02, .06, [0, 1, 1, 0]) * v) for a, d, k, v in ((0, .28, .9, .6), (.32, .62, 1, 1), (1.02, .3, .86, .6))]), 1300)), .01, .1)
    for i in range(2): yield f'gullcry{i}', norm(mix(*[(a, voice(d, [760 * k, 1180 * k, 1040 * k, 700 * k], [E, A, A, O], .05, .2, [.2, 1, .8, 0], 0, 2) * v) for a, d, k, v in ((0, .5, 1, 1), (.58, .26, .94, .9), (.88, .24, .92, .8), (1.16, .22, .9, .6))]))
    for i in range(4): yield f'tweet{i}', norm(mix(*[(j * u(.15, .2) + u(0, .03), chirp([u(3300, 3900), u(4300, 5200), u(2900, 3500)], u(.05, .09), u(.6, 1), .3, .3)) for j in range(3 + i % 3)]), .7)   # воробей
    for i in range(2): k = u(.96, 1.04); yield f'tit{i}', norm(mix(*[(j * .36 + a, chirp([f * k, f * k * .985], d, v, .08)) for j in range(3) for a, f, d, v in ((0, 5600, .11, 1), (.15, 4100, .15, .85))]), .6)
    yield 'finch', fade(norm(mix((0, chirp([2350, 2250, 1980], .42, 1, .1)), (.6, chirp([2300, 2200, 1900], .46, .8, .1)))), .02, .1) * .6
    for i in range(2): yield f'magpie{i}', norm(mix(*[(j * u(.082, .094), voice(.075, [u(1000, 1150), 900], [A, E], .5, 1.4, [.3, 1, 0], .4, 4) * u(.7, 1)) for j in range(9 + i * 4)]))
    yield 'owl', fade(norm(tail(mix((0, voice(.55, [355, 390, 365], [U, U, U], .01, .08, [0, 1, .9, 0])), (.95, voice(.14, [350, 370], [U, U], .01, .08, [0, 1, 0]) * .5), (1.2, voice(1.1, [360, 400, 380, 350], [U, U, U, U], .05, .08, [0, .8, 1, .7, 0]))), .9, .6)), .01, .4)
    yield 'peck', norm(mix(*[(.043 * j + .0004 * j * j, (ring(noise(.05) * dec(.05, .0016), u(840, 900), 11) * 3 + bp(noise(.05), 900, 3800) * dec(.05, .003)) * (1 - .028 * j)) for j in range(20)]))
    for i in range(2): h = u(215, 250); yield f'quack{i}', norm(mix(*[(j * .21, voice(.17, [h * 1.1, h * 1.25, h * .9], [E, A, E], .12, .2, [.4, 1, 0], .6, 4) * (1 - j * .14)) for j in range(3 + i)]))
    for i in range(2): h = u(330, 390); yield f'honk{i}', norm(tail(mix((0, voice(.16, [h, h * 1.2], [O, A], .1, .2, [.4, 1, 0], .5, 3)), (.17, voice(.26, [h * 1.5, h * 1.7, h * 1.3], [A, E, A], .1, .2, [.4, 1, .6, 0], .5, 3))), .6, .4))
    yield 'swallow', norm(mix(*[(u(0, 1.5), chirp([u(2900, 6200) for _ in range(4)], u(.05, .13), u(.4, 1), .2, .4)) for _ in range(20)]), .6)
    yield 'stork', norm(mix(*[(.071 * j - .0006 * j * j, (ring(noise(.05) * dec(.05, .0012), u(1500, 1750), 8) * 3) * np.interp(j, [0, 5, 16, 22], [.4, 1, .9, .3])) for j in range(22)]))
    yield 'hawk', fade(norm(tail(voice(1.05, [2100, 2650, 2500, 1900], [E, I, I, E], .06, .35, [.1, 1, .85, .5, 0], 0, 2) + .5 * chirp([2150, 2700, 2500, 1900], 1.05), .6, .5)), .01, .2)
    yield 'heron', voice(.42, [210, 260, 190], [A, A, O], .6, .9, [.4, 1, .7, 0], .9, 4)
    yield 'zhora', norm(tail(mix((0, voice(.3, [300, 340, 320], [U, O, U], .03, .1, [0, 1, 0])), *[(.42 + j * .2, voice(.15, [400 - j * 16, 330 - j * 14], [O, A], .1, .35, [.2, 1, 0], .4, 2)) for j in range(6)]), .8, .5))
    for i in range(3): h = u(500, 680); s = .32; t = T(s); yield f'frog{i}', fade(norm(bp(np.sign(np.sin(PI2 * h * t)) * (np.sin(PI2 * u(34, 42) * t) > .1) + noise(s) * .1, 500, 2600) * np.interp(t, [0, .05, .26, s], [0, 1, 1, 0])), .005, .03)
    s = 1.3; t = T(s); yield 'cricket', fade(norm(np.sin(PI2 * 4350 * t) * np.maximum(0, np.sin(PI2 * 27 * t)) ** 2 * (((t * 2.6) % 1) < .62)), .01, .05) * .5
    s = 1.8; yield 'gnat', fade(norm(np.sin(glide([610, 640, 600, 660, 620], s)) + .5 * np.sin(2 * glide([610, 640, 600, 660, 620], s))) * np.interp(T(s), [0, .8, s], [.1, 1, .05]), .1, .3) * .5
    s = 1.5; yield 'bees', fade(norm(np.tanh(2 * sum(np.sin(glide(f + 160 * lp(noise(s), 3), s)) for f in (208, 226, 247)))) * np.interp(T(s), [0, .5, s], [.2, 1, .1]), .1, .3) * .7
    for i in range(2): yield f'splash{i}', fade(norm(mix((0, bp(noise(.5), 500, 4200) * dec(.5, .09)), (.02, lp(noise(.3), 600) * dec(.3, .05) * 1.4), *[(u(.05, .5), np.sin(glide([u(500, 900), u(1000, 1700)], .05)) * np.hanning(N(.05)) * u(.1, .35)) for _ in range(9)])), .002, .1)
    yield 'squeak', norm(mix(*[(j * .13, chirp([u(2600, 3200), u(3600, 4400), u(3000, 3400)], .08, 1, .4, .2)) for j in range(3)]), .7)
    yield 'wings', fade(norm(mix(*[(j * .085, bp(noise(.09), 350, 2600) * np.hanning(N(.09)) * (1 - j * .08)) for j in range(9)])), .003, .05)

def beasts():
    u = R.uniform; seq = lambda *L: norm(mix(*L))
    yield 'deer', fade(norm(tail(voice(1.5, [190, 250, 230, 160], [O, A, O, U], .4, .6, [.1, 1, .9, 0], .9, 3.2), .7, .5)), .02, .2); yield 'moose', fade(norm(tail(voice(1.7, [120, 165, 150, 100], [U, O, O, U], .3, .5, [.1, 1, .8, 0], .8, 2.6), .8, .5)), .02, .2)
    for i in range(2): yield f'grunt{i}', seq(*[(j * u(.2, .27), voice(.16, [u(70, 90), u(95, 120), 70], [U, O, U], .5, .9, [.3, 1, 0], 1, 4) * u(.7, 1)) for j in range(3)])
    yield 'yip', seq((0, voice(.16, [560, 900, 620], [E, A, E], .2, .4, [.5, 1, 0], .3, 3)), (.24, voice(.14, [600, 980, 640], [E, A, E], .2, .4, [.5, 1, 0], .3, 3)), (.46, voice(.3, [640, 1050, 700, 480], [E, A, A, E], .25, .5, [.4, 1, .6, 0], .3, 3)))
    yield 'bear', fade(norm(tail(voice(1.8, [70, 105, 92, 60], [O, A, A, O], .4, .6, [.1, 1, .9, 0], 1, 4), .8, .7)), .01, .2)
    for i in range(3): h = u(480, 620); yield f'meow{i}', voice(u(.5, .85), [h * .8, h * 1.25, h * 1.1, h * .7], [I, E, A, U], .03, .12, [.1, 1, .8, 0], 0, 1.4)
    for i in range(2): h = u(330, 420); s = .9; yield f'bleat{i}', norm(voice(s, [h, h * 1.1, h], [E, A, E], .06, .2, [.3, 1, .8, 0], 0, 2) * (1 + .75 * np.sin(PI2 * 9.5 * T(s)))[:N(s)])
    for i in range(2): yield f'cluck{i}', seq(*[(j * .17, voice(.09, [u(420, 520), 380], [O, A], .15, .4, [.5, 1, 0], .3, 2.4) * .7) for j in range(4)], (.74, voice(.34, [560, 820, 700, 430], [A, E, A, O], .2, .4, [.3, 1, .7, 0], .3, 3)))
    yield 'bray', seq(*[(j * .62, voice(.3, [520, 760, 620], [I, E, I], .4, 1.2, [.3, 1, 0], .4, 3) * (1 - j * .12)) for j in range(4)], *[(.31 + j * .62, voice(.3, [150, 175, 130], [A, O, U], .5, .8, [.3, 1, 0], 1, 4) * (1 - j * .12)) for j in range(4)])
    for i in range(2): h = u(128, 150); yield f'moo{i}', fade(voice(u(1.5, 1.9), [h * .8, h, h * 1.12, h * .8], [M_, U, O, U], .04, .1, [.2, 1, .9, 0], .5, 1.8), .05, .25)
    s = 1.5; t = T(s); yield 'neigh', norm(voice(s, [700, 1250, 1050, 800, 420], [I, E, E, A, O], .12, .3, [.2, 1, .8, .5, 0], .2, 2.4) * (1 + .6 * np.sin(PI2 * 13 * t))[:N(s)])
    for i in range(2): yield f'squeal{i}', seq((0, voice(.13, [110, 130], [U, O], .5, .9, [.4, 1, 0], 1, 3.5)), (.17, voice(.13, [115, 135], [U, O], .5, .9, [.4, 1, 0], 1, 3.5)), (.38, voice(.5, [700, 1150, 980, 650], [E, I, E, A], .25, .4, [.2, 1, .8, 0], .4, 3)))
    yield 'chit', seq(*[(j * .075 + (j > 5) * .2, voice(.06, [u(1300, 1700), 1200], [E, I], .4, 1, [.5, 1, 0], .2, 4)) for j in range(13)]); yield 'snuff', seq(*[(j * u(.13, .19), bp(noise(.09), 700, 3400) * np.hanning(N(.09)) * u(.4, 1)) for j in range(7)])
    yield 'hare', seq(*[(j * .085, mix((0, thump(130, .09, .02)), (0, bp(noise(.05), 300, 1500) * dec(.05, .008) * .6))) for j in range(6)])
    s = 2.1; t = T(s); yield 'purr', fade(norm(lp(noise(s), 420) * (.5 + .5 * np.sin(PI2 * 24 * t)) * (.6 + .4 * np.sin(PI2 * .95 * t))), .1, .2) * .6; yield 'hoof', seq((0, thump(210, .1, .018)), (0, click(1300, .04, .7)))

def sfx():
    os.makedirs(OUT, exist_ok=True); y = [np.zeros(N(.1)), [.95], np.zeros(N(.15))]; at = N(.25) + 1; J = {}
    for G in (shots, mech, hits, voices, steps, world, fauna, beasts):
        for k, x in G():
            x = np.nan_to_num(x); e = np.abs(x) > .004; x = x[:len(e) - np.argmax(e[::-1])]; rms = np.sqrt(np.mean(x[:N(.35)] ** 2)); x = x * min(1, .93 / np.abs(x).max()); assert rms > .005, k; J[k] = [round((at - N(.1)) / SR, 4), round(len(x) / SR, 4)]; pad = np.zeros(N(.06)); y += [x, pad]; at += len(x) + len(pad)
    save(np.concatenate(y), 'sfx', 1, 96, 44100); json.dump(J, open(os.path.join(OUT, 'sfx.json'), 'w'), separators=(',', ':')); print('sfx', len(J), 'звуков', round(at / SR), 'с')
def save(x, name, ch, kb, sr):
    p = (np.clip(x, -1, 1) * 32000).astype('<i2').tobytes(); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-ar', str(sr), '-b:a', f'{kb}k', '-map_metadata', '-1', os.path.join(OUT, name + '.mp3')], input=p, check=True)

# ---------- музыка ----------
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
def pluck(n, s=2.4, v=1, bright=.5, damp=.996):   # струна
    f = hz(n); L = SR / f; k = int(L); a = L - k; x = np.zeros(N(s)); b = R.uniform(-1, 1, k + 2); b = lp(b, 1200 + 7000 * bright, 1); x[:k + 2] = b - b.mean(); d = np.zeros(k + 4); d[0] = 1; g = damp ** (110 / f) ** .5; c = np.convolve([1 - a, a], [.12, .76, .12]) * g; d[k - 1:k + 3] -= c[:4] if k > 1 else 0; y = lfilter([1], d, x); y = y + ring(y, 210, 3) * .25 + ring(y, 105, 3) * .2; return fade(norm(y) * v, .001, .15)
def felt(n, s=3.4, v=1):   # пианино под войлоком
    f = hz(n); t = T(s); y = sum(np.sin(PI2 * f * k * (1 + .00035 * k * k) ** .5 * t + k) * np.exp(-t * (.75 + .32 * k) * (f / 260) ** .35) * k ** -1.7 for k in range(1, 8)); return fade((norm(y) + lp(noise(s), 500) * dec(s, .02) * .25) * v, .004, .3)
def bow(n, s, v=1, dark=1500, vib=.006):   # виолончель, скрипка
    t = T(s); f = hz(n) * (1 + vib * np.sin(PI2 * 5.1 * t) * np.minimum(1, t / .7) + .002 * lp(noise(s), 3) * 8); y = np.zeros(len(t))
    for d in (-.0018, 0, .0021): p = (np.cumsum(f * (1 + d)) / SR + R.random()) % 1; y += 2 * p - 1
    y = lp(y, dark, 2) + ring(y, 420, 4) * .5 + ring(y, 980, 5) * .3 + bp(noise(s), 1500, 4000) * .03; a, b = min(.35, s * .3), min(.6, s * .35); return norm(y) * v * np.interp(t, [0, a, s - b, s], [0, 1, .85, 0])
def pad(L, s, v=1, cut=900): t = T(s); y = sum(((np.cumsum(np.full(len(t), hz(n) * (1 + d))) / SR + R.random()) % 1) * 2 - 1 for n in L for d in (-.004, .0033)); return norm(lp(y, cut, 3)) * v * np.interp(t, [0, s * .3, s * .7, s], [0, 1, 1, 0])
def choir(L, s, v=1): y = sum(voice(s, [hz(n) * R.uniform(.995, 1.005)] * 3, [O, A, O], .004, .05, [0, .9, 1, .7, 0]) for n in L); return norm(lp(y, 2600)) * v
def bass(n, s, v=1, cut=700, dr=1.5): t = T(s); p = (hz(n) * t) % 1; return fade(np.tanh(dr * (lp(2 * p - 1, cut, 2) + np.sin(PI2 * hz(n) * t) * .8)) * np.exp(-t / (s * .7)) * v, .004, .03)
def kick(v=1): t = T(.35); return (np.sin(glide(48 + 130 * np.exp(-t / .022), .35)) * np.exp(-t / .11) + click(3000, .35, .15)) * v
def taiko(f=70, v=1): t = T(.9); return (np.sin(glide(f * (1 + .5 * np.exp(-t / .04)), .9)) * np.exp(-t / .22) + bp(noise(.9), 200, 1400) * np.exp(-t / .03) * .6) * v
def snare(v=1): t = T(.25); return (bp(noise(.25), 900, 7500) * np.exp(-t / .055) + np.sin(PI2 * 190 * t) * np.exp(-t / .04) * .7) * v * .8
def hat(v=1, k=.018): return hp(noise(.12), 7000) * dec(.12, k) * v * .35
def riff(n, s, v=1): y = pluck(n, s, 1, .9, .9975) + pluck(n + 7, s, .8, .9, .9975); return fade(lp(np.tanh(y * 6), 3200) * v * .6, .002, .05)

class Song:
    def __init__(s, bpm, sec): s.b = 60 / bpm; s.y = np.zeros((2, N(sec + 4))); s.w = np.zeros((2, N(sec + 4))); s.sec = sec
    def put(s, beat, x, pan=0, wet=.3, hum=.006):
        i = max(0, int((beat * s.b + R.normal(0, hum)) * SR)); x = x[:max(0, s.y.shape[1] - i)]
        for c, g in ((0, np.cos((pan + 1) * np.pi / 4)), (1, np.sin((pan + 1) * np.pi / 4))): s.y[c, i:i + len(x)] += x * g; s.w[c, i:i + len(x)] += x * g * wet
    def out(s, name, room=2.6, cut=4200, a=1.2, b=3, loud=.13):
        h = [lp(noise(room), cut) * dec(room, room / 5) for _ in (0, 1)]; y = np.stack([s.y[c] + fftconvolve(s.w[c], h[c] / np.sqrt((h[c] ** 2).sum()), 'full')[:s.y.shape[1]] for c in (0, 1)])[:, :N(s.sec)]; y = np.stack([hp(q, 32) for q in y])
        y = y / np.sqrt((y ** 2).mean()) * loud; y = np.tanh(y * 1.15); y[:, :N(a)] *= np.linspace(0, 1, N(a)) ** 1.5; y[:, -N(b):] *= np.linspace(1, 0, N(b)) ** 1.5; save(y.T.reshape(-1), name, 2, 80, 32000); print(name, round(s.sec), 'с, пик', round(float(np.abs(y).max()), 2))

LULL = [76, 0, 74, 72, 69, 0, 72, 0, 69, 0, 72, 77, 76, 0, 0, 0, 79, 0, 77, 76, 72, 0, 74, 0, 74, 0, 71, 74, 71, 0, 0, 0, 76, 0, 74, 72, 69, 0, 72, 0, 74, 0, 77, 74, 69, 0, 0, 0, 71, 0, 72, 74, 76, 0, 71, 0, 69, 0, 0, 0, 0, 0, 0, 0]   # колыбельная Сони: та же, что в sound.js
LCH = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62], [57, 60, 64], [50, 53, 57], [52, 56, 59], [57, 60, 64]]
def title():   # меню: колыбельная на пианино, потом её подхватывает виолончель
    s = Song(66, 72)
    for bar in range(18):
        C = LCH[bar % 8]; b = bar * 4
        s.put(b, pad([n - 12 for n in C] + [C[0]], 5.2 * s.b, .16 + .05 * (bar > 7), 700), 0, .5); [s.put(b + i * .5, pluck(C[[0, 1, 2, 1, 0, 2, 1, 2][i]] - (12 if i == 0 else 0), 2.2, .28, .3), -.35, .3) for i in range(8) if bar > 3]
        if bar >= 1 and bar < 17: [s.put(b + i * .5, felt(n, 3, .42 if bar < 9 else .26), .2, .5) for i, n in enumerate(LULL[((bar - 1) % 8) * 8:((bar - 1) % 8) * 8 + 8]) if n]
        if bar > 8 and bar < 17:
            L = LULL[((bar - 9) % 8) * 8:((bar - 9) % 8) * 8 + 8]; k = [i for i, n in enumerate(L) if n]; [s.put(b + i * .5, bow(L[i] - 12, max(.6, ((k + [8])[j + 1] - i) * .5 * s.b + .25), .34), .1, .6) for j, i in enumerate(k)]
        if bar > 9: s.put(b, taiko(52, .3), 0, .6)
    s.out('title', 3.4, 3600, 1.5, 5)
def sad():   # прощания и могилы
    s = Song(56, 73); C = [[52, 55, 59], [48, 52, 55], [55, 59, 62], [50, 54, 57], [52, 55, 59], [45, 48, 52], [47, 51, 54], [52, 55, 59]]; M = [(0, 71, 3), (3, 74, 1), (4, 72, 2), (6, 71, 1), (7, 67, 1), (8, 74, 3), (11, 71, 1), (12, 69, 4), (16, 71, 2), (18, 76, 2), (20, 72, 3), (23, 71, 1), (24, 66, 2), (26, 69, 2), (28, 64, 4)]
    for bar in range(17):
        c = C[bar % 8]; b = bar * 4; s.put(b, felt(c[0] - 12, 4.2, .4), -.2, .5); [s.put(b + 1 + i, felt(c[(i + 1) % 3] + 12 * (i > 1), 3.2, .26 + .05 * R.random()), .1, .5) for i in range(3)]; s.put(b, pad([c[0] - 12, c[2], c[1] + 12], 4.8 * s.b, .1, 600), 0, .6)
    for rep, o, v in ((0, 0, .0), (1, -12, .42)): [s.put(rep * 32 + b, bow(n + o, d * s.b + .3, v, 1300) if rep else felt(n, 3.4, .38), .15, .6) for b, n, d in M]
    s.out('sad', 3.8, 3200, .6, 5)
def road():   # дорога днём
    s = Song(84, 80); C = [[45, 57, 60, 64], [41, 57, 60, 65], [48, 55, 60, 64], [43, 55, 59, 62], [45, 57, 60, 64], [50, 57, 62, 65], [41, 57, 60, 65], [40, 56, 59, 64]]; P = [0, 2, 3, 2, 1, 2, 3, 2]; M = [(0, 76, 1.5), (1.5, 74, .5), (2, 72, 2), (4, 69, 3), (8, 72, 1), (9, 74, 1), (10, 76, 2), (12, 71, 3), (16, 72, 1.5), (17.5, 71, .5), (18, 69, 2), (20, 65, 1), (21, 69, 1), (22, 74, 2), (24, 72, 2), (26, 69, 2), (28, 68, 4)]
    for bar in range(27):
        c = C[bar % 8]; b = bar * 4; [s.put(b + i * .5, pluck(c[P[i]], 2.4, (.46 if i % 4 == 0 else .3) * R.uniform(.85, 1.1), .4), -.25, .22) for i in range(8)]; s.put(b, pad([c[0], c[1], c[3]], 5 * s.b, .09 + .05 * (8 <= bar < 24), 800), 0, .5)
        if bar > 7 and bar < 25: [s.put(b + i, kick(.24) if i % 2 == 0 else hat(.4, .03), 0, .15) for i in range(4)]; [s.put(b + i * .5 + .25, hat(.16), .4, .1) for i in range(8)]; s.put(b, bass(c[0], 1.8, .3), 0, .05); s.put(b + 2.5, bass(c[0], .8, .22), 0, .05)
    [s.put(16 + b, pluck(n, 2.8, .4, .8, .998), .35, .5) for b, n, d in M]; [s.put(64 + b, bow(n, d * s.b + .2, .24, 1900), .3, .55) for b, n, d in M]; s.out('road', 2.4, 4800, .8, 4)
def home():   # свой посёлок: тёплая, с губной гармошкой
    s = Song(96, 70); C = [[43, 55, 59, 62, 67], [50, 57, 62, 66, 69], [52, 55, 59, 64, 67], [48, 55, 60, 64, 67]]; M = [(0, 71, 1), (1, 74, 1), (2, 79, 2), (4, 78, 1), (5, 76, 1), (6, 74, 2), (8, 76, 1.5), (9.5, 74, .5), (10, 71, 2), (12, 72, 1), (13, 74, 1), (14, 71, 2), (16, 67, 1), (17, 71, 1), (18, 74, 2), (20, 76, 1), (21, 74, 1), (22, 69, 2), (24, 71, 1), (25, 72, 1), (26, 71, 1), (27, 69, 1), (28, 67, 4)]
    harp = lambda n, d: (lambda t: norm(bp(np.sign(np.sin(glide(hz(n) * (1 + .007 * np.sin(PI2 * 5.6 * t)), d))) + .4 * np.sin(PI2 * hz(n) * t), 400, 3400)) * np.interp(t, [0, .06, d * .8, d], [0, 1, .8, 0]))(T(d))
    for bar in range(28):
        c = C[bar % 4]; b = bar * 4; s.put(b, pluck(c[0], 2.2, .44, .35), -.1, .15)
        for i, up in ((1, 0), (1.5, 1), (2, 0), (2.5, 1), (3, 0), (3.5, 1)): [s.put(b + i + k * (.02 if not up else .015), pluck(n, 1.2, .17 if i % 1 else .24, .5), -.3, .2, .003) for k, n in enumerate(c[1:] if not up else c[:1:-1])]
        s.put(b + 2, pluck(c[0] + (7 if bar % 2 else 0), 1.6, .32, .3), -.1, .15); s.put(b, pad(c[1:4], 4.6 * s.b, .07, 1000), 0, .5)
        if bar > 3: [s.put(b + i, thump(120, .12, .03) * .3, 0, .1) for i in (0, 2)]; [s.put(b + i, hat(.22, .03), .3, .1) for i in (1, 3)]
    for st in (16, 72): [s.put(st + b, harp(n, d * s.b * .95) * .2, .25, .45) for b, n, d in M]
    [s.put(48 + b, pluck(n + 12, 2, .24, .6), .4, .4) for b, n, d in M[:15]]; s.out('home', 1.8, 5200, .5, 4)
def night():   # ночь и лес
    s = Song(50, 84); t = T(84); d = sum(np.sin(PI2 * hz(n) * t + k) * (.6 + .4 * np.sin(PI2 * t / (13 + 5 * k))) for k, n in enumerate((26, 38, 45, 50.12))); s.put(0, norm(d) * .22, 0, .3); s.put(0, bp(noise(84), 180, 520) * (.5 + .5 * np.sin(PI2 * t / 21)) * .12, .3, .3)
    for i, (n, o) in enumerate(((62, 0), (65, 0), (57, 0), (61, -12), (62, 0), (68, 0), (69, -12), (58, 0), (62, 12), (65, 0), (57, -12), (56, 0))): s.put(2 + i * 5.6, felt(n + o, 5, .42), R.uniform(-.5, .5), .9); (i % 3 == 1) and s.put(4.4 + i * 5.6, felt(n + o + 1, 5, .25), .5, 1)
    for i in range(6): x = choir([50, 53 + i % 2, 57], 6, .13); s.put(6 + i * 11, x[::-1] if i % 2 else x, 0, 1); s.put(11 + i * 11.3, bow(38 + (i % 3), 5.5, .2, 500, .002), -.2, .7)
    for i in range(9): s.put(3 + i * 7.4 + R.random() * 2, metal(R.uniform(240, 700), 1.6, .12, 5, 200), R.uniform(-.8, .8), 1.2)
    s.out('night', 4.5, 2600, 3, 6, .1)
def city():   # пустой город: тиканье, гул, тритон
    s = Song(92, 74); C = [38, 38, 41, 37]
    for bar in range(28):
        b = bar * 4; r = C[bar // 2 % 4]; [s.put(b + i * .5, bass(r, .28, .3 * (1 if i % 4 == 0 else .55), 380 + 300 * np.sin(bar * .45) ** 2, 2), 0, .12, .002) for i in range(8)]; [s.put(b + i, hat(.24 if i % 2 else .12, .012), .5 - i * .3, .3, .002) for i in range(4)]
        if bar % 2 == 0: s.put(b, pad([r + 12, r + 18, r + 24], 9 * s.b, .12, 700), 0, .7)
        if bar % 4 == 2: s.put(b + 2.5, metal(R.uniform(300, 900), 1.4, .3, 5, 160), R.uniform(-.7, .7), 1.2); s.put(b, taiko(46, .4), 0, .8)
        if bar > 7 and bar % 4 < 2: [s.put(b + i, felt(r + n, 3, .28), .3, .8) for i, n in ((0, 36), (1.5, 42), (3, 41 if bar % 4 else 37))]
        if bar > 15 and bar % 4 == 0: s.put(b, bow(r + 24, 8 * s.b, .2, 1100), -.3, .7)
    s.out('city', 3.2, 3200, 1.2, 4, .11)
def fight():   # бой
    s = Song(138, 62); C = [38, 38, 34, 36, 38, 38, 41, 33]
    for bar in range(35):
        b = bar * 4; r = C[bar % 8]; big = bar >= 8; [s.put(b + i * .25, bass(r + (12 if i in (3, 6, 11, 14) else 0), .2, .34 * (1 if i % 4 == 0 else .7), 900, 3), 0, .04, .001) for i in range(16)]
        [s.put(b + i, kick(.75), 0, .05, .001) for i in ((0, 1.5, 2, 3.25) if big else (0, 2))]; [s.put(b + i, snare(.5), .05, .2, .002) for i in ((1, 3) if big else (3,))]; [s.put(b + i * .5, hat(.35 if i % 2 else .2), .35, .1, .002) for i in range(8)]
        [s.put(b + i, taiko(R.choice([62, 74, 88]), .42), R.uniform(-.6, .6), .4, .002) for i in ((0, .75, 1.5, 2.5, 3.5) if bar % 4 == 3 else (0, 2.75))]
        if big: [s.put(b + i, bow(n + r, .3, .2, 2600, 0), -.3 + .3 * k, .3, .002) for i in ((0, .75, 1.5) if bar % 2 == 0 else (0, .75, 1.5, 2.5, 3)) for k, n in enumerate((24, 27 if r not in (34, 36, 41) else 28, 31))]
        if bar >= 16 and bar % 2 == 0: s.put(b, choir([r + 24, r + 31], 8 * s.b, .22), 0, .6)
    s.out('fight', 1.6, 5200, .15, 2.5, .17)
def boss():   # главари и орда
    s = Song(98, 64); Q = [(0, 28), (.75, 28), (1.5, 29), (2, 28), (2.75, 34), (3.5, 33)]; Z = [(0, 28), (.75, 28), (1.5, 31), (2, 33), (3, 29)]
    for bar in range(25):
        b = bar * 4; L = Z if bar % 4 == 3 else Q; [s.put(b + i, riff(n + 12, .7, .42), -.25, .1, .002) for i, n in L]; [s.put(b + i, riff(n + 12, .7, .42), .25, .1, .004) for i, n in L]; [s.put(b + i, bass(n, .5, .4, 500, 3), 0, .03, .001) for i, n in L]
        [s.put(b + i, kick(.8), 0, .05, .001) for i in (0, .75, 2, 2.75)]; s.put(b + 1, snare(.7), 0, .35); s.put(b + 3, snare(.7), 0, .35); [s.put(b + i, hat(.3, .05), .4, .1) for i in range(4)]; s.put(b, taiko(48, .6), 0, .5)
        if bar % 4 == 0 and bar > 3: s.put(b, choir([52, 53 if bar % 8 else 59, 64], 15 * s.b, .3), 0, .8); s.put(b, metal(410, 2, .5, 5, 260), .5, .7)
        if bar % 8 > 5: [s.put(b + i * .5, bow(76 + [0, 1, 0, -2, 0, 1, 3, 1][i], .3, .2, 3000, 0), .2, .4) for i in range(8)]
    s.out('boss', 2, 4600, .15, 3, .17)
SONGS = dict(title=title, sad=sad, road=road, home=home, night=night, city=city, fight=fight, boss=boss)
def run(k): global R; R = np.random.default_rng(abs(hash(k)) % 1 + sum(map(ord, k))); (sfx if k == 'sfx' else SONGS[k])()
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with ProcessPoolExecutor(4) as p: list(p.map(run, sys.argv[1:] or ['sfx', *SONGS]))

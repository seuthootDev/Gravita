"""Ending credits music made for this game. Usage: make_credits.py OUT_DIR  (writes credits_rise.wav; OGG as in make_music.py)
Starts like the stage music (muffled, sparse keys) and grows to a full orchestra. Timed to scenes/ui/Credits.gd:
the card "To you, ..." appears at 181.5 s (bar 40 = climax), "And now, home." at 203.5 s (bar 45 = last C major chord), white at 212.5 s."""
import os
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

OUT = sys.argv[1]
SR = 44100
BAR = 4.5
BEAT = BAR / 4
END = 222.0
N = int(SR * END)
rng = np.random.default_rng(2026)
NAMES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def hz(p):
    return 440 * 2 ** ((NAMES[p[0]] + 12 * (int(p[1]) - 4) - 9) / 12)


AM, FM, CM, GM, DM, EM = (("A2", "A3 C4 E4"), ("F2", "A3 C4 F4"), ("C3", "G3 C4 E4"), ("G2", "G3 B3 D4"), ("D3", "A3 D4 F4"), ("E2", "G3 B3 E4"))
CH = [AM, FM, CM, GM, AM, FM, DM, GM] * 4 + [FM, GM, AM, EM, FM, GM, AM, GM] + [CM, GM, AM, FM, GM, CM, CM]
# tunes: one string per bar, each note = beat + name
T1 = ["0E5 2C5", "1D5 2C5", "0G5 2E5", "1D5", "0C5 2E5", "0F5 3E5", "0D5 2C5", "0B4"]
T3 = ["0E5 2C5 3D5", "0F5 2E5 3D5", "0G5 2E5 3G5", "0D5 2B4", "0E5 2G5 3A5", "0A5 2G5 3F5", "0F5 2E5 3D5", "0D5 2G5"]
T5 = ["0A5 2G5 3F5", "0G5 2F5 3D5", "0E5 2A5 3B5", "0B5 2G5", "0A5 2C6 3A5", "0B5 2D6 3B5", "0C6 2B5 3A5", "0B5 2D6"]
T6 = ["0E6 2C6 3D6", "0D6 2B5 3G5", "0C6 2E6 3C6", "0A5 1C6 2F6", "0D6 2G5 3B5", "0C6", ""]


def tune(bars, start):  # -> (time, Hz, seconds)
    ev = [((start + i) * BAR + float(x[0]) * BEAT, x[1:]) for i, b in enumerate(bars) for x in b.split()]
    ends = [t for t, _ in ev[1:]] + [(start + len(bars)) * BAR]
    return [(t, hz(p), e - t) for (t, p), e in zip(ev, ends)]


GRID = np.arange(4097) / 4096


def table(parts, tilt):  # one band-limited cycle: harmonics 1..parts at 1/k^tilt
    y = sum(np.sin(2 * np.pi * k * GRID) / k ** tilt for k in range(1, parts + 1))
    return y / np.abs(y).max()


def put(buf, at, x):
    i = int(at * SR)
    k = min(len(x), len(buf) - i)
    if k > 0:
        buf[i:i + k] += x[:k]


def lp(x, f):
    return sosfilt(butter(2, f, "low", fs=SR, output="sos"), x)


def hp(x, f):
    return sosfilt(butter(2, f, "high", fs=SR, output="sos"), x)


def ramp(points):  # (bar, value) pairs
    return np.interp(np.arange(N) / SR, [p[0] * BAR for p in points], [p[1] for p in points])


def bowed(buf, at, f, d, amp, tab, voices=4, attack=.5, rel=.9, spread=.0035):  # strings, brass, choir
    n = int(SR * (d + rel))
    t = np.arange(n) / SR
    e = np.minimum(1, t / attack) ** 1.3 * np.where(t > d, np.exp(-(t - d) * 4 / rel), 1) * np.minimum(1, (n - np.arange(n)) / (.05 * SR))
    for v in range(voices):
        fv = f * (1 + spread * (v - (voices - 1) / 2) / max(1, voices - 1) * 2)
        rate = 4.7 + .35 * v
        ph = fv * t + rng.random() + f * .0025 / (2 * np.pi * rate) * np.sin(2 * np.pi * rate * t + v) * np.minimum(1, t / 1.2)
        put(buf[v % 2], at + rng.uniform(0, .015), amp / voices * 1.6 * e * np.interp(ph % 1, GRID, tab))


def key(buf, at, f, d, amp, pan=0.0):  # same soft electric piano as the stage and menu music
    n = int(SR * d * 1.3)
    t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * r / d) for k, a, r in ((1, 1, 3.2), (2, .22, 5), (3, .06, 8), (4, .03, 12)))
    x *= amp * np.minimum(1, t / .012) * np.minimum(1, (n - np.arange(n)) / (.05 * SR))
    put(buf[0], at, x * (1 - pan) ** .5)
    put(buf[1], at, x * (1 + pan) ** .5)


def drum(buf, at, amp, f=62.0):  # timpani / big drum
    t = np.arange(int(SR * 2.2)) / SR
    x = np.sin(2 * np.pi * (f * t + .025 * f * (1 - np.exp(-14 * t)))) * np.exp(-2.6 * t) + .4 * np.sin(2 * np.pi * f * 1.5 * t) * np.exp(-4 * t)
    x += .35 * lp(rng.standard_normal(len(t)), 900) * np.exp(-28 * t)
    x *= np.minimum(1, (len(t) - np.arange(len(t))) / (.1 * SR))
    for c in buf:
        put(c, at, amp * x)


def cymbal(buf, at, amp, swell):  # swell = seconds of rise before `at`
    for c in buf:
        m = int(SR * swell)
        n = m + int(SR * 5)
        e = np.concatenate([(np.arange(m) / max(1, m)) ** 3, np.exp(-np.arange(n - m) / SR * 1.1)])
        put(c, at - swell, amp * hp(lp(rng.standard_normal(n), 9000), 2500) * e)


def hall(b, sec, bright, seed):
    r = np.random.default_rng(seed)
    n = int(SR * sec * 1.5)
    out = []
    for c in b:
        ir = lp(r.standard_normal(n), bright) * np.exp(-np.arange(n) / SR * 6.9 / sec) * np.minimum(1, np.arange(n) / (.03 * SR))
        out.append(fftconvolve(c, ir / np.sqrt(np.sum(ir ** 2)))[:N])
    return np.array(out)


def opening(b, points):  # muffled -> open: cross-fade between low-passed copies
    cuts = [700, 1500, 3200, 7000, 14000]
    pos = np.interp(np.log(ramp(points)), np.log(cuts), np.arange(5))
    return sum(np.array([lp(c, f) for c in b]) * np.clip(1 - np.abs(pos - k), 0, 1) for k, f in enumerate(cuts))


STR, WARM, BRASS, CHOIR = table(24, .95), table(8, 1.5), table(12, .95), table(5, 1.1)
keys, low, strs, high, brass, choir, perc, cym = (np.zeros((2, N)) for _ in range(8))

for i, (root, tri) in enumerate(CH[:46]):
    at = i * BAR
    last = i == 45
    ch = [hz(p) for p in tri.split()]
    r = hz(root)
    if i < 8:  # like the stage music: a chord every other bar, one note between
        for f in (ch if i % 2 == 0 else ch[1:2]):
            key(keys, at + (0 if i % 2 == 0 else 2 * BEAT), f, 5, .09 if i % 2 == 0 else .06)
    elif not last:  # broken chords, twice as fast from bar 24
        step = .5 if i < 24 else .25
        pat = [ch[0], ch[1], ch[2], ch[1]] if i < 24 else [ch[0], ch[1], ch[2], 2 * ch[0], 2 * ch[1], 2 * ch[0], ch[2], ch[1]]
        for k in range(int(4 / step)):
            key(keys, at + k * step * BEAT, pat[k % len(pat)], 2.4, .075 * (1.15 if k % 4 == 0 else .9), .5 * np.sin(k * 1.9))
    else:
        for f in ch:
            key(keys, at, 2 * f, 6, .08)
    d = 2 * BAR if last else BAR
    if i >= 14:
        bowed(low, at, r, d, .30, WARM, 3, .7)
    if i >= 32:
        bowed(low, at, r / 2 if r > 80 else r, d, .30, WARM, 2, .4)
    if i >= 16:
        for f in ch:
            bowed(strs, at, f, d, .15, STR, 4, .9 if i < 32 else .35)
    if i >= 28:
        for f in ch:
            bowed(strs, at, 2 * f, d, .08, STR, 4, .6)
            bowed(choir, at, f if i < 40 else 2 * f, d, .13, CHOIR, 5, .8, 1.2, .008)
    if i >= 34:
        for f in [r * 2] + ch:
            bowed(brass, at, f, d, .12, BRASS, 3, .16, .6, .002)

for t, f, d in tune(T1, 8):
    key(keys, t, f, max(3.6, d), .16)
for t, f, d in tune(T1, 16):
    key(keys, t, f, max(3.6, d), .15)
    bowed(high, t, f / 2, d, .13, STR, 3, .35)
for t, f, d in tune(T3, 24):
    bowed(high, t, f, d, .17, STR, 5, .22)
    key(keys, t, f, 3, .10)
for t, f, d in tune(T5, 32):
    bowed(high, t, f, d, .20, STR, 6, .16)
    bowed(high, t, f / 2, d, .13, STR, 4, .18)
    if t >= 36 * BAR:
        bowed(brass, t, f / 2, d, .20, BRASS, 3, .10, .4, .002)
for t, f, d in tune(T6, 40):
    bowed(high, t, f, d, .24, STR, 6, .10)
    bowed(high, t, f / 2, d, .16, STR, 5, .12)
    bowed(brass, t, f / 2, d, .30, BRASS, 4, .07, .5, .002)
    bowed(choir, t, f / 2, d, .16, CHOIR, 5, .3, 1.0, .008)

DRUM_HZ = {"A": 55.0, "E": 82.4, "C": 65.4, "G": 49.0, "F": 65.4, "D": 73.4}
for i in range(24, 46):  # far pulses -> every beat -> rolls into the big arrivals
    for b in ((0,) if i < 32 or i == 45 else (0, 2) if i < 36 else (0, 1.5, 2, 3)):
        drum(perc, i * BAR + b * BEAT, (.28 if i < 32 else .5 if i < 40 else .8) * (1 if b == 0 else .6), DRUM_HZ[CH[i][0][0]])
for target, length in ((32, 3.0), (36, 3.0), (40, 6.0), (45, 4.0)):
    for k in range(int(length / .09)):
        u = k * .09 / length
        drum(perc, target * BAR - length + k * .09, .05 + .30 * u ** 2 * (1.5 if target >= 40 else .7), 55)
    cymbal(cym, target * BAR, .10 if target < 40 else .22, length)
cymbal(cym, 42 * BAR, .14, 1.5)

keys = opening(keys, ((0, 700), (8, 900), (16, 2200), (24, 5000), (47, 7000)))
strs = opening(strs, ((0, 700), (16, 800), (28, 2400), (40, 7000)))
high = opening(high, ((0, 900), (16, 1300), (28, 3600), (40, 10000)))
brass = opening(brass, ((0, 700), (34, 800), (40, 3800), (47, 4200)))
choir = np.array([lp(c, 3500) for c in choir])
mix = keys * ramp(((0, 1), (32, 1), (40, .8))) + low * ramp(((14, .5), (24, .7), (32, .5), (40, .55))) + strs * ramp(((16, .35), (24, .8), (40, 1.2))) + high
mix += brass * ramp(((34, .4), (40, 1.15))) + choir * 1.3 + perc * .42 + cym * 1.4
wet = keys + strs + high + brass * .8 + choir + perc * .2 + cym * .7
mix = mix * .75 + hall(wet, 4.2, 5000, 7) * .42
mix = np.array([hp(c, 28) for c in mix]) * 10 ** (ramp(((0, 3.5), (8, 0), (12, -1), (16, -2), (20, -2.3), (24, -2), (28, -1), (32, -1), (39, 0), (40, 3), (45, 3.5), (47, 3.5))) / 20)
mix += np.array([hp(c, 1400) for c in mix]) * ramp(((16, 0), (32, .7), (40, 1.6)))  # brilliance grows with the size
mix = np.tanh(mix / np.percentile(np.abs(mix), 99.7) * .8)  # gentle limiter for the full part
t = np.arange(N) / SR
mix *= np.minimum(1, t / 2.0) * np.clip((END - t) / 8, 0, 1) ** 1.2
mix *= 10 ** (-1.5 / 20) / np.abs(mix).max()
wavfile.write(os.path.join(OUT, "credits_rise.wav"), SR, (mix.T * 32767).astype(np.int16))

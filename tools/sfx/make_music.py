"""Background music made for this game: menu_quiet (menus) and stage_quiet (stages 1-149). Usage: make_music.py OUT_DIR
Writes WAV; the game uses OGG: ffmpeg -i X.wav -c:a libvorbis -q:a 5 X.ogg
Everything is built on a circular buffer (tails wrap round), so the end runs into the start without a seam."""
import os
import sys
import numpy as np
from scipy.io import wavfile

OUT = sys.argv[1]
SR = 44100
D = 144.0
N = int(SR * D)
BAR = D / 32  # 32 bars of 4.5 s (4 slow beats), four 8-bar phrases
A, B_, C, D_, E_, F, G = 220.0, 246.94, 261.63, 293.66, 329.63, 349.23, 392.0
BARS = [(A / 2, (A, C, E_)), (F / 2, (A, C, F)), (C / 2, (G / 2, C, E_)), (G / 2, (B_, D_, G)),
        (A / 2, (A, C, E_)), (F / 2, (A, C, F)), (D_ / 2, (A, D_, F)), (G / 2, (B_, D_, G))]
TUNE = [[(0, 2 * E_), (2, 2 * C)], [(1, 2 * D_), (2, 2 * C)], [(0, 2 * G), (2, 2 * E_)], [(1, 2 * D_)],
        [(0, 2 * C), (2, 2 * E_)], [(0, 2 * F), (3, 2 * E_)], [(0, 2 * D_), (2, 2 * C)], [(0, 2 * B_)]]


def space(x, seed, sec, bright):  # long circular reverb
    r = np.random.default_rng(seed)
    n = int(SR * sec * 1.6)
    ir = np.zeros(N)
    ir[:n] = r.standard_normal(n) * np.exp(-np.arange(n) / SR * 6.9 / sec) * np.minimum(1, np.arange(n) / (0.12 * SR))
    F = np.fft.rfft(ir) / (1 + (np.fft.rfftfreq(N, 1 / SR) / bright) ** 2)
    y = np.fft.irfft(np.fft.rfft(x) * F, N)
    return y / (np.sqrt(np.sum(ir ** 2)) + 1e-9)


def muffle(x, fc):  # as heard through a helmet / under water: steep low-pass, no phase shift, periodic
    f = np.fft.rfftfreq(N, 1 / SR)
    return np.fft.irfft(np.fft.rfft(x) / (1 + (f / fc) ** 6), N)


def keys(events):  # soft electric-piano notes: (time, Hz, seconds, level)
    out = np.zeros(N)
    for at, f, d, amp in events:
        n = int(SR * d * 1.3); t = np.arange(n) / SR
        x = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * r / d) for k, a, r in ((1, 1, 3.2), (2, .22, 5), (3, .06, 8), (4, .03, 12)))
        np.add.at(out, (int(at * SR) + np.arange(n)) % N, amp * x * np.minimum(1, t / .012) * np.minimum(1, (n - np.arange(n)) / (.05 * SR)))
    return out


def song(back):  # phrases 1, 2 and 4 carry the tune, phrase 3 rests on the accompaniment
    beat = BAR / 4
    r = np.random.default_rng(81)
    acc = keys([(i * BAR + b * beat + r.uniform(0, .012), f, d, v) for i in range(32) for b, f, d, v in back(*BARS[i % 8])])
    tune = keys([(i * BAR + b * beat, f, 3.6, .2) for i in range(32) if i // 8 != 2 for b, f in TUNE[i % 8]])
    return [muffle(p * acc + q * tune + .3 * space(acc * .6 + tune, k, 3, 2200), 2600) for k, p, q in ((82, .9, .75), (83, .7, .9))]


def menu_quiet():  # plain soft chords, twice a bar
    return song(lambda root, ch: [(0, root, 3, .12)] + [(0, f, 3, .065) for f in ch] + [(2, f, 2.4, .045) for f in ch])


def stage_quiet():  # no bed at all: muffled soft chords every other bar, their echo is the room
    beat = BAR / 4
    ev = [(i * BAR, f, 5, .09) for i in range(0, 32, 2) for f in BARS[i % 8][1]]
    ev += [(i * BAR + 2 * beat, BARS[i % 8][1][1], 4, .06) for i in range(1, 32, 2)]
    acc = keys(ev)
    tune = keys([(a, f, 5, .15) for a, f in ((9, 659.3), (11.3, 523.3), (27, 587.3), (45, 659.3), (47.3, 784), (63, 493.9), (81, 523.3), (99, 659.3), (101.3, 587.3), (117, 523.3), (135, 493.9))])
    return [muffle(.7 * acc + .7 * space(acc, k, 5, 900), 800) + muffle(.6 * tune + .5 * space(tune, k, 6, 1600), 1600) for k in (95, 96)]


for fn in (menu_quiet, stage_quiet):
    x = np.stack(fn(), 1)
    x = x / np.max(np.abs(x)) * 10 ** (-6 / 20)
    wavfile.write(os.path.join(OUT, fn.__name__ + ".wav"), SR, (x * 32767).astype(np.int16))

"""Black hole SFX drafts (Stage 150): swallow one-shots, sudden expansion, low hum loop. Usage: make_blackhole.py OUT_DIR"""
import os
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

OUT = sys.argv[1]
SR = 44100
rng = np.random.default_rng(150)


def tt(d): return np.arange(int(SR * d)) / SR
def noise(n): return rng.standard_normal(n)
def flt(x, f, kind): return sosfilt(butter(2, f, kind, fs=SR, output="sos"), x)
def tone(f): return np.sin(2 * np.pi * np.cumsum(f) / SR)


def swept(x, fc, q=1.2):
    """State-variable band-pass whose centre follows fc (Hz per sample)."""
    lo = ba = 0.0
    out = np.empty_like(x)
    g = 2 * np.sin(np.pi * np.clip(fc, 20, SR / 7) / SR)
    for i in range(len(x)):
        lo += g[i] * ba
        ba += g[i] * (x[i] - lo - ba / q)
        out[i] = ba
    return out


def thump(d, f0, f1, decay):
    t = tt(d)
    return tone(f1 + (f0 - f1) * np.exp(-t * 18)) * np.exp(-t * decay)


def mix(d, *parts):
    y = np.zeros(int(SR * d))
    for x, at in parts:
        i = int(SR * at)
        k = min(len(x), len(y) - i)
        y[i:i + k] += x[:k]
    return y


def tail(x, d=0.9, wet=0.3):
    n = int(SR * d)
    ir = flt(noise(n), 1800, "low") * np.exp(-np.arange(n) / SR * 5)
    ir /= np.sqrt(np.sum(ir ** 2))
    return x + wet * np.convolve(x, ir)[:len(x)]


def swallow_a():  # whoosh falling in, soft low thump at the end
    t = tt(0.55); u = t / 0.55
    w = swept(noise(len(t)), 1800 * (0.08 ** u)) * u ** 1.5 * np.minimum(1, (1 - u) * 14)
    return tail(mix(1.3, (0.5 * w, 0), (1.1 * thump(0.6, 110, 42, 7), 0.48)))


def swallow_b():  # stretched tone bending down (gulp)
    t = tt(0.6); u = t / 0.6
    f = 420 * (0.11 ** (u ** 1.6))
    s = (tone(f) + 0.35 * tone(f * 1.5)) * np.sin(np.pi * u) ** 0.7
    w = flt(noise(len(t)), 700, "low") * u ** 2 * np.minimum(1, (1 - u) * 14)
    return tail(mix(1.3, (0.7 * s + 0.8 * w, 0), (0.9 * thump(0.5, 80, 38, 8), 0.52)))


def surge_a():  # short inhale, deep boom, rumble that grows with the 1.5 s expansion
    t = tt(0.45); u = t / 0.45
    inh = swept(noise(len(t)), 200 * (9 ** u)) * u ** 2.5
    r = tt(2.6)
    rum = flt(noise(len(r)), 160, "low") * np.minimum(1, r / 0.08) * np.exp(-np.maximum(0, r - 1.2) * 2.2)
    sub = tone(34 + 34 * np.exp(-r * 2.2)) * np.exp(-r * 1.1)
    return tail(mix(3.4, (0.35 * inh, 0), (1.1 * thump(1.2, 150, 34, 3), 0.45), (3.0 * rum, 0.45), (0.8 * sub, 0.45)), 1.4, 0.35)


def surge_b():  # rising detuned chord torn open, then boom
    t = tt(1.3); u = t / 1.3
    c = sum(tone(b * (1 + 0.9 * u ** 2)) for b in (55, 55.7, 82.4, 110.6, 165.3))
    c = flt(np.tanh(c * 0.9), 1400, "low") * u ** 1.4 * np.minimum(1, (1 - u) * 20)
    r = tt(1.9)
    rum = flt(noise(len(r)), 130, "low") * np.exp(-r * 1.8)
    return tail(mix(3.4, (0.45 * c, 0), (1.3 * thump(1.6, 130, 32, 2.4), 1.27), (2.6 * rum, 1.27)), 1.4, 0.35)


def hum_loop():  # low hum near the collapsing hole; all rates fit 4 s exactly, noise is cross-faded
    d, xf = 4.0, 0.5
    t = tt(d)
    x = (np.sin(2 * np.pi * 41 * t) + 0.6 * np.sin(2 * np.pi * 61.5 * t)) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.5 * t))
    n = flt(noise(int(SR * (d + xf))), 180, "low")
    k = int(SR * xf); a = np.linspace(0, np.pi / 2, k)
    n[:k] = n[:k] * np.sin(a) + n[-k:] * np.cos(a)
    return x * 0.5 + 1.2 * n[:len(t)]


def audible(x, loop):
    """Small speakers drop everything under ~100 Hz: add overtones of the low part and trim the sub."""
    x = x / np.max(np.abs(x))
    n = len(x)
    if loop:  # filter a second round so the seam stays continuous
        x = np.concatenate([x, x])
    over = flt(np.tanh(6 * x) - 0.6 * np.abs(np.tanh(4 * x)), [110, 1500], "band")
    return (flt(x, 55, "high") + 1.1 * over)[-n:]


for name, fn in dict(swallow_a=swallow_a, swallow_b=swallow_b, surge_a=surge_a, surge_b=surge_b, hum_loop=hum_loop).items():
    x = audible(fn(), name.endswith("_loop"))
    if not name.endswith("_loop"):
        k = int(SR * 0.08)
        x[-k:] *= np.linspace(1, 0, k)
    x = x / np.max(np.abs(x)) * 10 ** (-3 / 20)
    wavfile.write(os.path.join(OUT, name + ".wav"), SR, (x * 32767).astype(np.int16))
    sp = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR)
    print(name, "%.2fs rms %.1f dB, energy above 100 Hz %.0f%%, seam %.3f" % (len(x) / SR, 20 * np.log10(np.sqrt(np.mean(x ** 2))), 100 * sp[f > 100].sum() / sp.sum(), abs(x[0] - x[-1])))

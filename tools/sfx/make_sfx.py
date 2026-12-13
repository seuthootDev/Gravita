"""Gravita SFX drafts: procedural synthesis -> 16-bit 44.1k WAV + listening page.
usage: python make_sfx.py <out_dir>"""
import sys, os, html
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

SR = 44100
rng = np.random.default_rng(7)
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)


def t_(d):
    return np.arange(int(SR * d)) / SR


def env_adsr(n, a=0.01, d=0.1, s=0.6, r=0.2):
    A, D, R = int(a * SR), int(d * SR), int(r * SR)
    S = max(0, n - A - D - R)
    e = np.concatenate([np.linspace(0, 1, A, endpoint=False), np.linspace(1, s, D, endpoint=False),
                        np.full(S, s), np.linspace(s, 0, R)])
    return np.pad(e, (0, max(0, n - len(e))))[:n]


def exp_env(n, tau):
    return np.exp(-np.arange(n) / SR / tau)


def sweep_phase(f0, f1, n, curve="exp"):
    if curve == "exp":
        f = f0 * (f1 / f0) ** np.linspace(0, 1, n)
    else:
        f = np.linspace(f0, f1, n)
    return 2 * np.pi * np.cumsum(f) / SR, f


def noise(n):
    return rng.standard_normal(n)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def lp(x, fc, order=2):
    return sosfilt(butter(order, fc, "lowpass", fs=SR, output="sos"), x)


def hp(x, fc, order=2):
    return sosfilt(butter(order, fc, "highpass", fs=SR, output="sos"), x)


def sweep_bp(x, f0, f1, q=4.0, blocks=200):
    """time-varying band-pass by block crossfade"""
    n = len(x)
    out = np.zeros(n)
    edges = np.linspace(0, n, blocks + 1).astype(int)
    fs = f0 * (f1 / f0) ** np.linspace(0, 1, blocks)
    for i in range(blocks):
        a, b = edges[i], edges[i + 1]
        lo = max(20, fs[i] / (1 + 1 / q)); hi = min(SR / 2 - 100, fs[i] * (1 + 1 / q))
        seg = bp(x[max(0, a - 2048):b], lo, hi)[-(b - a):]
        out[a:b] = seg
    return out


def reverb(x, dur=1.2, mix=0.25, bright=4000):
    n = int(SR * dur)
    ir = lp(noise(n), bright) * exp_env(n, dur / 6)
    ir /= np.sqrt(np.sum(ir ** 2))
    wet = np.pad(fftconvolve(x, ir), (0, 1))[: len(x) + n]
    dry = np.pad(x, (0, n))
    return (1 - mix) * dry + mix * wet


def bell(freq, d, tau=0.6, ratio=3.5, idx=2.0):
    t = t_(d)
    m = idx * exp_env(len(t), tau * 0.5) * np.sin(2 * np.pi * freq * ratio * t)
    return np.sin(2 * np.pi * freq * t + m) * exp_env(len(t), tau)


def place(buf, x, at):
    i = int(at * SR)
    if i + len(x) > len(buf):
        buf = np.pad(buf, (0, i + len(x) - len(buf)))
    buf[i:i + len(x)] += x
    return buf


def fade(x, ms=8):
    k = int(SR * ms / 1000)
    x = x.copy()
    x[:k] *= np.linspace(0, 1, k)
    x[-k:] *= np.linspace(1, 0, k)
    return x


def save(name, x, peak_db=-1.0):
    x = np.asarray(x, float)
    x = x / (np.max(np.abs(x)) + 1e-9) * 10 ** (peak_db / 20)
    x = fade(x, 4)
    wavfile.write(os.path.join(OUT, name + ".wav"), SR, (x * 32767).astype(np.int16))


SOUNDS = []


def sound(name, title, desc):
    def deco(fn):
        SOUNDS.append((name, title, desc, fn))
        return fn
    return deco


# ---------- 출발 ----------
@sound("launch_a", "출발 A — 상승 스윕", "낮은 음이 위로 미끄러지며 바람 소리가 따라붙는 출발")
def launch_a():
    n = int(SR * 0.9)
    ph, f = sweep_phase(110, 520, n)
    tone = (np.sin(ph) + 0.35 * np.sin(2 * ph)) * env_adsr(n, 0.02, 0.2, 0.7, 0.45)
    air = sweep_bp(noise(n), 400, 3000, q=3) * env_adsr(n, 0.08, 0.2, 0.6, 0.4)
    return reverb(0.6 * tone + 0.9 * air, 1.0, 0.2)


@sound("launch_b", "출발 B — 묵직한 점화", "'쿵' 하는 저음 점화 후 부드러운 분사가 멀어짐")
def launch_b():
    n = int(SR * 1.1)
    t = t_(1.1)
    thump_ph, _ = sweep_phase(140, 45, int(SR * 0.35))
    thump = np.sin(thump_ph) * exp_env(len(thump_ph), 0.09)
    jet = lp(noise(n), 1800) * env_adsr(n, 0.03, 0.15, 0.5, 0.7)
    jet *= 1 + 0.15 * np.sin(2 * np.pi * 23 * t)
    x = 0.8 * jet
    x[: len(thump)] += 1.6 * thump
    return reverb(x, 1.2, 0.18)


# ---------- 추진(반복) ----------
@sound("thrust_loop_a", "추진 A (반복) — 낮은 엔진음", "Space를 누르는 동안 이어지는 웅웅거림. 끝과 처음이 이어지게 반복")
def thrust_a():
    d = 2.0
    n = int(SR * d)
    t = t_(d)
    base = lp(np.cumsum(noise(n)) * 0.02, 260)  # brown-ish rumble
    base -= np.mean(base)
    hiss = bp(noise(n), 900, 2600) * 0.25
    mod = 1 + 0.12 * np.sin(2 * np.pi * 7.5 * t)
    hum = 0.25 * np.sin(2 * np.pi * 55 * t) + 0.12 * np.sin(2 * np.pi * 110 * t)
    x = (base / np.std(base) * 0.6 + hiss / np.std(hiss) * 0.2 + hum) * mod
    k = int(SR * 0.25)  # crossfade loop seam
    x[:k] = x[:k] * np.linspace(0, 1, k) + x[-k:] * np.linspace(1, 0, k)
    return x[:-k]


@sound("thrust_loop_b", "추진 B (반복) — 가벼운 분사", "숨소리 같은 공기 분사. A보다 밝고 가벼움")
def thrust_b():
    d = 2.0
    n = int(SR * d)
    t = t_(d)
    x = bp(noise(n), 1200, 5200) * (1 + 0.2 * np.sin(2 * np.pi * 11 * t))
    x += 0.4 * bp(noise(n), 300, 800)
    k = int(SR * 0.25)
    x[:k] = x[:k] * np.linspace(0, 1, k) + x[-k:] * np.linspace(1, 0, k)
    return x[:-k]


# ---------- 스윙바이 ----------
@sound("swingby_a", "스윙바이 A — 도플러 휙", "행성 곁을 스칠 때 '휘이익' 다가왔다 멀어지는 소리")
def swingby_a():
    d = 1.2
    n = int(SR * d)
    u = np.linspace(-1, 1, n)
    f = 330 * (1 + 0.5 * np.tanh(-u * 3))  # high approaching, low receding
    ph = 2 * np.pi * np.cumsum(f) / SR
    amp = np.exp(-(u * 2.2) ** 2)
    tone = np.sin(ph) * amp
    air = sweep_bp(noise(n), 3500, 600, q=2.5) * amp
    pan_l = 0.5 + 0.5 * np.clip(-u, -1, 1)
    mono = 0.5 * tone + 0.9 * air
    return reverb(mono, 1.0, 0.25)


@sound("swingby_b", "스윙바이 B — 중력 울림", "깊게 '우웅' 하고 공간이 휘는 느낌의 저음 + 반짝임")
def swingby_b():
    d = 1.6
    n = int(SR * d)
    t = t_(d)
    amp = np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    ph, _ = sweep_phase(70, 140, n)
    body = (np.sin(ph) + 0.5 * np.sin(1.5 * ph)) * amp
    shim = sum(np.sin(2 * np.pi * fr * t + 3 * np.sin(2 * np.pi * 0.7 * t)) for fr in (1320, 1980)) * amp * 0.08
    return reverb(body + shim, 1.6, 0.35)


# ---------- 클리어 ----------
@sound("clear_a", "클리어 A — 종소리 아르페지오", "도-미-솔-도 맑은 종소리, 긴 여운")
def clear_a():
    buf = np.zeros(int(SR * 2.6))
    for i, fr in enumerate([523.25, 659.25, 783.99, 1046.5]):
        buf = place(buf, bell(fr, 2.0, 0.7) * (0.8 if i < 3 else 1.0), i * 0.11)
    return reverb(buf, 2.0, 0.3)


@sound("clear_b", "클리어 B — 신스 화음", "부드러운 패드 화음이 피어오르는 클리어(우주 앰비언트 느낌)")
def clear_b():
    d = 2.6
    n = int(SR * d)
    t = t_(d)
    x = np.zeros(n)
    for fr in (261.63, 329.63, 392.0, 493.88, 587.33):
        for det in (-0.004, 0.004):
            x += np.sign(np.sin(2 * np.pi * fr * (1 + det) * t)) * 0.5 + np.sin(2 * np.pi * fr * 2 * t) * 0.3
    x = lp(x, 2400) * env_adsr(n, 0.25, 0.4, 0.6, 1.4)
    x += 0.5 * np.concatenate([bell(1046.5, 1.5, 0.5), np.zeros(n - int(SR * 1.5))])
    return reverb(x, 2.2, 0.35)


# ---------- 별 획득 ----------
@sound("star_a", "별 획득 — 반짝 상승", "빠르게 올라가는 반짝임 네 음")
def star_a():
    buf = np.zeros(int(SR * 1.4))
    for i, fr in enumerate([1318.5, 1568.0, 2093.0, 2637.0]):
        buf = place(buf, bell(fr, 0.8, 0.25, ratio=2.0, idx=1.2) * 0.7, i * 0.055)
    return reverb(buf, 1.2, 0.3)


# ---------- 실패 ----------
@sound("crash_a", "실패 — 충돌", "둔탁한 충돌 + 내려가는 음. 너무 아프지 않게")
def crash_a():
    d = 1.0
    n = int(SR * d)
    burst = lp(noise(n), 1500) * exp_env(n, 0.12)
    ph, _ = sweep_phase(300, 60, n)
    fall = np.sin(ph) * exp_env(n, 0.3) * 0.6
    return reverb(1.0 * burst + fall, 0.8, 0.15)


@sound("fail_soft", "실패 — 부드러운 실패(맵 밖·연료 없음)", "두 음이 내려가는 '띠-로' 짧은 알림")
def fail_soft():
    buf = np.zeros(int(SR * 1.0))
    for i, fr in enumerate([440.0, 330.0]):
        n = int(SR * 0.35)
        tt = t_(0.35)
        x = (np.sin(2 * np.pi * fr * tt) + 0.3 * np.sin(2 * np.pi * fr * 2 * tt)) * env_adsr(n, 0.01, 0.1, 0.5, 0.2)
        buf = place(buf, x, i * 0.16)
    return reverb(buf, 0.8, 0.2)


# ---------- 기믹 ----------
@sound("wormhole", "웜홀 통과", "빨려 들어가며 소용돌이치는 소리 → 반대편에서 '퐁'")
def wormhole():
    d = 1.0
    n = int(SR * d)
    t = t_(d)
    ph, _ = sweep_phase(900, 120, n)
    swirl = np.sin(ph + 4 * np.sin(2 * np.pi * 14 * t)) * np.linspace(1, 0.2, n)
    air = sweep_bp(noise(n), 4000, 300, q=3) * np.linspace(1, 0.1, n)
    x = 0.5 * swirl + 0.8 * air
    pop = bell(660, 0.5, 0.15, ratio=1.5, idx=1.5)
    x = place(x, pop * 0.9, 0.62)
    return reverb(x, 1.2, 0.3)


@sound("laser", "레이저 포대 — 예고 + 발사", "삐삐 예고음 두 번 → '쯔앙' 발사")
def laser():
    buf = np.zeros(int(SR * 1.3))
    for i in range(2):
        tt = t_(0.08)
        buf = place(buf, np.sign(np.sin(2 * np.pi * 1760 * tt)) * 0.25 * env_adsr(len(tt), 0.002, 0.02, 0.8, 0.02), i * 0.18)
    n = int(SR * 0.45)
    ph, _ = sweep_phase(2400, 180, n)
    zap = (np.sign(np.sin(ph)) * 0.5 + np.sin(ph)) * exp_env(n, 0.15)
    zap = lp(zap, 6000)
    buf = place(buf, zap, 0.45)
    return reverb(buf, 0.9, 0.2)


@sound("freeze", "빙결탄 맞음", "'칭' 하고 얼어붙는 유리 같은 소리")
def freeze():
    buf = np.zeros(int(SR * 1.6))
    for fr in (2217, 2960, 3729, 4699):
        buf = place(buf, bell(fr, 1.2, 0.35, ratio=1.41, idx=0.8) * 0.4, rng.uniform(0, 0.03))
    crack = hp(noise(int(SR * 0.06)), 3000) * exp_env(int(SR * 0.06), 0.01)
    buf = place(buf, crack * 1.2, 0)
    return reverb(buf, 1.4, 0.3)


@sound("refuel", "급유(충전 정거장)", "'뿌르릉' 차오르는 상승음")
def refuel():
    d = 0.7
    n = int(SR * d)
    t = t_(d)
    ph, _ = sweep_phase(330, 990, n)
    x = np.sin(ph) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 24 * t))) * env_adsr(n, 0.01, 0.1, 0.8, 0.2)
    return reverb(lp(x, 4000), 0.8, 0.2)


@sound("tesseract", "테서랙트 방 진입", "공간이 접히는 깊은 울림 + 높은 결정음")
def tesseract():
    d = 2.2
    n = int(SR * d)
    t = t_(d)
    ph, _ = sweep_phase(55, 110, n)
    drone = (np.sin(ph) + 0.6 * np.sin(1.5 * ph) + 0.4 * np.sin(2.01 * ph)) * env_adsr(n, 0.4, 0.3, 0.7, 1.0)
    x = drone
    for i, fr in enumerate([880, 1318.5, 1760]):
        x = place(x, bell(fr, 1.4, 0.5, ratio=2.76, idx=1.5) * 0.35, 0.35 + i * 0.2)
    return reverb(x, 2.2, 0.4)


# ---------- UI ----------
@sound("ui_move", "UI — 이동", "메뉴 칸을 옮길 때 '틱'")
def ui_move():
    tt = t_(0.06)
    return np.sin(2 * np.pi * 1400 * tt) * exp_env(len(tt), 0.012)


@sound("ui_confirm", "UI — 확인", "'띠링' 두 음")
def ui_confirm():
    buf = np.zeros(int(SR * 0.5))
    for i, fr in enumerate([880, 1318.5]):
        buf = place(buf, bell(fr, 0.35, 0.09, ratio=2.0, idx=0.6), i * 0.07)
    return reverb(buf, 0.5, 0.15)


@sound("ui_back", "UI — 뒤로", "'뚜' 낮은 한 음")
def ui_back():
    return bell(587.33, 0.3, 0.07, ratio=2.0, idx=0.5)


if __name__ == "__main__":
    for name, title, desc, fn in SOUNDS:
        save(name, fn())
    rows = "\n".join(
        f'<tr><td><b>{html.escape(title)}</b><br><span>{html.escape(desc)}</span><br><code>{name}.wav</code></td>'
        f'<td><audio controls preload="auto" {"loop" if "loop" in name else ""} src="{name}.wav"></audio></td></tr>'
        for name, title, desc, _ in SOUNDS)
    page = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>Gravita 효과음 시안</title>
<style>body{{background:#0b0b16;color:#dfe2f5;font-family:system-ui,'Malgun Gothic',sans-serif;max-width:920px;margin:40px auto;padding:0 20px}}
h1{{font-weight:300;letter-spacing:.2em}}p{{color:#9aa0c0}}table{{width:100%;border-collapse:collapse}}
td{{padding:14px 10px;border-bottom:1px solid #22243a;vertical-align:middle}}span{{color:#9aa0c0;font-size:14px}}code{{color:#8f97ff;font-size:12px}}
audio{{width:300px}}</style></head><body><h1>GRAVITA · 효과음 시안</h1>
<p>코드로 합성한 시안입니다(외부 음원 없음, 저작권 문제 없음). 추진은 반복 재생으로 들어 보세요. 마음에 드는 쪽·고칠 점(더 짧게, 더 낮게 등)을 말씀해 주시면 다듬습니다.</p>
<table>{rows}</table></body></html>"""
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(page)
    print(len(SOUNDS), "sounds")

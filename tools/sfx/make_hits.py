"""Freeze (ice forming) and seal (thrust stopping/locking) drafts, v2."""
import sys, os, importlib.util
import numpy as np

spec = importlib.util.spec_from_file_location("m", os.path.join(os.path.dirname(__file__), "make_sfx.py"))
OUT = sys.argv[1]
sys.argv = [sys.argv[0], OUT]
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)  # defines helpers (does not run main)
SR, t_, noise, bp, hp, lp, reverb, bell, place, exp_env, env_adsr, sweep_phase, save = (
    m.SR, m.t_, m.noise, m.bp, m.hp, m.lp, m.reverb, m.bell, m.place, m.exp_env, m.env_adsr, m.sweep_phase, m.save)
rng = np.random.default_rng(11)


def click(f, dur=0.012, amp=1.0):
    tt = t_(dur)
    return amp * np.sin(2 * np.pi * f * tt) * exp_env(len(tt), dur / 4)


def crackle(d, n_clicks, f_lo, f_hi, accel=True, amp=1.0):
    """many tiny ice ticks; density grows (accel) like ice spreading"""
    buf = np.zeros(int(SR * d))
    u = rng.random(n_clicks)
    times = (u ** 2 if accel else u) * (d - 0.02)
    times = d - 0.02 - times if accel else times  # accel: denser toward the end
    for tm in times:
        f = rng.uniform(f_lo, f_hi)
        buf = place(buf, click(f, rng.uniform(0.004, 0.015), amp * rng.uniform(0.3, 1.0)), tm)
    return buf


def freeze_a():
    """얼음이 퍼지며 어는 소리: 바삭바삭 잔금이 빨라지다 '칭' 굳음"""
    d = 0.9
    x = crackle(d, 140, 2500, 9000, accel=True)
    x += 0.25 * hp(m.noise(int(SR * d)), 5000) * np.linspace(0, 1, int(SR * d)) ** 2
    x = place(x, 0.6 * (bell(2637, 1.0, 0.35, ratio=1.41, idx=0.6) + 0.6 * bell(3520, 1.0, 0.3, ratio=1.41, idx=0.5)), d - 0.04)
    return reverb(x, 1.2, 0.25, bright=8000)


def freeze_b():
    """물이 순간 얼어붙음: 낮은 '쩍' 갈라짐 + 잔금 + 유리 여운"""
    d = 0.6
    n = int(SR * d)
    crack = bp(m.noise(int(SR * 0.05)), 1200, 6000) * exp_env(int(SR * 0.05), 0.008)
    x = np.zeros(n)
    x = place(x, 1.4 * crack, 0.0)
    x += crackle(d, 70, 3000, 10000, accel=False, amp=0.6) * exp_env(n, 0.25)
    for fr in (1975, 2960, 3951):
        x = place(x, 0.35 * bell(fr, 1.2, 0.4, ratio=2.4, idx=0.4), 0.02)
    return reverb(x, 1.4, 0.3, bright=9000)


def freeze_c():
    """서리가 번지는 소리: 쉬익 하고 차갑게 덮이며 사각사각"""
    d = 1.1
    n = int(SR * d)
    hiss = m.sweep_bp(m.noise(n), 9000, 3500, q=2.0) * env_adsr(n, 0.02, 0.3, 0.5, 0.6)
    x = 0.8 * hiss + crackle(d, 90, 4000, 11000, accel=False, amp=0.5) * env_adsr(n, 0.05, 0.3, 0.6, 0.5)
    return reverb(x, 1.0, 0.25, bright=9000)


def seal_a():
    """엔진이 꺼지며 멈춤: 웅- 하던 소리가 뚝 떨어지며 '철컥' 잠김"""
    d = 0.75
    n = int(SR * d)
    ph, f = sweep_phase(220, 40, n)
    hum = (np.sin(ph) + 0.4 * np.sign(np.sin(ph))) * np.linspace(1, 0, n) ** 1.5
    x = lp(hum, 1800)
    lock = bp(m.noise(int(SR * 0.04)), 800, 4000) * exp_env(int(SR * 0.04), 0.006)
    x = place(x, 1.3 * lock, 0.45)
    x = place(x, 0.8 * click(180, 0.08), 0.45)
    return reverb(x, 0.6, 0.15)


def seal_b():
    """전원이 내려감: '위이잉-' 하강 + 끝에 둔탁한 '덜컥'"""
    d = 1.0
    n = int(SR * d)
    ph, f = sweep_phase(900, 60, n)
    tone = np.sin(ph + 2 * np.sin(ph * 0.5)) * np.linspace(1, 0.1, n)
    x = lp(tone, 3000) * 0.8
    thunk_ph, _ = sweep_phase(160, 50, int(SR * 0.2))
    thunk = np.sin(thunk_ph) * exp_env(len(thunk_ph), 0.05)
    x = place(x, 1.2 * thunk, 0.72)
    return reverb(x, 0.7, 0.15)


def seal_c():
    """자물쇠가 채워짐: 짧은 하강음 + 금속 '찰칵' 두 번"""
    d = 0.6
    n = int(SR * 0.25)
    ph, _ = sweep_phase(600, 150, n)
    x = np.sin(ph) * exp_env(n, 0.08) * 0.6
    x = np.pad(x, (0, int(SR * d) - n))
    for i, at in enumerate((0.18, 0.27)):
        k = hp(m.noise(int(SR * 0.03)), 2500) * exp_env(int(SR * 0.03), 0.004)
        x = place(x, 1.1 * k + 0.5 * click(2400 - 600 * i, 0.03), at)
    return reverb(x, 0.6, 0.15)


DR = [("freeze_v2_a", "빙결 A — 얼음이 퍼지며 굳음", "바삭바삭 잔금이 점점 빨라지다 '칭' 하고 굳음", freeze_a),
      ("freeze_v2_b", "빙결 B — 순간 얼어붙음", "'쩍' 갈라지는 소리 + 잔금 + 유리 여운", freeze_b),
      ("freeze_v2_c", "빙결 C — 서리가 덮임", "차가운 '쉬익' + 사각사각", freeze_c),
      ("seal_v2_a", "봉인 A — 엔진이 꺼지며 잠김", "웅- 하던 엔진음이 뚝 떨어지고 '철컥'", seal_a),
      ("seal_v2_b", "봉인 B — 전원이 내려감", "'위이잉-' 하강 후 둔탁한 '덜컥'", seal_b),
      ("seal_v2_c", "봉인 C — 자물쇠 채움", "짧은 하강음 + 금속 '찰칵' 두 번", seal_c)]

if __name__ == "__main__":
    import html
    for name, _, _, fn in DR:
        save(name, fn())
    rows = "".join(f'<tr><td><b>{html.escape(t)}</b><br><span>{html.escape(d)}</span><br><code>{n}.wav</code></td>'
                   f'<td><audio controls preload="auto" src="{n}.wav"></audio></td></tr>' for n, t, d, _ in DR)
    page = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>빙결·봉인 시안 2</title>
<style>body{{background:#0b0b16;color:#dfe2f5;font-family:system-ui,'Malgun Gothic',sans-serif;max-width:860px;margin:40px auto;padding:0 20px}}
td{{padding:14px 10px;border-bottom:1px solid #22243a}}span{{color:#9aa0c0;font-size:14px}}code{{color:#8f97ff;font-size:12px}}audio{{width:300px}}</style></head><body>
<h1 style="font-weight:300">빙결 · 봉인 시안 2</h1><p style="color:#9aa0c0">빙결 = 얼음이 어는 소리, 봉인 = 멈추는 소리. 마음에 드는 것과 고칠 점을 알려 주세요.</p><table>{rows}</table></body></html>"""
    open(os.path.join(OUT, "hits_v2.html"), "w", encoding="utf-8").write(page)
    print("ok")


def freeze3_a():
    """A에서 '칭'만 뺌: 잔금이 빨라지며 얼어붙음"""
    d = 0.9
    n = int(SR * d)
    x = crackle(d, 150, 2500, 9000, accel=True)
    x += 0.25 * hp(m.noise(n), 5000) * np.linspace(0, 1, n) ** 2
    x *= np.concatenate([np.ones(n - int(SR * 0.12)), np.linspace(1, 0, int(SR * 0.12))])
    return reverb(x, 0.8, 0.2, bright=8000)


def freeze3_b():
    """얼음이 조여드는 소리: 낮은 '끼긱' 삐걱임 + 잔금"""
    d = 1.0
    n = int(SR * d)
    creak = np.zeros(n)
    tm = 0.0
    while tm < d - 0.05:  # stick-slip ticks with rising rate -> creak
        rate = 40 + 220 * (tm / d)
        creak = place(creak, click(rng.uniform(500, 900), 0.006, rng.uniform(0.5, 1.0)), tm)
        tm += 1.0 / rate
    creak = bp(creak, 300, 2500) * env_adsr(n, 0.05, 0.2, 0.8, 0.3)
    x = 0.9 * creak + crackle(d, 90, 3000, 9000, accel=True, amp=0.5)
    return reverb(x, 0.9, 0.2, bright=7000)


def freeze3_c():
    """짧게 확 어는 소리: 0.5초 안에 잔금이 몰려 굳음"""
    d = 0.5
    n = int(SR * d)
    x = crackle(d, 110, 3000, 11000, accel=True)
    x += 0.35 * m.sweep_bp(m.noise(n), 9000, 4000, q=2.0) * np.linspace(0.2, 1, n)
    x *= np.concatenate([np.ones(n - int(SR * 0.06)), np.linspace(1, 0, int(SR * 0.06))])
    return reverb(x, 0.6, 0.2, bright=9000)


if __name__ == "__main__":
    import html
    V3 = [("freeze_v3_a", "빙결 A' — 잔금이 빨라지며 얼어붙음", "A에서 마지막 '칭'을 뺀 것", freeze3_a),
          ("freeze_v3_b", "빙결 D — 얼음이 조여듦", "낮게 '끼기긱' 삐걱이며 잔금이 섞임", freeze3_b),
          ("freeze_v3_c", "빙결 E — 짧게 확 얼어붙음", "0.5초 안에 바삭 몰려서 굳음", freeze3_c)]
    for name, _, _, fn in V3:
        save(name, fn())
    rows = "".join(f'<tr><td><b>{html.escape(t)}</b><br><span>{html.escape(d)}</span><br><code>{n}.wav</code></td>'
                   f'<td><audio controls preload="auto" src="{n}.wav"></audio></td></tr>' for n, t, d, _ in V3)
    page = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>빙결 시안 3</title>
<style>body{{background:#0b0b16;color:#dfe2f5;font-family:system-ui,'Malgun Gothic',sans-serif;max-width:860px;margin:40px auto;padding:0 20px}}
td{{padding:14px 10px;border-bottom:1px solid #22243a}}span{{color:#9aa0c0;font-size:14px}}code{{color:#8f97ff;font-size:12px}}audio{{width:300px}}</style></head><body>
<h1 style="font-weight:300">빙결 시안 3 — '띵' 없이 얼어붙는 소리만</h1><table>{rows}</table></body></html>"""
    open(os.path.join(OUT, "freeze_v3.html"), "w", encoding="utf-8").write(page)
    print("v3 ok")

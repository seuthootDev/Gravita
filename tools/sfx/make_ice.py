"""Ice cracking / splintering drafts (no chime): sharp crack + splinter cascade."""
import sys, os, html, importlib.util
import numpy as np
from scipy.signal import lfilter
OUT = sys.argv[1]
spec = importlib.util.spec_from_file_location("m", os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_sfx.py"))
sys.argv = [sys.argv[0], OUT]; m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
SR = m.SR; rng = np.random.default_rng(23)

def reson(x, f, r=0.995):
    """2-pole resonator (short, inharmonic ice 'tick' body)"""
    w = 2*np.pi*f/SR
    return lfilter([1-r], [1, -2*r*np.cos(w), r*r], x)

def shard(dur, fset, damp):
    n = int(SR*dur)
    ex = m.noise(n)*m.exp_env(n, 0.0015)
    y = sum(reson(ex, f, damp)*a for f, a in fset)
    return y*m.exp_env(n, dur/5)

def crack(amp=1.0, body=180, sharp=0.004):
    n = int(SR*0.18)
    hit = m.hp(m.noise(n), 1500)*m.exp_env(n, sharp)
    thump = np.sin(2*np.pi*body*np.arange(n)/SR)*m.exp_env(n, 0.03)
    snap = sum(reson(m.noise(n)*m.exp_env(n, 0.002), f, 0.993) for f in rng.uniform(1800, 5200, 5))
    return amp*(1.4*hit + 0.6*thump + 0.4*snap/np.max(np.abs(snap)+1e-9))

def splinters(d, count, f_lo, f_hi, decay_density=True, amp=0.7):
    buf = np.zeros(int(SR*d))
    times = np.sort(rng.exponential(d/5, count)) if decay_density else rng.uniform(0, d, count)
    for tm in times:
        if tm > d-0.06: continue
        fs = [(f, rng.uniform(0.4, 1.0)) for f in rng.uniform(f_lo, f_hi, 3)]
        s = shard(rng.uniform(0.02, 0.06), fs, rng.uniform(0.985, 0.994))
        buf = m.place(buf, amp*rng.uniform(0.3, 1.0)*s/ (np.max(np.abs(s))+1e-9), tm)
    return buf

def ice_a():
    """날카롭게 '쩍' 갈라지고 파편이 '자르르' 흩어짐"""
    d = 0.9
    x = np.zeros(int(SR*d))
    x = m.place(x, crack(1.0), 0.0)
    x += splinters(d, 70, 2500, 9000)
    return m.reverb(x, 0.7, 0.18, bright=9000)

def ice_b():
    """'쩌억-' 금이 길게 번지다 '파삭' 부서짐"""
    d = 1.0
    x = np.zeros(int(SR*d))
    # running crack: series of crackle ticks moving down in pitch
    tm = 0.0; k = 0
    while tm < 0.45:
        f = 6000*(1-tm/0.6)+1200
        x = m.place(x, 0.5*shard(0.02, [(f, 1), (f*1.37, .6)], 0.99), tm)
        tm += rng.uniform(0.006, 0.02); k += 1
    x = m.place(x, crack(1.1, body=140), 0.45)
    x += np.pad(splinters(0.55, 45, 2500, 9500), (int(SR*0.45), 0))[:len(x)]
    return m.reverb(x, 0.8, 0.2, bright=9000)

def ice_c():
    """짧고 단단하게 '빡' + 잔 파편"""
    d = 0.5
    x = np.zeros(int(SR*d))
    x = m.place(x, crack(1.2, body=220, sharp=0.003), 0.0)
    x = m.place(x, 0.6*crack(0.6, body=260, sharp=0.002), 0.035)
    x += splinters(d, 35, 3000, 10000, amp=0.5)
    return m.reverb(x, 0.5, 0.15, bright=9000)

V = [("ice_a", "얼음 A — 쩍 갈라지고 파편이 흩어짐", "날카로운 '쩍' + '자르르' 흩어지는 파편", ice_a),
     ("ice_b", "얼음 B — 금이 번지다 부서짐", "'쩌억-' 금이 길게 번지다 '파삭'", ice_b),
     ("ice_c", "얼음 C — 짧고 단단하게 깨짐", "'빡' 두 번 + 잔 파편, 0.5초", ice_c)]
for n, _, _, fn in V: m.save(n, fn())
rows = "".join(f'<tr><td><b>{html.escape(t)}</b><br><span>{html.escape(d)}</span><br><code>{n}.wav</code></td><td><audio controls preload="auto" src="{n}.wav"></audio></td></tr>' for n, t, d, _ in V)
open(os.path.join(OUT, "ice.html"), "w", encoding="utf-8").write(f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>얼음 깨짐 시안</title>
<style>body{{background:#0b0b16;color:#dfe2f5;font-family:system-ui,'Malgun Gothic',sans-serif;max-width:860px;margin:40px auto;padding:0 20px}}td{{padding:14px 10px;border-bottom:1px solid #22243a}}span{{color:#9aa0c0;font-size:14px}}code{{color:#8f97ff;font-size:12px}}audio{{width:300px}}</style></head><body>
<h1 style="font-weight:300">빙결 — 얼음 깨지는 소리 시안</h1><p style="color:#9aa0c0">'띵' 없이 갈라지고 부서지는 소리만.</p><table>{rows}</table></body></html>""")
print("ok")

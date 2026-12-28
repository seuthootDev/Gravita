"""Concise clear jingles in C major (stage music Seaside = C major), soft timbres, short tails."""
import sys, os, html, importlib.util, pathlib, shutil
import numpy as np
OUT = sys.argv[1]
spec = importlib.util.spec_from_file_location("m", os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_sfx.py"))
sys.argv = [sys.argv[0], OUT]; m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
SR = m.SR
MUSIC = pathlib.Path(__file__).resolve().parents[2].joinpath("assets/audio/music/stage_seaside_endless_waves.ogg").as_uri()
N = lambda name: 440.0 * 2 ** ((dict(C=-9, D=-7, E=-5, F=-4, G=-2, A=0, B=2)[name[0]] + 12 * (int(name[1]) - 4)) / 12)

def pluck(f, d=0.5, tau=0.18, bright=0.35):
    t = m.t_(d)
    x = np.sin(2*np.pi*f*t) + bright*np.sin(4*np.pi*f*t)*np.exp(-t/0.05) + 0.12*np.sin(6*np.pi*f*t)*np.exp(-t/0.03)
    return x * np.exp(-t/tau) * np.minimum(1, t/0.003)

def marimba(f, d=0.45):
    t = m.t_(d)
    x = np.sin(2*np.pi*f*t)*np.exp(-t/0.16) + 0.5*np.sin(2*np.pi*f*3.93*t)*np.exp(-t/0.03) + 0.2*np.sin(2*np.pi*f*9.2*t)*np.exp(-t/0.01)
    return x * np.minimum(1, t/0.002)

def kalimba(f, d=0.6):
    t = m.t_(d)
    x = np.sin(2*np.pi*f*t)*np.exp(-t/0.25) + 0.3*np.sin(2*np.pi*f*5.4*t)*np.exp(-t/0.02)
    return x * np.minimum(1, t/0.002)

def seq(notes, gap, voice, total, **kw):
    buf = np.zeros(int(SR*total))
    for i, (n, a) in enumerate(notes):
        buf = m.place(buf, a*voice(N(n), **kw), i*gap)
    return buf

def clear_c():  # 띠리링: C5 E5 G5 C6
    x = seq([("C5", .8), ("E5", .8), ("G5", .85), ("C6", 1.0)], 0.075, pluck, 0.9)
    return m.reverb(m.lp(x, 6000), 0.6, 0.12)

def clear_d():  # 따-딴: G4 → C5
    x = seq([("G4", .8), ("C5", 1.0)], 0.12, marimba, 0.7)
    return m.reverb(x, 0.5, 0.1)

def clear_e():  # 반짝: D5 E5 G5 C6 빠르게 + 가볍게
    x = seq([("D5", .6), ("E5", .7), ("G5", .8), ("C6", 1.0)], 0.05, kalimba, 0.9)
    return m.reverb(x, 0.6, 0.12)

def clear_f():  # 짧은 화음 한 번: C4 E4 G4 C5 살짝 흩어 치기
    x = seq([("C4", .6), ("E4", .6), ("G4", .7), ("C5", .8)], 0.018, pluck, 0.9, d=0.8, tau=0.3, bright=0.25)
    return m.reverb(m.lp(x, 4500), 0.7, 0.15)

V = [("clear_c", "C — 띠리링(4음 올라감)", "부드러운 뜯는 소리 도-미-솔-도, 0.4초", clear_c),
     ("clear_d", "D — 따-딴(2음)", "마림바 솔→도, 가장 짧고 담백", clear_d),
     ("clear_e", "E — 반짝(4음 빠르게)", "칼림바 레-미-솔-도를 빠르게", clear_e),
     ("clear_f", "F — 화음 한 번", "도-미-솔-도를 살짝 흩어 한 번에", clear_f)]
for n, _, _, fn in V: m.save(n, fn())
pk = os.path.expanduser("~/Downloads/sfx_packs/sf60")
extra = []
for f in ("sfx_21a", "sfx_21b", "sfx_04a"):
    src = os.path.join(pk, f + ".ogg")
    if os.path.exists(src):
        shutil.copy(src, os.path.join(OUT, "pack_" + f + ".ogg")); extra.append(("pack_" + f + ".ogg", "팩 " + f, "60개 팩의 짧은 상승음"))
rows = "".join(f'<tr><td><b>{html.escape(t)}</b><br><span>{html.escape(d)}</span><br><code>{n}.wav</code></td><td><audio controls preload="auto" src="{n}.wav"></audio></td></tr>' for n, t, d, _ in V)
rows += "".join(f'<tr><td><b>{html.escape(t)}</b><br><span>{html.escape(d)}</span><br><code>{n}</code></td><td><audio controls preload="auto" src="{n}"></audio></td></tr>' for n, t, d in extra)
open(os.path.join(OUT, "clear_v2.html"), "w", encoding="utf-8").write(f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>클리어 소리 시안 2</title>
<style>body{{background:#0b0b16;color:#dfe2f5;font-family:system-ui,'Malgun Gothic',sans-serif;max-width:860px;margin:40px auto;padding:0 20px}}td{{padding:14px 10px;border-bottom:1px solid #22243a}}span{{color:#9aa0c0;font-size:14px}}code{{color:#8f97ff;font-size:12px}}audio{{width:300px}}</style></head><body>
<h1 style="font-weight:300">클리어 소리 — 간결한 시안</h1><p style="color:#9aa0c0">스테이지 배경음악(Seaside)이 다장조라 합성 시안은 모두 다장조 음으로 맞췄습니다. 배경음악을 틀어 놓고 함께 들어 보세요.</p>
<p><audio controls loop src="{MUSIC}"></audio> ← 배경음악(반복)</p><table>{rows}</table></body></html>""")
print("ok")

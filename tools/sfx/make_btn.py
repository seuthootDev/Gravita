"""Simple button sounds (single, short)."""
import sys, os, html, importlib.util
import numpy as np
OUT = sys.argv[1]
spec = importlib.util.spec_from_file_location("m", os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_sfx.py"))
sys.argv = [sys.argv[0], OUT]; m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
SR = m.SR
def tok():   # 톡: 맑은 한 음(도6) 아주 짧게
    t = m.t_(0.12); return np.sin(2*np.pi*1046.5*t)*np.exp(-t/0.025)*np.minimum(1, t/0.001)
def click(): # 딸깍: 부드러운 클릭
    n = int(SR*0.05); t = np.arange(n)/SR
    return 0.8*m.bp(m.noise(n), 1500, 5000)*np.exp(-t/0.004) + 0.6*np.sin(2*np.pi*420*t)*np.exp(-t/0.012)
def pop():   # 뽁: 짧게 떨어지는 팝
    ph, _ = m.sweep_phase(1100, 480, int(SR*0.07)); t = np.arange(len(ph))/SR
    return np.sin(ph)*np.exp(-t/0.018)*np.minimum(1, t/0.001)
def soft():  # 통: 낮고 둥근 한 음(솔4)
    t = m.t_(0.2); f = 392.0
    return (np.sin(2*np.pi*f*t) + 0.3*np.sin(4*np.pi*f*t)*np.exp(-t/0.02))*np.exp(-t/0.06)*np.minimum(1, t/0.002)
def blip():  # 삑: 아주 짧은 디지털 블립
    t = m.t_(0.05); return np.sign(np.sin(2*np.pi*880*t))*0.4*np.exp(-t/0.015)
V = [("btn_tok", "톡 — 맑은 한 음", "높은 도 한 음, 아주 짧게", tok), ("btn_click", "딸깍 — 부드러운 클릭", "마우스 클릭 같은 짧은 소리", click),
     ("btn_pop", "뽁 — 짧은 팝", "살짝 떨어지는 '뽁'", pop), ("btn_soft", "통 — 낮고 둥근 한 음", "부드럽고 낮은 '통'", soft),
     ("btn_blip", "삑 — 디지털 블립", "옛 게임기 같은 짧은 '삑'", blip)]
for n, _, _, fn in V: m.save(n, fn(), peak_db=-3.0)
rows = "".join(f'<tr><td><b>{html.escape(t)}</b><br><span>{html.escape(d)}</span><br><code>{n}.wav</code></td><td><audio controls preload="auto" src="{n}.wav"></audio></td></tr>' for n, t, d, _ in V)
open(os.path.join(OUT, "button.html"), "w", encoding="utf-8").write(f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>버튼음 시안</title>
<style>body{{background:#0b0b16;color:#dfe2f5;font-family:system-ui,'Malgun Gothic',sans-serif;max-width:860px;margin:40px auto;padding:0 20px}}td{{padding:14px 10px;border-bottom:1px solid #22243a}}span{{color:#9aa0c0;font-size:14px}}code{{color:#8f97ff;font-size:12px}}audio{{width:300px}}</style></head><body>
<h1 style="font-weight:300">버튼음 — 단순한 시안</h1><p style="color:#9aa0c0">확인·출발에 쓰는 소리. 고른 느낌으로 메뉴 이동(더 작고 가볍게)·뒤로(더 낮게)도 같은 계열로 맞출 수 있습니다.</p><table>{rows}</table></body></html>""")
print("ok")

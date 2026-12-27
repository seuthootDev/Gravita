# T158d 다섯째 바퀴(INBOX 22:45 (C)): 강화 TGF를 뺀 층 3 후보 재기 — recheck12 · 층 3 고운 창 · 방치(층 3) · 참고 ●/▲/웜홀 없이
import sys, json, copy, time, numpy as np, t158d_g as g, t158d_g3 as g3
fn = sys.argv[1]; C = json.load(open(fn)); sel = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(len(C))
ref = len(sys.argv) > 3
for i in sel:
    l = copy.deepcopy(C[i]); l['L3']['planets'] = []; Am = l['_nm'][4] if '_nm' in l else l['_i']['Am']; t0 = time.time()
    rc = g3.recheck12(l); kw = dict(sL=2, sA=5, sN=2)
    Gw = g3.grid3(l, Am, **kw); w = float(Gw.any(axis=(1, 2)).mean())
    idle = int((g.go(l, [np.arange(0, g.PER), 0, 0], 3, 1100)['res'] == 1).sum())
    s = ''
    if ref: s = (int(g3.grid3(l, Am, elA=None, **kw).sum()), int(g3.grid3(l, Am, elB=None, **kw).sum()), int(g3.grid3(g3.nowo(l), Am, **kw).sum()))
    print(i, 'rc', rc, 'w3f', round(w, 3), 'wins', int(Gw.sum()), 'idle3', idle, 'ref', s, round(time.time() - t0), 's', flush=True)

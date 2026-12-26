# T158d 넷째 바퀴: 층 3 후보 확인 — 층 1·2 다시(recheck12) · 층 3 고운 격자 창·● 없이·▲ 없이·웜홀 없이 · 강화 관여(TGF·거성 원본)
import sys, json, copy, time, numpy as np, t158d_g as g, t158d_g3 as g3
fn = sys.argv[1]; C = json.load(open(fn)); sel = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(len(C))
def orig(l, what):
    l = copy.deepcopy(l)
    if what == 'tgf': l['L3']['planets'][0]['strong'] = False
    if what == 'sun': l['sun'][0]['strong'] = False
    return l
for i in sel:
    l = C[i]; Am = l['_nm'][4]; t0 = time.time()
    rc = g3.recheck12(l); kw = dict(sL=2, sA=5, sN=2)
    Gw = g3.grid3(l, Am, **kw); w = float(Gw.any(axis=(1, 2)).mean())
    na = int(g3.grid3(l, Am, elA=None, **kw).sum()); nb = int(g3.grid3(l, Am, elB=None, **kw).sum()); nw = int(g3.grid3(g3.nowo(l), Am, **kw).sum())
    inv = {}
    for wh in ('tgf', 'sun'):
        Go = g3.grid3(orig(l, wh), Am, **kw); inv[wh] = round(float((Go ^ Gw).sum() / max(1, Gw.sum())), 2)
    print(i, 'TGF', l['L3']['planets'][0]['p'], 'G', l['G'], 'rc', rc, 'w3f', round(w, 3), 'wins', int(Gw.sum()), 'noA/noB/noW', na, nb, nw, 'inv', inv, round(time.time() - t0), 's', flush=True)

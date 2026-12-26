# T158a 별(층 3, 밀기 하나): 이긴 입력(L 0..238 걸음 2 · A 0..210 걸음 3 · N 2..T 걸음 2)의 15~35%가 지나는 자리 중 기본 해법(별 안 먹음)·별 해법 3축 띠가 넓은 곳.
# python t158a_star.py -> t158a_star.json   (배치 = t158a_D.json main3(0,0), 출발 묶음 t158a_fast)
import json, math, time, numpy as np, sim43, t158a_fast as F
from sim42 import STAR_R
J = json.load(open('t158a_D.json')); D = J['D']; BASE = tuple(int(v) for v in __import__('os').environ.get('SBASE', ','.join(map(str, J['sol'][2]))).split(',')); lay = sim43.main3(D, 0, 0); T = int(round(D['fuel3']*60))
BD = np.arange(-9, 10); r = np.random.default_rng(3); t0 = time.time()
LL, AA, NN = [x.ravel() for x in np.meshgrid(np.arange(0, 239, 2), np.arange(0, 211, 3), np.arange(2, T + 1, 2), indexing='ij')]
def go(l_, X, **kw): return F.run(l_, *X, maxf=900, **kw)
w = go(lay, [LL, AA, NN])['res'] == 1; V = np.stack([LL[w], AA[w], NN[w]], 1); print('wins', len(V), round(time.time()-t0), flush=True)
def bands(l_, s, star):
    out = []
    for k in range(3):
        P = np.tile(np.array(s), (19, 1)); P[:, k] = P[:, k] + BD
        if k == 0: P[:, 0] %= 240
        P[:, k] = np.maximum(P[:, k], 0 if k < 2 else 1)
        z = go(l_, list(P.T)); h = (z['res'] == 1) & (z['got'] if star else ~z['got']); i = j = 9
        while h[9] and i > 0 and h[i-1]: i -= 1
        while h[9] and j < 18 and h[j+1]: j += 1
        out.append(int(j-i+1) if h[9] else 0)
    return out
VV = V[r.permutation(len(V))[:3000]]; z = go(lay, list(VV.T), trace=True)
x = np.array([t[0] for t in z['tr']])[::2]; y = np.array([t[1] for t in z['tr']])[::2]; f = np.arange(len(x))[:, None]*2; x[f >= z['fr'][None]] = np.nan
ob = [p['p'] for p in lay['planets'] if p['p'][0] < 2000] + [lay['G'], D['holeA'], D['holeB']] + [q['p'] for q in lay['worm']] + [q['p'] for q in lay['refl']] + [lay['pulsar'][0]['p']]
cand = []
import os
RX = [float(v) for v in os.environ.get('SRX', '100,1500,20').split(',')]; RY = [float(v) for v in os.environ.get('SRY', '80,820,20').split(',')]  # 자리 범위 env
for px in np.arange(*RX):
    for py in np.arange(*RY):
        if min(math.dist((px, py), o_) for o_ in ob) < 90: continue
        fr = (np.nanmin(np.hypot(x - px, y - py), 0) < STAR_R).mean()
        if float(os.environ.get('SF0', .1)) <= fr <= float(os.environ.get('SF1', .4)): cand.append((abs(fr - .25), px, py, fr))
cand.sort(); print('cand', len(cand), round(time.time()-t0), flush=True); out = []
for _, px, py, fr in cand[::max(1, len(cand)//int(os.environ.get("SNC", 120)))]:
    ls = dict(lay, star=(px, py)); bb = bands(ls, BASE, False)
    if min(bb) < 6: print("bb", px, py, round(fr, 2), bb); continue
    zz = go(ls, [LL, AA, NN]); gw = (zz['res'] == 1) & zz['got']; ratio = gw.sum()/max(1, (zz['res'] == 1).sum())
    if not .15 <= ratio <= .35: print("ratio", px, py, round(float(ratio), 2)); continue
    best = None
    G3 = gw.reshape(len(np.arange(0, 239, 2)), len(np.arange(0, 211, 3)), -1); idx = np.argwhere(G3)
    nb = np.array([G3[max(0, i-2):i+3, max(0, j-1):j+2, max(0, k-1):k+2].sum() + (G3[:2].sum() if False else 0) for i, j, k in idx])
    pick = idx[np.argsort(-nb)[:int(os.environ.get('SNP', 16))]]  # 이웃(L ±2칸 = ±4f) 많은 별 해법부터
    for s in [(int(i*2), int(j*3), int(2 + k*2)) for i, j, k in pick]:
        sb = bands(ls, tuple(int(v) for v in s), True)
        if best is None or min(sb) > min(best[1]): best = (tuple(int(v) for v in s), sb)
    print("sb", px, py, best)
    if best and min(best[1]) >= 6: out.append(dict(p=(float(px), float(py)), ratio=float(ratio), base=bb, star=best[0], sband=best[1])); print(out[-1], round(time.time()-t0), flush=True)
    if time.time() - t0 > 250: break
out.sort(key=lambda d: -min(min(d['base']), min(d['sband']))); json.dump(out, open('t158a_star.json', 'w')); print('n', len(out))

# T34 Stage 19(능력 행성 + 단원 2 오브젝트) 배치 탐색: 능력 행성 하나 + 오브젝트 하나(반사판/정거장) + 출발 무작위, 칸 지도.
#  점수 = min(WIN(연료 70% 이상), 오브젝트 켬에서만 닿는 수, 능력 끔에서만 닿는 수, 창 A 칸 수×6). 오브젝트 끔 WIN이 많으면 버림.
#  사용: python t34r.py <seed> <seconds> <combo: fire-refl|fire-ch|ice-refl|ice-ch> [mode 0 묶인 출발 / 1 멀리서 / -1 섞음]
import sys, time, numpy as np, sim12 as S
from scipy.ndimage import binary_dilation
CELL = 24
AS = np.arange(0, 241, 8)
UI = [(688, 470, 1152, 648), (0, 580, 390, 620)]
COMBO = 'fire-refl'; MODE = -1
def circ_rect(cx, cy, r, rc):
    qx = min(max(cx, rc[0]), rc[2]); qy = min(max(cy, rc[1]), rc[3]); return np.hypot(cx-qx, cy-qy) < r
def obj_off(lay):
    return dict(refl_on=False) if lay.get('refl') else dict(charger_on=False)
def cells(lay, lens, maxf=1200, **kw):
    AA, NN = np.meshgrid(AS, lens); A = AA.ravel(); N = NN.ravel()
    o = S.run(lay, A, A+N, L=0, maxf=maxf, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    alive = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr']-1, len(X))[None, :]
    H = np.zeros((648//CELL+1, 1152//CELL+1, len(A)), bool)
    gx = np.round(X/CELL).astype(int); gy = np.round(Y/CELL).astype(int)
    m = alive & (gx >= 0) & (gx < H.shape[1]) & (gy >= 0) & (gy < H.shape[0])
    fi, si = np.nonzero(m); H[gy[fi, si], gx[fi, si], si] = True
    return H, A, N, o
def score(lay, top=3):
    idle = S.run(lay, [0], [0], L=0, maxf=1500)
    if idle['res'][0] in (0, 1): return []
    F = int(round(lay['fuel']*60)); lens = np.arange(0, int(F*1.3)+1, 3)
    Hn, A, N, o = cells(lay, lens)
    Ho, _, _, _ = cells(lay, lens, **obj_off(lay)); Ha, _, _, _ = cells(lay, lens, ability_on=False)
    Hg, _, _, _ = cells(lay, lens, grav=False)
    okf = o['used'] >= 0.7; low = o['used'] < 0.7
    oo = binary_dilation(Hg.any(2), iterations=2)
    ys, xs = np.mgrid[0:oo.shape[0], 0:oo.shape[1]] * CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588) & ~((xs < 400) & (ys < 140)) & ~((xs > 660) & (ys > 440))
    for p in lay['planets']: ok &= np.hypot(xs-p['p'][0], ys-p['p'][1]) > S.PLANET[p['cls']][0] + 110
    out = []
    for gy, gx in zip(*np.nonzero(~oo & ok)):
        h = Hn[gy, gx]; W = h & okf
        if W.sum() < 6 or (h & low).sum() > W.sum()*0.15: continue
        oon = int((W & ~Ho[gy, gx]).sum()); ooff = int((Ho[gy, gx] & ~h).sum()) if False else int(Ho[gy, gx].sum())
        if ooff > W.sum()*0.1: continue  # 오브젝트를 끄면 거의 못 닿아야 한다
        abo = int((Ha[gy, gx] & ~h).sum()); abn = int((W & ~Ha[gy, gx]).sum())
        nA = len(set(A[W].tolist()))
        sc = min(int(W.sum()), oon, abo + abn, nA*6)
        out.append((sc, nA, int(W.sum()), oon, ooff, abo, abn, int(idle['res'][0]), gx*CELL, gy*CELL))
    out.sort(reverse=True)
    return out[:top]
def gen(rng):
    ab, ob = COMBO.split('-')
    while True:
        cp = int(rng.choice([0, 1, 2])); pp = rng.uniform([260, 160], [900, 440]); bp, Rp = S.PLANET[cp][:2]
        if any(circ_rect(pp[0], pp[1], Rp, rc) for rc in UI): continue
        marg = S.HEAT_MARGIN if ab == 'fire' else S.FROST_MARGIN
        mode = MODE if MODE >= 0 else int(rng.integers(2))
        if mode == 0:  # 능력 행성 곁 묶인 출발
            th = rng.uniform(0, 2*np.pi); r0 = rng.uniform(bp+marg+10, Rp-10)
            s = np.sqrt(S.PLANET[cp][2]/r0) * rng.uniform(0.55, 1.0) * rng.choice([-1, 1])
            sx, sy = pp + r0*np.array([np.cos(th), np.sin(th)]); vx, vy = -np.sin(th)*s, np.cos(th)*s
        else:  # 멀리서 행성 가장자리를 향해
            sx, sy = rng.uniform([60, 60], [1090, 590]); u = pp - (sx, sy); d = np.hypot(*u)
            if d < Rp: continue
            perp = np.array([-u[1], u[0]])/d * rng.choice([-1, 1]); tgt = pp + perp*(bp+marg)*rng.uniform(0.3, 1.6)
            v = tgt-(sx, sy); s = rng.uniform(80, 260); vx, vy = v/np.hypot(*v)*s
        if sx < 60 or sx > 1090 or sy < 50 or sy > 600 or (sx < 380 and sy < 140) or (sx > 680 and sy > 470): continue
        if np.hypot(sx-pp[0], sy-pp[1]) < bp + marg + 5: continue
        lay = dict(ship=(round(sx), round(sy)), v0=(round(vx), round(vy)), fuel=float(rng.choice([0.5, 0.7, 0.9, 1.2, 1.5])),
                   planets=[dict(p=(round(pp[0]), round(pp[1])), cls=cp, ab=ab)])
        # 오브젝트는 오브젝트 없는 궤적 위 한 점에 둔다(무작위 자리는 거의 안 닿는다)
        F = int(round(lay['fuel']*60)); A = rng.integers(0, 160, 12); N = rng.integers(0, F+1, 12)
        o = S.run(lay, A, A+N, L=0, maxf=700, trace=True)
        X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); j = int(rng.integers(12))
        end = int(o['fr'][j]) - 2 if o['fr'][j] > 0 else len(X) - 1
        if end < 40: continue
        fi = int(rng.integers(25, end)); op = np.array([X[fi, j], Y[fi, j]])
        if not (80 < op[0] < 1070 and 70 < op[1] < 560): continue
        if np.hypot(*(op-pp)) < (bp + marg + 30 if ob == 'refl' else bp + 30): continue
        if np.hypot(op[0]-sx, op[1]-sy) < 60: continue
        if ob == 'refl': lay['refl'] = [dict(p=(round(op[0]), round(op[1])), ang=round(float(rng.uniform(0, np.pi)), 2), len=float(rng.choice([160, 200, 240])))]
        else: lay['charger'] = [(round(op[0]), round(op[1]))]
        return lay
if __name__ == '__main__':
    COMBO = sys.argv[3]; MODE = int(sys.argv[4]) if len(sys.argv) > 4 else -1
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; k = 0
    while time.time() - t0 < secs:
        lay = gen(rng); s = score(lay); k += 1
        if s: res.append((s[0][0], s, lay))
    res.sort(key=lambda r: -r[0])
    for r in res[:3]: print(r[0], r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))

# T137e 피날레 생성기: 진입(오른쪽으로) → 가속 반사판 사다리(좌우로 번갈아 튕기며 위로) + 판 뒤 액체질소 서리(감속) → Goal(위).
# python t137e_fin.py <seed> <secs> → t137e_fin_<seed>.json.  평가 = 진입 상태 전부에서 입력 없이 Goal 비율(ok), 판 하나 원본(plain) 때 최댓값.
import sys, json, time, copy, numpy as np, sim34
l0 = json.load(open('t137e_c1.json'))[0][1]; ent = np.load('_t137e_ent.npy'); G0 = np.array(l0['G']); W_, H_ = 1728, 756
def U(r, a, b): return float(r.uniform(a, b))
def inside(p, m): return m < p[0] < W_ - m and m < p[1] < H_ - m
def run1(l, e, trace=False, maxf=1200):
    m = copy.deepcopy(l); m['ship'] = (float(e[1]), float(e[2])); m['v0'] = (float(e[3]), float(e[4])); L = int(e[0])
    return sim34.run(m, [L], [L], L=L, maxf=L + maxf, trace=trace)
def tr(q): return np.array([[t[0][0], t[1][0]] for t in q['tr']])
def dv(a): return np.array([np.cos(np.radians(a)), np.sin(np.radians(a))])
def aim_refl(uin, uout):  # 들어오는 방향 uin을 uout으로 보내는 판 각(라디안)
    n = uin - uout; n /= np.hypot(*n); return float(np.arctan2(n[1], n[0]) + np.pi/2)
def gen(r, nleg=None):
    l = copy.deepcopy(l0); l['fin'] = dict(p=tuple(G0), r=60.0, vmax=900.0); l['G'] = (5000.0, 5000.0); l.pop('GR', None)
    e = ent[len(ent)//2 + int(r.integers(-50, 50))]; nleg = nleg or int(r.integers(3, 5))
    xr = U(r, 1560, 1650); xl = U(r, 1290, 1380); side = 1; ln2 = 0
    for i in range(nleg):
        q = run1(l, e, True); xy = tr(q)
        xt = xr if side > 0 else xl
        k0 = 3 if not i else int(np.argmin(np.hypot(*(xy - np.array(l['refl'][-1]['p'])).T))) + 5
        ks = [k for k in range(k0, len(xy) - 1) if (xy[k][0] - xt)*side >= 0 and inside(xy[k], 40)]
        if not ks: return None
        k = ks[0]; P = xy[k]; uin = xy[k] - xy[k - 1]; uin /= max(np.hypot(*uin), 1e-9)
        up = U(r, 12, 32); uout = dv(180 + up if side > 0 else -up)   # 화면 위 = y 음수: 왼쪽 위 = (−cos, −sin)
        uout = np.array([-np.cos(np.radians(up)), -np.sin(np.radians(up))]) if side > 0 else np.array([np.cos(np.radians(up)), -np.sin(np.radians(up))])
        ang = aim_refl(uin, uout); C = P + uin*4
        l['refl'].append(dict(p=(float(C[0]), float(C[1])), ang=ang, len=round(U(r, 150, 210), 1), boost=True, fin=True))
        if r.random() < 0.9 and ln2 < 5:  # 판 뒤 액체질소(서리가 판 앞을 덮음)
            nb = uin - uout; nb /= np.hypot(*nb); pr = np.array([-nb[1], nb[0]]); pP = C + nb*U(r, 45, 120) + pr*U(r, -50, 50)
            if pP[1] > 40 and pP[1] < H_ - 40 and 20 < pP[0] < W_ - 20:
                l['planets'].append(dict(p=(float(pP[0]), float(pP[1])), cls=0, ab='ice', strong=True, fin=True)); ln2 += 1
        side = -side
    q = run1(l, e, True); xy = tr(q); kb = int(q['bounce_f'][0]) if q['bounces'][0] >= nleg else -1
    if kb < 0 or q['bounces'][0] < nleg: return None
    # 마지막 튕김 뒤 Goal
    j0 = len(xy) - 1
    for k in range(len(xy)):
        pass
    nb_ = int(q['bounces'][0]); ks = [k for k in range(len(xy)) if inside(xy[k], 50)]
    # 마지막 판 이후 프레임: 판 중심과 가까운 마지막 프레임 + 40~90
    Rl = np.array(l['refl'][-1]['p']); kl = int(np.argmin(np.hypot(*(xy - Rl).T))); kg = kl + int(r.integers(35, 90))
    if kg >= len(xy) or not inside(xy[kg], 50): return None
    l['G'] = (float(xy[kg][0]), float(xy[kg][1])); return l
def score(l, sub):
    return sum(int(run1(l, e)['res'][0] == 1) for e in sub)/len(sub)
def plain_max(l, sub):
    out = []
    for i, rf in enumerate(l['refl']):
        if not rf.get('fin'): continue
        m = copy.deepcopy(l); m['refl'][i]['boost'] = False; out.append(score(m, sub))
    return max(out)
def noln2(l, sub):
    m = copy.deepcopy(l); m['planets'] = [p for p in m['planets'] if not p.get('fin')]; return score(m, sub)
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; n = 0; sub = ent[::10]
    while time.time() - t0 < secs:
        l = gen(r)
        if not l: continue
        n += 1; s = score(l, sub[::3])
        if s < 0.75: continue
        s = score(l, sub)
        if s < 0.9: continue
        pm = plain_max(l, sub); nl = noln2(l, sub); print(round(s, 3), 'plain', round(pm, 3), 'noln2', round(nl, 3), len(l['refl']) - 1, flush=True)
        best.append(({'ok': s, 'plain': pm, 'noln2': nl}, l)); best.sort(key=lambda o: o[0]['plain'] - o[0]['ok']); json.dump(best[:10], open(f't137e_fin_{seed}.json', 'w'), default=float)
    print('tries', n, 'kept', len(best), round(time.time() - t0))

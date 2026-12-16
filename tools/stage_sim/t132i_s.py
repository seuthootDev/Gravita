# T132i Stage 99 무작위 배치 + 두께 점수. 지자기 폭풍 색 → 위(얼음 + 급유선) / 아래(화염 + 붉은 요정) → FRB → 행성 L → Goal
# 입력 = 출발 L, 밀기 1 = [L, L+N1), 밀기 2 = [L+A2, L+A2+N2). python t132i_s.py <seed> <secs> → t132i_s_<seed>.json
import sys, json, time, copy, numpy as np, sim33
from scipy.ndimage import binary_erosion
W_, H_ = 1600, 756
REQ_CRASH = False; SGI = -1; VLO, VHI = 190.0, 250.0; GR = (70, 110)
def U(r, a, b): return float(r.uniform(a, b))
def inside(p, m=50): return m < p[0] < W_ - m and m < p[1] < H_ - m
def per(l): return 2*int(round(l['geo'][0]['flip']*60))
def trace(l, L, N1=0, A2=0, N2=0, maxf=1500):
    q = sim33.run(l, [L], [L + N1], L=L, A2=[L + A2], B2=[L + A2 + N2], maxf=L + maxf, trace=True)
    return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
def side_pt(xy, k, off):
    d = xy[min(k + 1, len(xy) - 1)] - xy[max(k - 1, 0)]; d = d/max(np.hypot(*d), 1e-9); return xy[k] + np.array([-d[1], d[0]])*off, d
def gen(r):
    y0 = U(r, 330, 430); v = U(r, VLO, VHI); F = round(U(r, 0.45, 0.85), 2)
    l = dict(ship=(90.0, y0), v0=(v, 0.0), wb=(0, 0, W_, H_), fuel=F, margin=160.0, vmax=600.0,
             geo=[dict(p=(U(r, 260, 380), y0 + U(r, -20, 20)), r=round(U(r, *GR), 1), flip=round(U(r, 1.0, 1.8), 2), phase=0.0)], planets=[], turret=[])
    P = per(l); up = []; dn = []
    for L in range(0, P, 6):
        for N1 in (0, int(F*30), int(F*60)):
            q, xy = trace(l, L, N1, maxf=700)
            ks = np.where((xy[:, 0] > 520) & (xy[:, 0] < 900))[0]
            if len(ks) < 5: continue
            yy = xy[ks, 1]
            if (yy < y0 - 60).all() and (yy > 60).all(): up.append((xy, L, N1))
            elif (yy > y0 + 60).all() and (yy < H_ - 60).all(): dn.append((xy, L, N1))
    if len(up) < 2 or len(dn) < 2: return None
    iu = int(r.integers(len(up))); xu, Lu, N1u = up[iu]; xd, Ld, N1d = dn[int(r.integers(len(dn)))]
    # 위: 얼음 S — 오프셋을 이분해 그 길(L, N1)이 서리를 스치고(10~45f) 살아 나가게
    ku = np.where((xu[:, 0] > 480) & (xu[:, 0] < 760))[0]; k = ku[r.integers(len(ku))]; cI = 0; sg = SGI if SGI else r.choice([-1, 1])
    lo, hi = 50.0, 260.0; pI = None
    for _ in range(9):
        mid = (lo + hi)/2; p_, _ = side_pt(xu, k, sg*mid)
        q_, x_ = trace(dict(l, planets=[dict(p=tuple(map(float, p_)), cls=0, ab='ice')]), Lu, N1u, maxf=700)
        ok = len(x_) and x_[:, 0].max() > p_[0] + 200
        ff = int(q_['frost_f'][0])
        if not ok or ff > 45: lo = mid
        elif ff < 10: hi = mid
        else: pI = p_; xu = x_; break
    if pI is None or not inside(pI, 45): return None
    kt = np.where((xu[:, 0] > xu[k, 0] + 80) & (xu[:, 0] < 1000))[0]
    if not len(kt): return None
    k2 = kt[r.integers(len(kt))]; tgt = xu[k2]; ta = U(r, 0, 2*np.pi); tp = tgt + np.array([np.cos(ta), np.sin(ta)])*U(r, 150, 280)
    if not inside(tp, 25) or np.hypot(*(tp - pI)) < 120: return None
    aim = float(np.degrees(np.arctan2(*(tgt - tp)[::-1]))); reach = float(np.hypot(*(tgt - tp))) + U(r, 40, 150)
    # 아래: 화염(길 옆) → 붉은 요정(부채꼴이 길을 덮게)
    kd = np.where((xd[:, 0] > 500) & (xd[:, 0] < 720))[0]; k = kd[r.integers(len(kd))]; cF = int(r.integers(0, 2))
    pF, _ = side_pt(xd, k, U(r, 130, 210))
    ks = np.where((xd[:, 0] > xd[k, 0] + 120) & (xd[:, 0] < 1050))[0]
    if not len(ks): return None
    k2 = ks[r.integers(len(ks))]; sg = r.choice([-1, 1]); pS, _ = side_pt(xd, k2, sg*U(r, 130, 210))
    fan = float(np.degrees(np.arctan2(*(xd[k2] - pS)[::-1])))
    if not (inside(pF, 45) and inside(pS, 50)) or np.hypot(*(pS - pF)) < 150: return None
    pR = np.array([U(r, 950, 1200), y0 + U(r, -110, 110)]); pL = np.array([U(r, 1180, 1450), U(r, 130, 630)])
    if np.hypot(*(pL - pR)) < 220: return None
    l['planets'] = [dict(p=tuple(map(float, pI)), cls=cI, ab='ice'), dict(p=tuple(map(float, pF)), cls=cF, ab='fire'),
                    dict(p=tuple(map(float, pS)), cls=1, ab='sprite', fan=round(fan, 1)), dict(p=tuple(map(float, pR)), cls=0, ab='frb', phase=round(U(r, 0, 3), 2)),
                    dict(p=tuple(map(float, pL)), cls=2)]
    l['turret'] = [dict(kind='tanker', p=tuple(map(float, tp)), aim=round(aim, 2), reach=round(reach, 1), period=300, phase=round(U(r, 0, 5), 2))]
    # 급유선 위상: 위 길(Lu, N1u)이 캡슐을 잡는 위상 창의 가운데
    okp = []
    for ph in np.arange(0, 5, 0.05):
        l['turret'][0]['phase'] = round(float(ph), 2)
        if trace(l, Lu, N1u, maxf=900)[0]['cap_n'][0] > 0: okp.append(float(ph))
    if not okp: return None
    l['turret'][0]['phase'] = round(okp[len(okp)//2], 2); l['_up'] = (int(Lu), int(N1u))
    return l
def place_goal(r, l, want='up'):
    P = per(l); nm = int(l['fuel']*60); fx = l['planets'][3]['p'][0]
    for _ in range(25):
        L = int(r.integers(P)); N1 = int(r.integers(0, nm))
        if want == 'up' and '_up' in l: L, N1 = l['_up']
        q0, x0 = trace(l, L, N1)
        if want == 'up' and not (q0['frost_f'][0] > 0 and q0['sprite_f'][0] == 0): continue
        if want == 'dn' and not (q0['sprite_f'][0] > 0 and q0['frost_f'][0] == 0): continue
        ks = np.where(x0[:, 0] > fx - 220)[0]
        if not len(ks) or len(x0) - ks[0] < 30: continue
        A2 = int(ks[0]) + int(r.integers(-40, 60)); N2 = int(r.integers(8, nm))
        if A2 < N1 + 20: continue
        q, xy = trace(l, L, N1, A2, N2)
        if len(xy) < A2 + 30: continue
        if REQ_CRASH and trace(l, L, N1, A2, 0)[0]['res'][0] != 2: continue
        oth = [trace(l, L, N1, a, n)[1] for (a, n) in ((A2, max(0, N2 - 10)), (A2, N2 + 10), (A2 - 25, N2), (A2 + 25, N2), (A2, 0))]
        kk = [k for k in range(A2 + 20, len(xy)) if xy[k][0] > 980 and inside(xy[k], 60) and all(len(ix) and np.hypot(*(ix - xy[k]).T).min() > 36 for ix in oth)]
        if not kk: continue
        k = kk[r.integers(min(len(kk), 200))]; l = dict(l); l['G'] = (float(xy[k, 0]), float(xy[k, 1])); return l
    return None
def lattice(l, st=(9, 4, 16, 4), A2=(40, 900), **kw):
    P = per(l); nm = int(np.ceil(l['fuel']*60))
    LS = np.arange(0, P, st[0]); N1S = np.arange(0, nm + 1, st[1]); A2S = np.arange(A2[0], A2[1], st[2]); N2S = np.arange(0, nm + 3, st[3])
    n1, a2, n2 = np.meshgrid(N1S, A2S, N2S, indexing='ij'); n1 = n1.ravel(); a2 = a2.ravel(); n2 = n2.ravel()
    sh = (len(LS), len(N1S), len(A2S), len(N2S)); res = np.zeros(sh, np.int8); used = np.zeros(sh); br = np.zeros(sh, np.int8)
    for i, L in enumerate(LS):
        q = sim33.run(l, L + 0*n1, L + n1, L=int(L), A2=L + a2, B2=L + a2 + n2, maxf=int(L) + 1500, **kw)
        res[i] = q['res'].reshape(sh[1:]); used[i] = q['used'].reshape(sh[1:])
        br[i] = (np.where(q['frost_f'] > 0, 1, 0) + np.where(q['sprite_f'] > 0, 2, 0) + np.where(q['cap_n'] > 0, 4, 0)).reshape(sh[1:])
    return (LS, N1S, A2S, N2S), res, used, br
def core(W): return W & np.roll(W, 1, -1) & np.roll(W, -1, -1) & np.roll(W, 1, -2) & np.roll(W, -1, -2)
def without(l, what):
    q = copy.deepcopy(l)
    if what == 'tanker': q['turret'] = []
    elif what == 'geo': q['geo'] = []
    else: q['planets'] = [p for p in q['planets'] if p.get('ab') != what]
    return q
def evals(l, st=(9, 4, 16, 4), full=True):
    ax, res, used, br = lattice(l, st); W = res == 1
    if W.sum() < 30: return None
    nm = int(np.ceil(l['fuel']*60)); s = dict(W=int(W.sum()))
    s['idle'] = int(W[:, 0, :, 0].sum())
    s['up'] = int((W & (br & 1 > 0) & (br & 2 == 0)).sum()); s['dn'] = int((W & (br & 2 > 0) & (br & 1 == 0)).sum()); s['none'] = int((W & (br & 3 == 0)).sum()); s['cap'] = int((W & (br & 4 > 0)).sum())
    n1, n2 = np.meshgrid(ax[1], ax[3], indexing='ij'); need = (n1[:, None, :] + n2[:, None, :]) > nm  # N1+N2 > 지급량 = 급유 덕
    s['need'] = round(float((W & need[None]).sum() / W.sum()), 3)
    s['top'] = round(float(W[..., -2:].sum() / W.sum()), 3); s['Lw'] = round(float(W.any(axis=(1, 2, 3)).mean()), 3)
    s['fuel_ok'] = round(float((W & (used <= 0.9)).sum() / W.sum()), 3)
    G = W & ~W[..., :1] & ~W[..., -1:]  # 좋은 승리: 같은 (L, N1, A2)에서 N2 = 0도, 탱크 끝까지 꾹도 지는 칸
    s['gup'] = int((G & ((br & 5) == 5)).sum()); s['gdn'] = int((G & ((br & 3) == 2)).sum()); s['gnone'] = int((G & ((br & 3) == 0)).sum())
    LN = W.any(axis=(2, 3)); s['n2free'] = round(float(W[..., 0].any(axis=2).sum()/max(LN.sum(), 1)), 3)  # (L, N1) 중 N2 없이 이기는 비율
    s['nA2'] = round(float(G.any(axis=(0, 1, 3)).mean()), 3)
    C = core(W); s['core'] = int(C.sum())
    bal = min(s['up'], s['dn']) / max(s['up'], s['dn'], 1)
    s['upcap'] = int((W & (br & 5 == 5)).sum()); s['score'] = float((min(s['upcap'], s['dn']) + 0.1*C.sum()) * (0.3 + bal) * (1 - s['none']/s['W'])**2 * (0 if s['idle'] else 1) * (1 - s['top'])**2 * (0.3 + s['need']) * (1.0 if s['Lw'] <= 0.6 else 0.5) * (1 - 0.8*s['none']/s['W']))
    s['score2'] = float(min(s['gup'], s['gdn']) * (1 - s['gnone']/max(1, s['gup'] + s['gdn'] + s['gnone'])) * max(0.05, 1 - 4*max(0, s['Lw'] - 0.6)) * s['fuel_ok']**2 * (0 if s['idle'] else 1) * (1 - s['n2free'])**2)
    return s
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, gen=0, goal=0, ev=0)
    while time.time() - t0 < secs:
        st['tries'] += 1; l = gen(r)
        if not l: continue
        st['gen'] += 1; l = place_goal(r, l, 'up' if st['gen'] % 3 else 'dn')
        if not l: continue
        st['goal'] += 1; s = evals(l)
        if not s: continue
        st['ev'] += 1
        if s['score'] > 0:
            print({k: s[k] for k in ('score', 'W', 'core', 'up', 'upcap', 'dn', 'none', 'cap', 'need', 'top', 'Lw', 'fuel_ok')}, flush=True)
            best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't132i_s_{seed}.json', 'w'), default=float)
    print(st, 'sec', round(time.time() - t0))

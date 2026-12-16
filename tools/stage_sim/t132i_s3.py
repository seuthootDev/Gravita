# T132i 배치 3(밀기 하나): 폭풍 색 → 위(얼음 + 급유선) / 아래(화염 + 붉은 요정) 갈래 안에서 밀기 [L+A, L+A+N) — 급유가 밀기 도중 탱크를 채워 갈래마다 N 띠가 다름
# python t132i_s3.py <seed> <secs> → t132i_s3_<seed>.json
import sys, json, time, copy, numpy as np, sim33, t132i_s as S, t132i_s2 as S2
from t132i_s import U, per, inside
def tr(l, L, A, N, maxf=1500):
    q = sim33.run(l, [L + A], [L + A + N], L=L, maxf=L + maxf, trace=True); return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
def nmax(l): return int(np.ceil(l['fuel']*60*2.2))
def lattice(l, st=(4, 6, 2), A=(20, 700), **kw):
    P = per(l); LS = np.arange(0, P, st[0]); AS = np.arange(A[0], A[1], st[1]); NS = np.arange(0, nmax(l) + 1, st[2])
    a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel(); sh = (len(LS), len(AS), len(NS))
    res = np.zeros(sh, np.int8); used = np.zeros(sh); br = np.zeros(sh, np.int8); got = np.zeros(sh, bool)
    for i, L in enumerate(LS):
        q = sim33.run(l, L + a, L + a + n, L=int(L), maxf=int(L) + 1500, **kw)
        res[i] = q['res'].reshape(sh[1:]); used[i] = q['used'].reshape(sh[1:]); got[i] = q['got'].reshape(sh[1:])
        br[i] = (np.where(q['frost_f'] > 0, 1, 0) + np.where(q['sprite_f'] > 0, 2, 0) + np.where(q['cap_n'] > 0, 4, 0)).reshape(sh[1:])
    return (LS, AS, NS), res, used, br, got
def evals(l, st=(6, 8, 3)):
    ax, res, used, br, _ = lattice(l, st); W = res == 1
    if W.sum() < 30: return None
    s = dict(W=int(W.sum())); s['idle'] = int(W[:, :, 0].sum())
    G = W & ~W[..., :1] & ~W[..., -1:]
    up = (br & 1) == 1; dn = (br & 3) == 2
    s['gup'] = int((G & up).sum()); s['gdn'] = int((G & dn).sum()); s['gnone'] = int((G & ~up & ~dn).sum()); s['gcap'] = int((G & up & ((br & 4) == 4)).sum())
    s['hold'] = round(float(W[..., -1].any(axis=1).mean()), 3); s['Lw'] = round(float(G.any(axis=(1, 2)).mean()), 3)
    s['fuel_ok'] = round(float((G & (used <= 0.9)).sum()/max(G.sum(), 1)), 3); s['Gfrac'] = round(float(G.sum()/W.sum()), 3)
    s['score'] = float(min(s['gcap'], s['gdn']) * (1 - s['gnone']/max(1, G.sum())) * max(0.05, 1 - 4*max(0, s['Lw'] - 0.6)) * (0 if s['idle'] else 1) * (1 - s['hold'])**2 * (0.3 + s['Gfrac']))
    return s
def place_goal(r, l, want):
    P = per(l); nm = nmax(l)
    for _ in range(20):
        L = int(r.integers(P)); q0, x0 = tr(l, L, 0, 0)
        b = 'up' if (q0['frost_f'][0] > 0 and q0['sprite_f'][0] == 0) else 'dn' if (q0['sprite_f'][0] > 0 and q0['frost_f'][0] == 0) else ''
        if b != want: continue
        ks = np.where(x0[:, 0] > 430)[0]
        if not len(ks): continue
        A = int(ks[0]) + int(r.integers(0, 90)); N = int(r.integers(10, nm))
        q, xy = tr(l, L, A, N)
        if len(xy) < A + N + 20 or q['res'][0] == 2 and len(xy) < A + 60: continue
        if want == 'up' and q['cap_n'][0] == 0: continue
        oth = [tr(l, L, a, n)[1] for (a, n) in ((A, max(0, N - 8)), (A, N + 8), (A - 20, N), (A + 20, N), (A, 0), (A, nm))]
        kk = [k for k in range(A + N, len(xy)) if xy[k][0] > 1000 and inside(xy[k], 60) and all(len(ix) and np.hypot(*(ix - xy[k]).T).min() > 34 for ix in oth)]
        if not kk: continue
        k = kk[r.integers(min(len(kk), 200))]; l = dict(l); l['G'] = (float(xy[k, 0]), float(xy[k, 1])); return l
    return None
def gen(r):
    for _ in range(50):
        l = S2.gen(r) if False else None
        break
    y0 = U(r, 340, 416); v = U(r, 150, 260); F = round(U(r, 0.2, 0.5), 2)
    l = dict(ship=(90.0, y0), v0=(v, 0.0), wb=(0, 0, 1600, 756), fuel=F, margin=160.0, vmax=600.0,
             geo=[dict(p=(U(r, 260, 400), y0 + U(r, -15, 15)), r=round(U(r, 45, 90), 1), flip=round(U(r, 1.0, 1.8), 2), phase=0.0)])
    pI = (U(r, 450, 820), U(r, 40, 300)); pF = (U(r, 450, 820), U(r, 456, 716)); pS = (U(r, 700, 1120), U(r, 460, 716))
    pR = (U(r, 780, 1150), U(r, 230, 520)); pL = (U(r, 1080, 1400), U(r, 200, 560))
    if np.hypot(pS[0] - pF[0], pS[1] - pF[1]) < 170 or np.hypot(pR[0] - pL[0], pR[1] - pL[1]) < 250 or np.hypot(pS[0] - pR[0], pS[1] - pR[1]) < 160: return None
    l['planets'] = [dict(p=pI, cls=0, ab='ice'), dict(p=pF, cls=0, ab='fire'), dict(p=pS, cls=1, ab='sprite', fan=round(U(r, 140, 300), 1)),
                    dict(p=pR, cls=0, ab='frb', phase=round(U(r, 0, 3), 2)), dict(p=pL, cls=2)]
    tp = (U(r, 550, 1250), U(r, 25, 60)); aim = U(r, 95, 175) if tp[0] > pI[0] else U(r, 5, 85)
    l['turret'] = [dict(kind='tanker', p=tp, aim=round(aim, 2), reach=round(U(r, 200, 450), 1), period=300, phase=0.0)]
    P = per(l); up = []
    for L in range(0, P, 6):
        q, xy = tr(l, L, 0, 0, maxf=900)
        if q['frost_f'][0] > 0 and q['sprite_f'][0] == 0 and xy[:, 0].max() > 700: up.append(L)
    if not up: return None
    Lu = up[r.integers(len(up))]; okp = []
    for ph in np.arange(0, 5, 0.05):
        l['turret'][0]['phase'] = round(float(ph), 2)
        if tr(l, Lu, 0, 0, maxf=900)[0]['cap_n'][0] > 0: okp.append(float(ph))
    if not okp: return None
    l['turret'][0]['phase'] = round(okp[len(okp)//2], 2); return l
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, gen=0, goal=0, ev=0)
    while time.time() - t0 < secs:
        st['tries'] += 1; l = gen(r)
        if not l: continue
        st['gen'] += 1; l = place_goal(r, l, 'up' if st['gen'] % 2 else 'dn')
        if not l: continue
        st['goal'] += 1; s = evals(l)
        if not s: continue
        st['ev'] += 1
        if s['score'] > 0:
            print({k: s[k] for k in ('score', 'W', 'gup', 'gcap', 'gdn', 'gnone', 'hold', 'Lw', 'Gfrac', 'fuel_ok')}, flush=True)
            best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't132i_s3_{seed}.json', 'w'), default=float)
    print(st, 'sec', round(time.time() - t0))

# T147c 견고 국소 탐색(t147b_opt 틀): 해법 c = (L, A1, N1, gap, N2) 다섯 조작을 ±8 흔든 연속 WIN 띠 최솟값을 올리게 배치·해법을 함께 흔듦.
#  좋은 승리 = WIN + 태양풍 띠를 지남. 조건: 밀기 1·밀기 2 각각 없으면 짐, 반사판 없으면·태양풍 무효면 짐. 방치(L 24f씩) + 아이템 하나 방치(48f씩) = 위반.
# python t147c_opt.py <in.json> <out.json> <secs> [seed] [c=L,A1,N1,gap,N2]   (c 없으면 격자에서 가장 깊은 승리)
import sys, os, json, time, copy, numpy as np, sim40, t147c_g as S
from scipy.ndimage import distance_transform_edt
W_, H_ = 1600, 756; MAXF = S.MAXF; PER = S.PER
def run1(l, cs, **kw):
    cs = np.maximum(np.asarray(cs), 0); out = {}
    for L in sorted(set(int(x) for x in cs[:, 0])):
        idx = np.where(cs[:, 0] == L)[0]; c = cs[idx]; A = L + c[:, 1]; B = A + c[:, 2]; A2 = B + c[:, 3]; B2 = A2 + c[:, 4]
        q = sim40.run(l, A, B, A2=A2, B2=B2, L=L, maxf=L + MAXF, **kw)
        for k in ('res', 'wind_f', 'fuel', 'got', 'lock_f'):
            out.setdefault(k, np.zeros(len(cs), np.float64))[idx] = q[k]
    return out
D = np.arange(-8, 9)
def bands(l, c):
    P = []
    for k in range(5):
        for d in D: v = list(c); v[k] += d; v[0] %= PER; P.append(v)
    q = run1(l, P); win = (q['res'] == 1) & (q['wind_f'] > 0); fu = q['fuel']; w = []
    for k in range(5):
        wk = win[k*17:(k+1)*17].copy(); fk = fu[k*17:(k+1)*17]
        if k in (2, 4):
            for j in range(9, 17):
                if fk[j - 1] <= 1e-9: wk[j:] = False; break
        if not wk[8]: w.append(0); continue
        a = b = 8
        while a > 0 and wk[a - 1]: a -= 1
        while b < 16 and wk[b + 1]: b += 1
        w.append(b - a + 1)
    return w
def ok(l, c):
    tk = l['fuel']*60; L, A, N1, G, N2 = c
    if N1 > tk - 3 or N1 < 4 or N2 < 3 or G < 6: return False
    q = run1(l, [c, (L, A, N1, G, 0), (L, A, 0, G + N1, N2)])
    if not (q['res'][0] == 1 and q['res'][1] != 1 and q['res'][2] != 1 and q['wind_f'][0] > 0 and q['lock_f'][0] == 0): return False  # 해법은 섬광에 안 잠김
    for v in ('no_refl', 'sw_off'):
        if run1(S.variant(l, v), [c])['res'][0] == 1: return False
    return True
def viol(l, c):
    n = 0.0; BODY = {0: 40, 1: 50, 2: 62}
    for p in l['planets']:
        d = float(np.hypot(l['G'][0] - p['p'][0], l['G'][1] - p['p'][1])); n += max(0.0, BODY[p['cls']] + 45 - d)/20
    if not (60 < l['G'][0] < W_ - 60 and 60 < l['G'][1] < H_ - 60): n += 1
    Ls = list(range(0, PER, 24))
    n += sum(int(r_ == 1) for r_ in run1(l, [(L, 0, 0, 0, 0) for L in Ls])['res'])
    for _, qv in S.item_variants(l):
        n += int((run1(qv, [(L, 0, 0, 0, 0) for L in Ls[::2]])['res'] == 1).any())
    return round(n, 3)
def score(l, c, thr=-1e9):
    w = bands(l, c)
    if min(w)*3 + sum(min(x, 13) for x in w) < thr: return (-1000, -99)
    if not ok(l, c): return (-1000, -99)
    v = viol(l, c)
    pa = max(0, int(os.environ.get('AMIN', 0)) - c[1])
    P = []
    for k in range(5):
        for d in D: u_ = list(c); u_[k] += d; u_[0] %= PER; P.append(u_)
    qb = run1(l, P); qs = run1(S.variant(l, 'stgf_off'), P)
    nst = int(((qs['res'] == 1) & (qs['wind_f'] > 0) & ~((qb['res'] == 1) & (qb['wind_f'] > 0))).sum())  # 강화 → 원본이면 해법 곁에 새 승리
    pa += max(0, int(os.environ.get('NST', 8)) - nst)/2
    qt = run1(S.variant(l, 'tgf_off'), P)
    ntg = int((((qt['res'] == 1) & (qt['wind_f'] > 0)) != ((qb['res'] == 1) & (qb['wind_f'] > 0))).sum())  # 원본 TGF를 끄면 해법 곁이 달라짐
    pa += max(0, int(os.environ.get('NTG', 4)) - ntg)/4
    L, A, N1, G, N2 = c; tk = int(l['fuel']*60); ds = (6, 10, 14)
    Q = [(L, A, N1 + d, G, N2) for d in ds] + [(L, A, tk + 2, G, 0)]
    qa = run1(l, Q); qo = run1(S.variant(l, 'stgf_off'), Q[:3])
    long_ = any(qa['res'][i] != 1 and qo['res'][i] == 1 for i in range(3))  # 더 길게 밀면 강화 섬광에 잡혀 짐(원본이면 이김)
    pa += 0 if (long_ or not os.environ.get('LONG')) else 4
    pa += 4 if qa['res'][3] == 1 else 0  # 탱크 전부를 밀기 1로 써도 이기면 밀기 둘 판단 없음
    if v: return (min(w)*3 + sum(min(x, 13) for x in w) - 100*v - 6*pa, -v - pa)
    return (min(w)*3 + sum(min(x, 13) for x in w) - 6*pa, min(w) - pa)
def deepest(l, st=(36, 6, 3, 10, 3)):
    ax, o = S.lattice(l, st); W = o['res'] == 1
    good = S.goodmask(o, W) & ~W[:, :, :, :, :1] & ~W[:, :, :1] & (o['bnc'] > 0) & (o['lock'] == 0)
    good[:, :, :, 0, :] = False  # 밀기 둘이 붙으면 한 밀기
    dt = distance_transform_edt(np.pad(good, ((0, 0),)*4 + ((0, 1),)), sampling=st)[..., :-1]
    i = np.unravel_index(int(np.argmax(dt)), dt.shape)
    L, A1, N1, G, N2 = (int(ax[k][i[k]]) for k in range(5)); return [L, A1, N1, G, N2]
if __name__ == '__main__':
    l = json.load(open(sys.argv[1])); l = l[0][1] if isinstance(l, list) else l
    ANC = copy.deepcopy(l); AR = float(os.environ.get('AR', 70))
    out = sys.argv[2]; secs = float(sys.argv[3]); r = np.random.default_rng(int(sys.argv[4]) if len(sys.argv) > 4 else 0)
    c = [int(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else (None if os.environ.get('DEEP') else l.get('_c')) or deepest(l)
    def pts(q): return [p['p'] for p in q['planets']] + [q['wind'][0]['p'], q['smbh'][0]['p'], q['refl'][0]['p'], q['turret'][0]['p']]
    def anch(q):
        return all(np.hypot(p[0] - a[0], p[1] - a[1]) <= AR for p, a in zip(pts(q), pts(ANC))) and np.hypot(q['G'][0] - ANC['G'][0], q['G'][1] - ANC['G'][1]) <= 2*AR
    best = score(l, c); t0 = time.time(); it = 0; keep = (best, copy.deepcopy(l), list(c)); print('start', c, best, bands(l, c), flush=True)
    o = copy.deepcopy(l); o['_c'] = c; json.dump(o, open(out, 'w'))
    def jit(p, s): return (round(p[0] + float(r.normal(0, s)), 1), round(p[1] + float(r.normal(0, s)), 1))
    while time.time() - t0 < secs:
        it += 1; q = copy.deepcopy(l); c2 = list(c); k = int(r.integers(0, 13)); P = q['planets']
        if k < 3: P[k]['p'] = jit(P[k]['p'], float(os.environ.get('JS', 6))*(1.0 + r.random()*2))
        elif k == 3: q['smbh'][0]['p'] = jit(q['smbh'][0]['p'], 5); q['smbh'][0]['phase'] = round((q['smbh'][0]['phase'] + float(r.normal(0, 4))) % 360, 1)
        elif k == 4: q['wind'][0]['p'] = jit(q['wind'][0]['p'], 8); q['wind'][0]['ang'] = round(q['wind'][0]['ang'] + float(r.normal(0, 3)), 2)
        elif k == 5: q['G'] = jit(q['G'], 10)
        elif k == 6: q['refl'][0]['p'] = jit(q['refl'][0]['p'], 6); q['refl'][0]['ang'] = round((q['refl'][0]['ang'] + float(r.normal(0, 0.04))) % np.pi, 3)
        elif k == 7: q['fuel'] = round(min(0.75, max(0.35, q['fuel'] + float(r.normal(0, 0.03)))), 2)
        elif k == 8: q['v0'] = (round(q['v0'][0] + float(r.normal(0, 4)), 2), round(q['v0'][1] + float(r.normal(0, 4)), 2))
        elif k == 9: q['turret'][0]['phase'] = round((q['turret'][0]['phase'] + float(r.normal(0, 0.1))) % 6.0, 3)
        elif k == 10: j = int(r.integers(1, 3)); P[j]['phase'] = round(float(r.uniform(0, 4)) if r.random() < 0.3 else (P[j]['phase'] + float(r.normal(0, 0.25))) % 4.0, 3)
        elif k == 11: d_ = q['turret'][0]['dep']; d_['r'] = round(min(50, max(32, d_['r'] + float(r.normal(0, 2)))), 1)
        elif k == 12: t_ = q['turret'][0]; t_['aim'] = round(t_['aim'] + float(r.normal(0, 2)), 2)
        if k >= 7 or r.random() < 0.3:
            j = int(r.integers(0, 5)); c2[j] = max(0, c2[j] + int(r.integers(-4, 5))); c2[0] %= PER
        if not anch(q): continue
        T = float(os.environ.get('ANNEAL', 3))*(1 - (time.time() - t0)/secs)
        s = score(q, c2, best[0] - 4*T - 0.5)
        if s[0] > -1000 and (s >= best or r.random() < np.exp((s[0] - best[0])/max(T, 1e-6))):
            if s[1] > keep[0][1] or (s[1] == keep[0][1] and s[0] > keep[0][0]):
                keep = (s, copy.deepcopy(q), list(c2)); o = copy.deepcopy(q); o['_c'] = c2; json.dump(o, open(out, 'w'))
            if s > best: print(round(time.time() - t0), it, 'k', k, c2, s, flush=True)
            best, l, c = s, q, c2
    print('best', keep[0], keep[2], 'iters', it, bands(keep[1], keep[2]))

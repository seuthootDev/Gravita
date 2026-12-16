# T132i 지역 탐색(두께): python t132i_loc5.py <in.json> <out.json> <secs> <seed>  — 점수 = min(위+캡슐 깊이, 아래 깊이) 프레임, 탱크 끝 = 벽, 방치·우회 벌점
import sys, json, copy, time, numpy as np, sim33, t132i_s as S
from scipy.ndimage import distance_transform_edt
A2W = (200, 700); ST = (6, 3, 8, 2)
l0 = json.load(open(sys.argv[1])); l0 = l0[0][1] if isinstance(l0, list) else l0
secs = float(sys.argv[3]); r = np.random.default_rng(int(sys.argv[4]))
exec('def mut' + open('t132i_loc.py', encoding='utf-8').read().split('def mut')[1].split('best, bs')[0])
def depth(M):
    M = np.pad(M, ((0, 0), (0, 1), (0, 0), (0, 1)))  # N1·N2 끝 = 벽(꾹은 판단 아님)
    return float(distance_transform_edt(M, sampling=ST).max()) if M.any() else 0.0
def score(l):
    P = S.per(l)
    if any(sim33.run(l, [L], [L], L=L, maxf=L + 1500)['res'][0] == 1 for L in range(0, P, 4)): return 0, None
    ax, res, used, br = S.lattice(l, ST, A2=A2W); W = res == 1
    if W.sum() < 20: return 0, None
    up = W & ((br & 5) == 5); dn = W & ((br & 3) == 2); no = W & ((br & 3) == 0)
    s = dict(W=int(W.sum()), du=depth(up), dd=depth(dn), dn_=depth(no), none=round(float(no.sum()/W.sum()), 3), Lw=round(float(W.any(axis=(1, 2, 3)).mean()), 3),
             fuel_ok=round(float((W & (used <= 0.9)).sum()/W.sum()), 3))
    v = min(s['du'], s['dd']) * (1 - s['none']) * max(0.1, 1 - 4*max(0, s['Lw'] - 0.6)) * s['fuel_ok'] + 0.05*(s['du'] + s['dd'])
    return v, s
best, bs = score(l0); print('start', round(best, 2), bs, flush=True); cur = l0; t0 = time.time(); n = 0
while time.time() - t0 < secs:
    n += 1; q = mut(cur)
    if r.random() < .3: q = mut(q)
    if r.random() < .15: q['G'] = (q['G'][0] + r.normal(0, 15), q['G'][1] + r.normal(0, 15))
    v, s = score(q)
    if v > best:
        best, cur = v, q; print(n, round(v, 2), s, flush=True); json.dump(cur, open(sys.argv[2], 'w'), default=float)
print('n', n, 'best', best)

# T132i 지역 탐색 7(추천안 A): 아래 길 + 급유선을 아래로. 점수 = "좋은 승리"(N=0도 탱크 끝 꾹도 아닌 칸) 깊이, 급유선 효과 가산
# python t132i_loc7.py <in.json> <out.json> <secs> <seed> [tx,ty,aim]
import sys, json, copy, time, numpy as np, sim33, t132i_s as S, t132i_s3 as S3
from scipy.ndimage import distance_transform_edt
ST = (4, 4, 2); AW = (40, 640)
def dep(M): return float(distance_transform_edt(M, sampling=ST).max()) if M.any() else 0.0
def evals(l):
    P = S.per(l)
    if any(sim33.run(l, [L], [L], L=L, maxf=L + 1500)['res'][0] == 1 for L in range(0, P, 3)): return None
    lm = dict(l, margin=float(__import__('os').environ.get('MG', l['margin'])))
    ax, res, used, br, _ = S3.lattice(lm, ST, A=AW); W = res == 1
    if W.sum() < 20: return None
    G = W & ~W[..., -1:] & ~W[..., :1]; dn = (br & 3) == 2; cap = (br & 4) == 4
    s = dict(W=int(W.sum()), G=int(G.sum()), dd=dep(G & dn), dc=dep(G & dn & cap), dnc=dep(G & dn & ~cap), du=dep(G & ((br & 1) == 1)),
             Lw=round(float(G.any(axis=(1, 2)).mean()), 3), hold=round(float(W[..., -1].sum()/W.sum()), 3), fuel_ok=round(float((G & (used <= 0.9)).sum()/max(1, G.sum())), 3))
    M = G & dn; s['md'] = round(float(distance_transform_edt(M, sampling=ST)[M].mean()), 2) if M.any() else 0.0
    s['score'] = (s['dd'] + 0.5*min(s['dc'], s['dnc']) + float(__import__('os').environ.get('MDW', 0))*s['md']) * max(0.1, 1 - 4*max(0, s['Lw'] - 0.6)) * max(0.2, 1 - 3*max(0, s['hold'] - 0.15)) * s['fuel_ok']
    return s
def mut(l, r):
    q = copy.deepcopy(l); ks = __import__('os').environ.get('MUTK'); k = int(r.choice([int(x) for x in ks.split(',')])) if ks else r.integers(9)
    if k < 5:
        p = q['planets'][k]; p['p'] = (p['p'][0] + r.normal(0, 20), p['p'][1] + r.normal(0, 20))
        if p.get('ab') == 'sprite' and r.random() < .5: p['fan'] = round(p['fan'] + r.normal(0, 15), 1)
        if p.get('ab') == 'frb' and r.random() < .5: p['phase'] = round((p['phase'] + r.normal(0, .3)) % 3, 2)
    elif k == 5: q['fuel'] = round(float(np.clip(q['fuel'] + r.normal(0, .03), .2, .6)), 2)
    elif k == 6: q['v0'] = (q['v0'][0] + r.normal(0, 8), 0.0)
    elif k == 7:
        g = q['geo'][0]; g['r'] = round(float(np.clip(g['r'] + r.normal(0, 5), 40, 100)), 1); g['flip'] = round(float(np.clip(g['flip'] + r.normal(0, .08), .8, 2.0)), 2)
    else:
        t = q['turret'][0]; t['phase'] = round((t['phase'] + r.normal(0, .2)) % 5, 2); t['p'] = (float(np.clip(t['p'][0] + r.normal(0, 25), 40, 1560)), float(np.clip(t['p'][1] + r.normal(0, 15), 20, 736)))
        t['aim'] = round(t['aim'] + r.normal(0, 6), 2); t['reach'] = round(float(np.clip(t['reach'] + r.normal(0, 20), 150, 450)), 1)
    if not __import__('os').environ.get('MUTK') and r.random() < .15: q['G'] = (q['G'][0] + r.normal(0, 15), q['G'][1] + r.normal(0, 15))
    return q
if __name__ == '__main__':
    l0 = json.load(open(sys.argv[1])); l0 = l0[0][1] if isinstance(l0, list) else l0
    if len(sys.argv) > 5:
        tx, ty, aim = map(float, sys.argv[5].split(',')); l0['turret'][0].update(p=(tx, ty), aim=aim)
    secs = float(sys.argv[3]); r = np.random.default_rng(int(sys.argv[4]))
    def score(l):
        s = evals(l); return (s['score'], s) if s else (0, None)
    best, bs = score(l0); print('start', round(best, 2), bs, flush=True); cur = l0; t0 = time.time(); n = 0
    while time.time() - t0 < secs:
        n += 1; q = mut(cur, r)
        if r.random() < .3: q = mut(q, r)
        v, s = score(q)
        if v > best: best, cur = v, q; print(n, round(v, 2), s, flush=True); json.dump(cur, open(sys.argv[2], 'w'), default=float)
    print('n', n, 'best', best)

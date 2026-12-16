# T132i 지역 탐색 8: loc7 점수 × 기믹 효과(얼음·FRB·급유선 끄면 좋은 승리가 바뀌는 비율). 방치는 모든 L.
# MG=30 python t132i_loc8.py <in.json> <out.json> <secs> <seed>
import sys, os, json, time, numpy as np, sim33, t132i_s as S, t132i_s3 as S3, t132i_loc7 as L7
RS = (8, 8, 3)
def goodlat(l, st):
    lm = dict(l, margin=float(os.environ.get('MG', l['margin']))); ax, res, used, br, _ = S3.lattice(lm, st, A=L7.AW); W = res == 1; return W & ~W[..., -1:] & ~W[..., :1]
def evals(l, cut=0):
    P = S.per(l)
    if any(sim33.run(l, [L], [L], L=L, maxf=L + 1500)['res'][0] == 1 for L in range(P)): return None
    s = L7.evals(l)
    if not s or s['score'] < cut: return s
    G = goodlat(l, RS); rel = {}
    for what in ('ice', 'frb', 'tanker'):
        G2 = goodlat(S.without(l, what), RS); rel[what] = round(float((G2 ^ G).sum()/max(1, G.sum())), 3)
    s['rel'] = rel; s['score'] *= np.prod([min(1.0, 0.25 + v/float(os.environ.get('RT', 0.2))) for v in rel.values()]) * (1 + float(os.environ.get('TW', 0))*min(rel['tanker'], 0.3)) * (1 if s['dd'] >= 8 else 0.3)
    return s
if __name__ == '__main__':
    l0 = json.load(open(sys.argv[1])); secs = float(sys.argv[3]); r = np.random.default_rng(int(sys.argv[4]))
    def score(l, cut=0):
        s = evals(l, cut); return (s['score'] if s and 'rel' in s else 0, s)
    best, bs = score(l0); print('start', round(best, 2), bs, flush=True); cur = l0; t0 = time.time(); n = 0
    while time.time() - t0 < secs:
        n += 1; q = L7.mut(cur, r)
        if r.random() < .3: q = L7.mut(q, r)
        v, s = score(q, best)
        if v > best: best, cur = v, q; print(n, round(v, 2), s, flush=True); json.dump(cur, open(sys.argv[2], 'w'), default=float)
    print('n', n, 'best', best)

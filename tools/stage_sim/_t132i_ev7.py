# 밀기 하나 마감 표: python _t132i_ev7.py <lay.json> — 좋은 승리, 방치, 기믹 끔 비교
import sys, json, numpy as np, sim33, t132i_s as S, t132i_loc7 as L7, t132i_s3 as S3
l = json.load(open(sys.argv[1])); P = S.per(l)
def lat(l):
    ax, res, used, br, got = S3.lattice(l, L7.ST, A=L7.AW); W = res == 1; return W, W & ~W[..., -1:] & ~W[..., :1], br, used
W, G, br, used = lat(l)
print('P', P, 'W', int(W.sum()), 'G', int(G.sum()), 'hold-win share', round(float(W[..., -1].sum()/W.sum()), 3), 'Lw', round(float(G.any(axis=(1, 2)).mean()), 3), 'up G', int((G & ((br & 1) == 1)).sum()), 'cap G', int((G & ((br & 4) == 4)).sum()), 'fuel<=.9', round(float((G & (used <= .9)).sum()/G.sum()), 3))
print('idle L', [L for L in range(P) if sim33.run(l, [L], [L], L=L, maxf=L + 1500)['res'][0] == 1])
for what in ('geo', 'ice', 'fire', 'sprite', 'frb', 'tanker'):
    q = S.without(l, what) if what != 'geo' else json.loads(json.dumps(l))
    if what == 'geo': q['geo'][0]['r'] = 0.01
    W2, G2, _, _ = lat(q)
    print('no', what, 'W x', round(W2.sum()/W.sum(), 2), 'G x', round(G2.sum()/max(1, G.sum()), 2), 'G changed', round((G2 ^ G).sum()/max(1, G.sum()), 2), flush=True)

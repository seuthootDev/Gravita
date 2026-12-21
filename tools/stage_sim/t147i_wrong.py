# T147i 틀린 요소(● 가속 반사판 · ▲ 캐링턴) 자리: 넓은 밀기 둘 표본에서 WIN 0인 것만. python t147i_wrong.py <secs>
import sys, json, time, math, numpy as np, t147i_g as g
c = json.load(open('t147i_c.json')); l = c['l']; S = c['S']; r = np.random.default_rng(3); T = int(round(l['fuel']*60)); m = 500
def X_(m, st, r): h = m//2; I = lambda a, b, n: r.integers(max(0, a), b, n); return [np.arange(0, 3600, st), np.r_[I(0, 200, h), I(S[1]-45, S[1]+60, h)], I(0, T+1, m), np.r_[I(0, 320, h), I(S[3]-70, S[3]+70, h)], I(0, T+1, m)]
def wins(k, e, X):
    n = 0; l2 = dict(l, **{'refl' if k == 0 else 'geo': [e]})
    for q in np.array_split(X[0], max(1, len(X[0])*len(X[1])//60000)): n += int((g.go(l2, g.fl_([q]+X[1:]), 0)['res'] == 1).sum())
    return n
if __name__ == '__main__':
    X = X_(m, 75, r); XB = X_(2400, 25, r); w = l['W']['p']; t0 = time.time(); got = {0: [], 1: []}
    ob = [p['p'] for p in l['planets']] + [l['O'], l['G']]
    while time.time() - t0 < float(sys.argv[1]) and min(len(got[0]), len(got[1])) < 6:
        k = 0 if len(got[0]) <= len(got[1]) else 1; a, d = r.uniform(0, 6.283), r.uniform(60, 240) if k == 0 else r.uniform(100, 330); p = (round(w[0] + d*math.cos(a), 1), round(w[1] + d*math.sin(a), 1)); R = 0 if k == 0 else round(r.uniform(85, 120))
        if not (60 + R < p[0] < 1540 - R and 60 + R*.6 < p[1] < 696 - R*.6) or not all(math.dist(p, o) > (100 if k == 0 else R + 62) for o in ob): continue
        e = dict(p=p, ang=round(r.uniform(0, math.pi), 4), len=round(r.uniform(110, 150)), boost=True) if k == 0 else dict(p=p, r=R, flip=2.0, phase=round(r.uniform(0, 5), 2), strong=True)
        if wins(k, e, X) or wins(k, e, XB): continue
        got[k].append(e); print(k, round(d), e, flush=True)
    json.dump(got, open('t147i_wr.json', 'w'))

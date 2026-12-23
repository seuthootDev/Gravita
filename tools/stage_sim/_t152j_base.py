# T152j: 출발 <= 300f 기본 해법 찾기(C22) — 별(850,474) 안 먹는 승리 중 띠 넓은 것
import numpy as np, t152j_lay as Y, t152j_g as g
G = g.g; l0, S, R = Y.load(); L = dict(Y.full(l0, R), star=(850.0, 474.0)); PER = 480
def win(lx, got=None):
    def f(X):
        q = Y.go(lx, X, 1500); w = q['res'] == 1
        return w if got is None else w & (q['got'] == got)
    return f
def bands(lx, v, got=None):
    k, i = G.KI; P = np.tile(np.array(v, int), (len(k), 1)); d = G.BD[i]; P[np.arange(len(k)), k] += d; mv = (k == 1) | (k == 2); P[mv, 3] -= d[mv]; bad = (P[:, 1:] < 0).any(1); P[:, 1:] = np.maximum(P[:, 1:], 0); P[:, 0] %= PER
    h = (win(lx, got)(P.T) & ~bad).reshape(5, 19); out = []
    for r in h[:3]:
        a = b = 9
        while r[9] and a > 0 and r[a-1]: a -= 1
        while r[9] and b < 18 and r[b+1]: b += 1
        out.append(int(b-a+1) if r[9] else 0)
    return out
X = [np.arange(0, 301, 2)] + [np.repeat(np.arange(0, 150, 3), 37), np.tile(np.arange(1, 38), 50), np.full(1850, 600), np.zeros(1850, int)]
F = G.fl_(X); q = Y.go(L, F, 1500); w = (q['res'] == 1) & ~q['got'].astype(bool); V = np.stack(F, 1)[w]; print('wins no star', len(V), 'L', np.unique(V[:, 0])[:60])
sc = np.array([(np.abs(V[:, :3] - v[:3]) <= (8, 8, 6)).all(1).sum() for v in V]); o = np.argsort(-sc)[:25]
B = sorted(((min(b), sum(b), b, V[i].tolist()) for i in o for b in [bands(L, V[i].tolist(), False)]), key=lambda z: (-z[0], -z[1]))
for z in B[:6]: print(z)

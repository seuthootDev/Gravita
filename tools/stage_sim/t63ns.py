# T63(나) 폭풍 자리: Goal 후보마다 고정 폭풍(r40)을 놓아 이기는 길 일부를 막는 자리를 찾는다.
import sys, json, numpy as np
import t63n as T
from sim9 import HB, HULL_R, REACH
X, Y, al, o = T.traces()
G_ALL = json.load(open('t63n_goals.json')); pick = [tuple(map(int, a.split(','))) for a in sys.argv[1:]]
goals = [g for g in G_ALL if (g[2], g[3]) in pick]
SR = 40 * HB + HULL_R; GR = 26 + REACH
out = []
for best0, nw, gx, gy, _ in goals:
    tg = T.first_hit(X, Y, al, (gx, gy), GR); W0 = tg < 10**6
    idx = np.where(W0)[0]; fm = int(tg[W0].max()) + 1
    Xs, Ys = X[:fm, idx], Y[:fm, idx]
    for sx in range(300, 1113, 16):
        for sy in range(40, 610, 16):
            if T.bad_zone((sx, sy)) and sy > 470: continue
            if np.hypot(sx - 697, sy - 317) < 100 + 20 + 40 + 30 or np.hypot(sx - gx, sy - gy) < 90 or np.hypot(sx - 258, sy - 255) < 62 + 60: continue
            ts = np.full(len(tg), 10**6); ts[idx] = T.first_hit(Xs, Ys, np.ones_like(Xs, bool), (sx, sy), SR)
            tg2 = np.where(ts < tg, 10**6, tg); W, best, hold = T.score(tg2)
            k = 1 - W.sum() / W0.sum()
            if best < 70 or k < 0.15 or k > 0.5: continue
            # 막힌 쪽이 긴 쪽인지 짧은 쪽인지: 같은 A2에서 막힌 길이의 평균 순위
            kill = W0 & ~W
            side = []
            for a in np.unique(T.A2[kill]):
                m = (T.A2 == a) & W0 & (T.Ln != 999)
                if m.sum() < 2: continue
                ls = T.Ln[m]; kl = T.Ln[m & kill]
                side.append(((kl.mean() - ls.min()) / max(1, ls.max() - ls.min())) if len(kl) else 0.5)
            out.append((round(k, 2), best, int(W.sum()), gx, gy, sx, sy, round(float(np.mean(side)), 2) if side else -1))
out.sort(key=lambda r: (-r[1], -r[2]))
print(len(out)); [print(r) for r in out[:40]]
json.dump(out, open('t63n_storms.json', 'w'))

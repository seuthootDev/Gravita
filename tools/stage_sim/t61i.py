# T61 후보 거르기: t61s HIT마다 Goal 칸 하나로 기본(아이템 없음) vs 태양 아이템(약화·강화·역중력)·보호막의 창·길이 폭.
# 창 = good L(길이 연속 30 또는 꾹) 순환 최장, 길이 폭 = L마다 WIN 길이 수의 최댓값. 보호막 = 폭풍이 못 죽임(한 번 스침 가정).
# python t61i.py <jsonl...>   (출력: 지름길 비율 높은 순)
import sys, json, numpy as np
from t61s import traj, storm_die, cyc
from sim9 import REACH


def win_mat(lay, G, step=1, item=None, no_storm=False):
    st = lay['storm'][0]; per = int(round(2 * np.pi / abs(st['orbit'][3]) * 60)); Ls = np.arange(0, per, step)
    l2 = dict(lay, sun=[dict(lay['sun'][0], item=item)]) if item else lay
    F = int(round(lay['fuel'] * 60)); lens = np.arange(0, F + 1)
    X, Y, VX, VY, alive, o = traj(l2, lens)
    d = np.hypot(X - G[0], Y - G[1]) < 26 + REACH
    hit = d & alive; arr = np.where(hit.any(0), np.argmax(hit, 0), 10**9)
    dt = np.full((len(Ls), len(lens)), 10**9) if no_storm else storm_die(X, Y, VX, VY, alive, st, Ls)
    return arr[None, :] < dt, Ls, lens


def summary(W, Ls, step=1):
    if not W.any(): return 0, 0, 0
    need = 30; cnt = np.zeros(len(Ls), int); run = np.zeros(len(Ls), bool)
    for j in range(W.shape[1]):
        cnt = np.where(W[:, j], cnt + 1, 0); run |= cnt >= need
    good = run | W[:, -1]
    w, _ = cyc(good)
    return w * step, int(W.sum(1).max()), int(W.any(1).sum() * step)


if __name__ == '__main__':
    rows = []
    for fn in sys.argv[1:]:
        for line in open(fn):
            h = json.loads(line); lay = h['lay']; lay['ship'] = tuple(lay['ship'])
            for b in h['best'][:1]:
                G = b[3]; lay2 = dict(lay, G=tuple(G))
                W, Ls, lens = win_mat(lay2, G, 2)
                base = summary(W, Ls, 2)
                out = dict(base=base)
                for it in ('gravity_down', 'gravity_up', 'gravity_invert'):
                    Wi, _, _ = win_mat(lay2, G, 2, item=it); out[it] = summary(Wi, Ls, 2)
                Ws, _, _ = win_mat(lay2, G, 2, no_storm=True); out['shield'] = summary(Ws, Ls, 2)
                per = len(Ls) * 2
                best = max(((k, max(v[0] / max(1, base[0]), v[1] / max(1, base[1]))) for k, v in out.items() if k != 'base' and v[0] >= 60), key=lambda t: t[1], default=('-', 0))
                rows.append((best[1], best[0], per, out, lay, G))
    rows.sort(key=lambda r: -r[0] if r[1] != 'shield' else -r[0] / 10)
    for r in rows[:25]:
        print(round(r[0], 2), r[1], r[2], r[3], json.dumps(r[4]), r[5])

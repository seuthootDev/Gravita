# T115 포대 배치 무작위 탐색: 레이저 = 길 위 점 P1과 문 앞 점 P2를 잇는 선(포대는 P1 쪽 바깥), 봉인탄 = 정거장 뒤 길 점 P3를 각 th로 가로지름.
#  조건: 창 60~WLMAX · 레이저 무효 창 +30 또는 WIN ×1.3 · 봉인 무효 WIN ×SHR 이상 · 방치·꾹 0. 출력 = 점수 줄 + json.
import os, sys, json, time, numpy as np
import sim28 as S
import t115t as T
from t115x import LAY, traces
WLMAX = int(os.environ.get('WLMAX', 190)); SHR = float(os.environ.get('SHR', 1.25))
T.Ls = np.arange(0, 240, 10); T.N1s = np.arange(0, 46, 5); T.N2s = np.arange(0, 46, 5); T.STL = 10
X, Y, *_ = traces(LAY, [(0, 30, 0, 30)])[0]
P = np.c_[X, Y]


def build(rng):
    lay = json.loads(json.dumps(LAY)); lay.pop('turret', None)
    rail_i = [i for i in range(len(P)) if 250 < P[i, 0] < 680 and P[i, 1] > 560]
    late_i = [i for i in range(len(P)) if np.hypot(P[i, 0] - lay['G'][0], P[i, 1] - lay['G'][1]) < 220 and np.hypot(P[i, 0] - lay['G'][0], P[i, 1] - lay['G'][1]) > 70]
    post_i = [i for i in range(len(P)) if 760 < P[i, 0] < 960 and np.hypot(*(P[i] - lay['planets'][0]['p'])) > 110]
    p1 = P[rng.choice(rail_i)]; p2 = P[rng.choice(late_i)]
    d = (p2 - p1)/np.hypot(*(p2 - p1)); back = rng.uniform(60, 160)
    t0 = p1 - d*back
    lay['turret'] = [dict(p=[round(float(t0[0])), round(float(t0[1]))], kind='laser', aim=round(float(np.degrees(np.arctan2(d[1], d[0]))), 2),
                          reach=round(float(back + np.hypot(*(p2 - p1)) + rng.uniform(20, 120))), period=240, phase=0.0)]
    p3 = P[rng.choice(post_i)]; th = rng.uniform(0, 2*np.pi); dist = rng.uniform(90, 300)
    u = np.array([np.cos(th), np.sin(th)]); t1 = p3 - u*dist
    lay['turret'].append(dict(p=[round(float(t1[0])), round(float(t1[1]))], kind='shell', aim=round(float(np.degrees(th)), 2),
                              reach=round(float(dist + rng.uniform(40, 200))), period=240, phase=round(int(rng.integers(0, 240))/60, 4)))
    return lay


def body_ok(lay):
    for t in lay['turret']:
        x, y = t['p']
        if not (20 < x < lay['wb'][2] - 20 and 20 < y < lay['wb'][3] - 20): return False
        for p in lay['planets']:
            if np.hypot(x - p['p'][0], y - p['p'][1]) < S.PLANET[p['cls']][0] + 40: return False
        if np.min(np.hypot(P[:, 0] - x, P[:, 1] - y)) < 45: return False
        # 빔·탄 길이 행성 몸체를 지나지 않음
        a = np.radians(t['aim']); u = np.array([np.cos(a), np.sin(a)])
        for p in lay['planets']:
            v = np.array(p['p']) - np.array([x, y]); al = np.clip(v @ u, 0, t['reach'])
            if np.hypot(*(v - u*al)) < S.PLANET[p['cls']][0] + 15: return False
    return True


import io, contextlib
def quiet(lay):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        W, R = T.summary(lay); Wl, _ = T.summary(T.with_item(lay, 'turret', 0, 'ability_off')); Ws, _ = T.summary(T.with_item(lay, 'turret', 1, 'ability_off'))
    return W, Wl, Ws


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[2])); t0 = time.time(); k = 0
    while time.time() - t0 < float(sys.argv[1]):
        lay = build(rng)
        if not body_ok(lay): continue
        k += 1
        W, Wl, Ws = quiet(lay)
        wl = T.circ(W.any((1, 2, 3)))*10; wll = T.circ(Wl.any((1, 2, 3)))*10
        n, nl, ns = int(W.sum()), int(Wl.sum()), int(Ws.sum())
        if n == 0 or W[:, 0, :, 0].any() or W[:, -1, 0, -1].any(): continue
        if not (60 <= wl <= WLMAX): continue
        if not (wll >= wl + 30 or nl >= 1.3*n): continue
        if ns < SHR*n: continue
        print(json.dumps(dict(wl=wl, wll=wll, n=n, nl=nl, ns=ns, turret=lay['turret'])), flush=True)
    print('tried', k)

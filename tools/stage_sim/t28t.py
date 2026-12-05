# T28 Stage 15 탐색 7 (2차 바퀴): '펄서 두 번 지나기' 고원(plateau) 구조.
# 출발 → (꾹) 펄서 옆을 꺼진 동안 지남(곧게) → 반사판 → 돌아오며 펄서 옆을 켜진 동안 지남(휨) → 정거장 → Large 행성 옆 → Goal.
# 펄서 끔 = 둘째 통과에서 안 휨, 늘 켜짐 = 첫 통과에서 휨 → 둘 다 줄을 벗어난다. 경사(ramp) 대신 고원을 노려 출발 L 창을 넓힌다.
# 정거장·행성은 '맞는 L*' 궤적 위에 Stage 13 핵심(정거장 → 행성 오프셋 (435,-40))을 진행 방향으로 돌려 놓는다. 평가 = t28o.score.
# 사용: python t28t.py <seed> <n>
import sys, time, numpy as np, sim11 as S
from t28o import score, rect_dist

D13 = np.arctan2(-40.0, 60.0); OFF13 = np.array([435.0, -40.0])


def unit(a): return np.array([np.cos(a), np.sin(a)])


def rot(v, a): c, s = np.cos(a), np.sin(a); return np.array([c*v[0]-s*v[1], s*v[0]+c*v[1]])


def traj(lay, L, N, maxf=900):
    o = S.run(lay, [L], [L+N], L=L, maxf=L+maxf, trace=True)
    X = np.array([t[0][0] for t in o['tr']]); Y = np.array([t[1][0] for t in o['tr']])
    VX = np.array([t[2][0] for t in o['tr']]); VY = np.array([t[3][0] for t in o['tr']])
    return o, X, Y, VX, VY


def gen(rng):
    while True:
        sp = rng.uniform(50, 85); fuel = 1.5; F = 90
        Sp = np.array([rng.uniform(80, 1070), rng.uniform(80, 560)])
        if (Sp[0] < 380 and Sp[1] < 110) or rect_dist(Sp[0], Sp[1], 688, 480, 1128, 632) < 40: continue
        din = unit(rng.uniform(-np.pi, np.pi)); d1 = rng.uniform(220, 480); R = Sp + din*d1
        if not (60 < R[0] < 1090 and 40 < R[1] < 600) or rect_dist(R[0], R[1], 688, 480, 1128, 632) < 20: continue
        g = rng.choice([-1, 1])*rng.uniform(0.3, 0.8); rdir = rot(-din, g)
        n0 = rdir - din; rang = float(np.arctan2(n0[1], n0[0]) + np.pi/2)
        s2 = rng.uniform(0.35, 0.8)*d1; h2 = rng.uniform(75, 140)*rng.choice([-1, 1])
        Q = R + rdir*s2 + np.array([-rdir[1], rdir[0]])*h2
        # 첫 통과 거리(나가는 길 선분까지)
        tt = np.clip(np.dot(Q-Sp, din), 0, d1); h1 = np.hypot(*(Q - (Sp + din*tt)))
        if h1 < 60 or not (50 < Q[0] < 1100 and 50 < Q[1] < 600) or rect_dist(Q[0], Q[1], 688, 480, 1128, 632) < 40: continue
        on = float(rng.choice([1.0, 1.5])); off = float(rng.choice([1.5, 2.0])); on_f = int(on*60); per = on_f + int(off*60)
        base = dict(margin=10, ship=(round(Sp[0]), round(Sp[1])), v0=(round(sp*din[0]), round(sp*din[1])), fuel=fuel,
                    pulsar=[dict(p=(round(Q[0]), round(Q[1])), on=on, off=off, phase=0.0)],
                    refl=[dict(p=(round(R[0]), round(R[1])), ang=round(rang, 2), len=float(rng.choice([180, 220, 260])))])
        o0 = S.run(base, [0], [F], L=0, maxf=700, trace=True, pulsar_on_flag=False)
        X = np.array([t[0][0] for t in o0['tr']]); Y = np.array([t[1][0] for t in o0['tr']])
        if o0['bounces'][0] < 1: continue
        dq = np.hypot(X-Q[0], Y-Q[1]); VX = np.array([t[2][0] for t in o0['tr']]); VY = np.array([t[3][0] for t in o0['tr']])
        bf = int(np.nonzero(np.diff(np.sign(VX*din[0]+VY*din[1])) != 0)[0][0]) if (np.diff(np.sign(VX*din[0]+VY*din[1])) != 0).any() else None
        if bf is None or bf+40 >= len(dq): continue
        t1 = int(np.argmin(dq[:bf])); t2 = bf + int(np.argmin(dq[bf:]))
        if t2 - bf < 15 or dq[t2] > 180: continue
        # L*: 첫 통과 ±25 꺼짐, 둘째 통과 ±25 켜짐
        good = [L for L in range(per) if all(((L+f) % per) >= on_f for f in range(t1-25, t1+26)) and all(((L+f) % per) < on_f for f in range(t2-25, t2+26))]
        if not good: continue
        Ls = good[len(good)//2]
        o, X, Y, VX, VY = traj(base, Ls, F)
        k = t2 + int(rng.integers(30, 80))
        if o['res'][0] != 0 and o['fr'][0] <= k + 5: continue
        if k >= len(X): continue
        C = np.array([X[k], Y[k]]); a = np.arctan2(VY[k], VX[k]); P = C + rot(OFF13, a - D13)
        if not (120 < P[0] < 1030 and 100 < P[1] < 540) or rect_dist(P[0], P[1], 688, 480, 1128, 632) < 120 or rect_dist(P[0], P[1], 0, 0, 380, 110) < 60: continue
        if np.hypot(*(P-Q)) < 300 or np.hypot(*(P-R)) < 150 or np.hypot(*(P-Sp)) < 300: continue
        if np.hypot(*(C-Q)) < 60 or not (40 < C[0] < 1110 and 40 < C[1] < 600): continue
        lay = dict(base, charger=[(round(C[0]), round(C[1]))], planets=[dict(p=(round(P[0]), round(P[1])), cls=2)], _L=Ls, _ng=len(good))
        return lay


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); n = int(sys.argv[2]); t0 = time.time(); k = 0
    for i in range(n):
        if time.time() - t0 > 240: break
        lay = gen(rng); s = score(lay); k += 1
        if s and s[0][1] >= 6: print('HIT', s[0][0], s, lay, flush=True)
    print('time', round(time.time()-t0, 1), 'n', k, flush=True)

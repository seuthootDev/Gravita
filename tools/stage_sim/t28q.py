# T28 Stage 15 탐색 6 (2차 바퀴): t28p를 '거꾸로 짓기'로. 펄서가 앞 구간을 L(박자)에 따라 β(L)만큼 휘게 하고,
# β가 한가운데인 L*의 길이 판 중심에 닿게 앞 구간을 옮긴 뒤, 그 방향을 Stage 13의 줄(정거장 → Large 행성)로 꺾도록 판 각도를 정한다.
# 펄서 끔(β=0)·늘 켜짐(β 최대)은 줄에서 벗어난다(13의 각도 허용 ≈ ±0.07 rad). 평가 = t28o.score. 사용: python t28q.py <seed> <n>
import sys, time, numpy as np, sim11 as S
from t28o import score, rect_dist

D13 = np.arctan2(-40.0, 60.0)


def unit(a): return np.array([np.cos(a), np.sin(a)])


def bend(din, sp, Q0, pu, rin, fuel):
    per = int(round((pu['on']+pu['off'])*60)); F = int(round(fuel*60)); Ls = np.arange(0, per, 3)
    lay = dict(margin=2000, ship=(0, 0), v0=(sp*din[0], sp*din[1]), fuel=fuel, pulsar=[dict(pu, p=tuple(Q0))])
    out = []
    for L in Ls:
        o = S.run(lay, [L], [L+F], L=int(L), maxf=int(L)+900, trace=True)
        X = np.array([t[0][0] for t in o['tr']]); Y = np.array([t[1][0] for t in o['tr']])
        k = np.nonzero(np.hypot(X, Y) >= rin)[0]
        if not len(k) or (o['res'][0] != 0 and o['fr'][0] <= k[0]): return None
        i = k[0]; out.append((L, np.arctan2(Y[i]-Y[i-1], X[i]-X[i-1]), X[i], Y[i]))
    return out


def gen(rng):
    while True:
        din = unit(rng.uniform(-np.pi, np.pi)); sp = rng.uniform(45, 85); fuel = float(rng.choice([1.25, 1.5]))
        rin = rng.uniform(180, 330); t = rng.uniform(0.3, 0.8); side = rng.choice([-1, 1])*rng.uniform(140, 250)
        Q0 = din*rin*t + np.array([-din[1], din[0]])*side
        pu = dict(on=float(rng.choice([1.0, 1.5])), off=float(rng.choice([1.5, 2.0])), phase=0.0)
        a0 = np.arctan2(din[1], din[0])
        # 판·정거장·행성 자리를 먼저 확인(싸게)
        dy = rng.uniform(0, 110); C = np.array([409.0 + rng.uniform(-60, 30), 234.0 + dy]); P = (round(C[0]+435), round(C[1]-40))
        dout = unit(D13 + rng.uniform(-0.1, 0.1)); R = C - dout*rng.uniform(110, 220)
        if not (70 < R[0] < 1080 and 70 < R[1] < 580): continue
        Sx = R - din*rin  # 대략 위치로 미리 거르기
        if not (40 < Sx[0] < 1110 and 40 < Sx[1] < 600): continue
        b = bend(din, sp, Q0, pu, rin, fuel)
        if b is None: continue
        ang = np.unwrap([x[1] for x in b]) - a0
        if not 0.3 <= ang.max() - ang.min() <= 0.75: continue
        mid = (ang.max() + ang.min())/2; j = int(np.argmin(abs(ang - mid)))
        sh = R - np.array([b[j][2], b[j][3]]); Sp = sh; Q = Q0 + sh
        if not (60 < Sp[0] < 1090 and 60 < Sp[1] < 560) or (Sp[0] < 380 and Sp[1] < 110) or rect_dist(Sp[0], Sp[1], 688, 480, 1128, 632) < 40: continue
        if not (50 < Q[0] < 1100 and 50 < Q[1] < 600) or rect_dist(Q[0], Q[1], 688, 480, 1128, 632) < 40 or rect_dist(Q[0], Q[1], 0, 0, 380, 110) < 30: continue
        if np.hypot(*(Q - np.array(P))) < 320 or np.hypot(*(Q - C)) < 80: continue
        u = unit(b[j][1]); n0 = dout - u
        if np.hypot(*n0) < 0.6: continue
        rang = float(np.arctan2(n0[1], n0[0]) + np.pi/2)
        return dict(margin=10, ship=(round(Sp[0]), round(Sp[1])), v0=(round(sp*din[0]), round(sp*din[1])), fuel=fuel,
                    pulsar=[dict(pu, p=(round(Q[0]), round(Q[1])))],
                    refl=[dict(p=(round(R[0]), round(R[1])), ang=round(rang, 2), len=float(rng.choice([160, 200, 240])))],
                    charger=[(round(C[0]), round(C[1]))], planets=[dict(p=P, cls=2)], _Lstar=int(b[j][0]), _span=round(float(ang.max()-ang.min()), 2))


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); n = int(sys.argv[2]); t0 = time.time(); k = 0
    for i in range(n):
        if time.time() - t0 > 240: break
        lay = gen(rng); s = score(lay); k += 1
        if s and s[0][1] >= 6: print('HIT', s[0][0], s, lay, flush=True)
    print('time', round(time.time()-t0, 1), 'n', k, flush=True)

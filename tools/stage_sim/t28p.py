# T28 Stage 15 탐색 5 (2차 바퀴, stage15.md 추천 1): Stage 13 핵심(정거장 → Large 행성 → Goal 줄)을 그대로 두고,
# 그 앞에 반사판을 둔다. 출발 → (꾹) 펄서 옆을 지나 판에 튕김 → 13의 줄(정거장 → 행성 옆) → Goal.
# 판 각도는 '펄서 없는 직선'이 13의 줄에서 벗어나게 일부러 틀어 둔다(펄서가 박자로 휘어 줘야 줄을 탐).
# 평가는 t28o.score(나쁜 칸 = 정거장 끔·펄서 끔·늘 켜짐·반사판 끔·중력 끔). 사용: python t28p.py <seed> <n>
import sys, time, numpy as np
from t28o import score, rect_dist

D13 = np.array([60.0, -40.0]) / np.hypot(60, 40)


def unit(a): return np.array([np.cos(a), np.sin(a)])


def gen(rng):
    while True:
        dy = rng.uniform(0, 110)
        C = np.array([409.0, 234.0 + dy]); P = (844, round(194 + dy))
        dout = unit(np.arctan2(D13[1], D13[0]) + rng.uniform(-0.12, 0.12))
        R = C - dout * rng.uniform(110, 230)
        if not (70 < R[0] < 1080 and 70 < R[1] < 580): continue
        ain = rng.uniform(-np.pi, np.pi); din = unit(ain)
        S = R - din * rng.uniform(170, 330)
        if not (60 < S[0] < 1090 and 60 < S[1] < 560) or (S[0] < 380 and S[1] < 110) or rect_dist(S[0], S[1], 688, 480, 1128, 632) < 40: continue
        n0 = dout - din
        if np.hypot(*n0) < 0.6: continue  # 너무 스치는 반사 제외
        rang = float(np.arctan2(n0[1], n0[0]) + np.pi/2 + rng.choice([-1, 1]) * rng.uniform(0.07, 0.28))
        rl = float(rng.choice([140, 180, 220]))
        t = rng.uniform(0.3, 0.85); side = rng.choice([-1, 1]) * rng.uniform(90, 210)
        Q = S + (R - S) * t + np.array([-din[1], din[0]]) * side
        if not (50 < Q[0] < 1100 and 50 < Q[1] < 600) or rect_dist(Q[0], Q[1], 688, 480, 1128, 632) < 40 or rect_dist(Q[0], Q[1], 0, 0, 380, 110) < 30: continue
        if np.hypot(*(Q - np.array(P))) < 320 or np.hypot(*(Q - C)) < 80: continue
        sp = rng.uniform(45, 80)
        return dict(margin=10, ship=(round(S[0]), round(S[1])), v0=(round(sp*din[0]), round(sp*din[1])), fuel=float(rng.choice([1.25, 1.5])),
                    pulsar=[dict(p=(round(Q[0]), round(Q[1])), on=float(rng.choice([1.0, 1.5])), off=float(rng.choice([1.5, 2.0])), phase=0.0)],
                    refl=[dict(p=(round(R[0]), round(R[1])), ang=round(rang, 2), len=rl)], charger=[(round(C[0]), round(C[1]))],
                    planets=[dict(p=P, cls=2)])


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); n = int(sys.argv[2]); t0 = time.time(); k = 0
    for i in range(n):
        if time.time() - t0 > 250: break
        lay = gen(rng); s = score(lay); k += 1
        if s and s[0][1] >= 6: print('HIT', s[0][0], s, lay, flush=True)
    print('time', round(time.time()-t0, 1), 'n', k, flush=True)

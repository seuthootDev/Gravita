# T86 구간 2(맞바람 띠 + 진입 원) 탐색. 구간 1 = t86 배치 A(블루 + 자이언트 + TGF, env T86 json)는 고정.
#  TGF를 돈 뒤 기준 경로(L 120, N1 = 꾹)는 속도 상한에 걸려 N1 ≥ 45면 모두 같다 → 그 길 위에 맞바람 띠를 두고
#  띠 너머 칸에서 "출발 때 N1만 밀고(덜 밀어 연료를 남김) 둘째 추진 A2(연료가 다할 때까지)"만 닿는 칸을 찾는다.
#  좋은 칸: 둘째 추진 WIN 계획 수 많음, 둘째 없음(꾹 포함) 0, 바람 끔에서 꾹(N1 = NF) WIN(= 능력 무효 지름길).
#  사용: python t86b.py <seed> <수>   env FUELS(기본 "1.6,1.8,2.0")
import os, sys, json, time, numpy as np
from sim19 import run
from t86g import with_L, NX, NY, C, WB

BASE = json.loads(os.environ['T86']); L0 = 120


def plans(NF):
    N1, A2 = [], []
    for n in range(21, NF, 4):
        N1.append(n); A2.append(-1)
        for a in range(n + 3, 520, 6):
            N1.append(n); A2.append(a)
    N1.append(NF); A2.append(-1)
    return np.array(N1), np.array(A2)


def vis(lay, N1, A2):
    a2 = np.where(A2 < 0, 5000, A2)
    o = run(dict(with_L(lay, L0), G=None, star=None), np.zeros(len(N1), int), N1, A2=a2, B2=a2 + 900, L=0, maxf=1100, trace=True)
    V = np.zeros((len(N1), NX*NY), bool); dead = o['fr']
    for k, (x, y, *_) in enumerate(o['tr']):
        alive = (dead == 0) | (k < dead - 1)
        ins = alive & (x >= 0) & (x < NX*C) & (y >= 0) & (y < NY*C)
        idx = np.where(ins)[0]
        V[idx, (y[idx] // C).astype(int)*NX + (x[idx] // C).astype(int)] = True
    return V


def disk(V, k=int(os.environ.get('DK', 2))):
    """칸 방문 → 진입 원(반경 ≈ k칸) 닿음: 원 모양 팽창."""
    V3 = V.reshape(len(V), NY, NX); out = V3.copy()
    for dy in range(-k, k + 1):
        for dx in range(-k, k + 1):
            if dx*dx + dy*dy <= k*k + 1: out |= np.roll(np.roll(V3, dy, 1), dx, 2)
    return out.reshape(len(V), -1)


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); rng = np.random.default_rng(seed); t0 = time.time()
    fuels = [float(v) for v in os.environ.get('FUELS', '1.6,1.8,2.0').split(',')]
    ref = run(dict(with_L(BASE, L0), G=None), [0], [84], L=0, maxf=900, trace=True)
    P = np.array([(t[0][0], t[1][0]) for t in ref['tr']])
    idx = [i for i in range(190, len(P)) if 1250 < P[i, 0] < 1520 and 120 < P[i, 1] < 560]
    for it in range(cnt):
        i = int(rng.choice(idx)); t = P[min(i + 1, len(P) - 1)] - P[i - 1]; head = np.degrees(np.arctan2(t[1], t[0]))
        fuel = float(rng.choice(fuels))
        w = dict(p=(round(P[i, 0] + rng.uniform(-30, 30)), round(P[i, 1] + rng.uniform(-30, 30))), size=(float(rng.choice([240, 300, 360, 420])), float(rng.choice([160, 200, 240]))),
                 ang=round(float(head + 180 + rng.uniform(-40, 40)), 1), acc=120.0)
        lay = dict(BASE, fuel=fuel, wind=[w]); NF = int(round(fuel*60)); N1, A2 = plans(NF)
        V = disk(vis(lay, N1, A2)); two = A2 >= 0
        Vo = disk(vis(dict(lay, wind=[]), np.array([NF]), np.array([-1])))[0]
        sc = V[two].sum(0); bad = V[~two].any(0)
        cand = np.where(~bad & Vo & (sc >= 30))[0]
        out = []
        for c in cand:
            cx, cy = (c % NX)*C + 12, (c // NX)*C + 12
            if cx < 1000 or cy < 80 or cx > WB[2] - 60 or cy > WB[3] - 110: continue
            if min(np.hypot(cx - p['p'][0], cy - p['p'][1]) for p in lay['planets']) < 170: continue
            out.append((int(sc[c]), cx, cy))
        if out:
            out.sort(reverse=True); print(out[:4], json.dumps(lay), flush=True)
    print('done', round(time.time() - t0), file=sys.stderr)

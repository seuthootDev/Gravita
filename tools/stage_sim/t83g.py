# T83 Stage 48(TGF, 정지 배치 + 주기 섬광 240) Goal 칸 지도 = t82g 틀(L 0~239 × N, L = 행성 phase + L/60) + 지름길 조건.
#  TGF 섬광 때 영역 안이면 추진 1초 잠김 → "섬광 전에 밀어 두기": 출발 때(L)가 밀기 도중 섬광을 맞는지를 정한다.
#  칸 점수 = 기본 L 창(t82g.cells). 칸마다 능력 무효(TGF 끔) WIN이 있으면 지름길 = 출발 판단이 사라짐(정지 배치라 L 무관).
#  출력 = 기본 L 창 ≥ MINB 이고 TGF 끔에서도 닿는 칸 상위(끔 닿음 = 지름길). env PX0·PX1 = TGF 행성 x 범위,
#  OFS = 행성 y 흩어짐, TWO=1 = 보통 행성 하나 더(t82g), LMAX·GOFF·GMIN·FRAC = t82g.
#  사용: python t83g.py <seed> <수>
import os, sys, json, time, numpy as np
import t82g
from t82g import cells, visits, NX, NY, C, LST, NST, PER

PX0 = float(os.environ.get('PX0', 220)); PX1 = float(os.environ.get('PX1', 520))


def rand_lay(rng):
    sy = rng.uniform(160, 480); v = float(rng.choice([float(x) for x in os.environ.get('VS', '120,160,200,240').split(',')]))
    pl = [dict(p=(round(rng.uniform(PX0, PX1)), round(sy + rng.uniform(-t82g.OFS, t82g.OFS))), cls=int(rng.integers(0, 3)), ab='tgf',
               phase=0.0)]
    if os.environ.get('TWO'):
        pl.append(dict(p=(round(rng.uniform(pl[0]['p'][0] + 150, 1000)), round(rng.uniform(110, 540))), cls=int(rng.integers(0, 3))))
    return dict(ship=(100, round(sy)), v0=(v, 0), fuel=float(rng.choice([float(x) for x in os.environ.get('FUELS', '0.8,1.0,1.2').split(',')])), planets=pl)


def off_cells(lay):
    NF = int(round(lay['fuel']*60)); Ns = np.arange(0, NF + 1, NST)
    return visits(lay, [0], Ns, jet_on=False)[0].any(0)


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); rng = np.random.default_rng(seed); t0 = time.time()
    for i in range(cnt):
        lay = rand_lay(rng)
        if np.hypot(lay['planets'][0]['p'][0] - 100, lay['planets'][0]['p'][1] - lay['ship'][1]) < 75: continue
        best = cells(lay); off = off_cells(lay); ok = (best >= int(os.environ.get('MINB', 60))) & off
        if ok.any():
            top = np.argsort(-(best*ok))[:4]
            print(int(best[top[0]]), [(int(c % NX*C+12), int(c//NX*C+12), int(best[c])) for c in top if ok[c]], json.dumps(lay), flush=True)
    print('done', time.time() - t0, file=sys.stderr)

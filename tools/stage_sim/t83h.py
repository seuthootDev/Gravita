# T83 Stage 48 빠른 후보: TGF는 추진만 지우므로 L 창 ≈ 240 − (영역 안에서 밀어야 하는 길이 + 섬광 12).
#  TGF 끔(jet_on=False, L 무관) 한 번으로 칸마다 닿는 N 집합을 재고, 꼭 길게 밀어야 하는 칸(닿는 N = [nmin, NF] 연속,
#  가장 긴 연속 N 구간 [lo, hi]가 RUN 이상, lo ≥ NABS, 저장 기본 범위와 겹침 — 꾹이 지나쳐도 됨)만 남긴다. 제외 = 방치·중력 끔이 지나는 칸(2칸 팽창)·행성에서 GMIN 안·t82g.BAD. 정밀 재검은 t83c.
#  사용: python t83h.py <seed> <수>   (env PX0·PX1·OFS·VS·FUELS = t83g, NMIN 기본 0.65)
import os, sys, json, time, numpy as np
import t82g
from t82g import visits, NX, NY, C, BAD
from t83g import rand_lay
NMIN = float(os.environ.get('NMIN', 0.65)); RUN = int(os.environ.get('RUN', 9)); NABS = int(os.environ.get('NABS', 50))


def dil(e):
    e = e.reshape(NY, NX); d = e.copy()
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            d |= np.roll(np.roll(e, dy, 0), dx, 1)
    return d.ravel()


def score(lay):
    NF = int(round(lay['fuel']*60)); Ns = np.arange(0, NF + 1)
    M = visits(lay, [0], Ns, jet_on=False)[0]
    excl = dil(M[0] | visits(lay, [0], Ns[::4], grav=False)[0].any(0))
    # 가장 긴 연속 N 구간 [lo, hi] (꾹이 아니어도 됨). 조건: 길이 ≥ RUN, lo ≥ NABS, 저장 기본 범위(0.7~0.95 NF)와 겹침.
    r = np.zeros(M.shape[1], int); best = np.zeros(M.shape[1], int); hi = np.zeros(M.shape[1], int)
    for j in range(len(Ns)):
        r = np.where(M[j], r + 1, 0); upd = r > best; best = np.where(upd, r, best); hi = np.where(upd, j, hi)
    lo = hi - best + 1
    ok = (best >= RUN) & (lo >= NABS) & (lo <= 0.95*NF) & (hi >= 0.7*NF)
    nmin = np.where(ok, lo, 0)
    px, py = lay['planets'][0]['p']
    for c in range(NX*NY):
        if excl[c] or BAD(c % NX, c // NX) or np.hypot((c % NX)*C+12-px, (c//NX)*C+12-py) < t82g.GMIN: nmin[c] = 0
    return nmin, NF


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); rng = np.random.default_rng(seed); t0 = time.time()
    for i in range(cnt):
        lay = rand_lay(rng)
        if np.hypot(lay['planets'][0]['p'][0] - 100, lay['planets'][0]['p'][1] - lay['ship'][1]) < 75: continue
        nmin, NF = score(lay); ok = nmin > 0
        if ok.any():
            top = np.argsort(-(nmin*ok))[:4]
            print(int(nmin[top[0]]), NF, [(int(c % NX*C+12), int(c//NX*C+12), int(nmin[c])) for c in top if ok[c]], json.dumps(lay), flush=True)
    print('done', time.time() - t0, file=sys.stderr)

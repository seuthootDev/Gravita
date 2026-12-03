# Stage 7 Goal 후보 지도. python goalmap7.py '<layout json>'
# 격자 (출발 L, 추진 시작 = L+off, 추진 길이)로 궤적을 뽑고, Goal 후보(20px 격자)마다 센다:
#   달 끔 WIN 0개, 바로 출발(L<=lmax0) WIN 0개인 Goal만. 점수 = 연료 70~95% WIN이 있는 서로 다른 L 개수(출발 창 너비).
import sys, json, numpy as np
from sim7 import run
GS = 20; GX = np.arange(40, 1120, GS); GY = np.arange(40, 620, GS)


def hitmap(lay, Lv, A, B, moon):
    res, fr, fuel, got, tr = run(lay, Lv, A, B, moon=moon, maxf=lay.get('maxf', 1800), goal=(-9999, -9999), trace=True)
    X = np.array([t[0] for t in tr]); Y = np.array([t[1] for t in tr])
    H = np.zeros((len(Lv), len(GX), len(GY)), bool)
    for i in range(len(Lv)):
        T = fr[i] if fr[i] > 0 else X.shape[0]
        px = X[:T, i]; py = Y[:T, i]
        ok = (px > -50) & (px < 1200) & (py > -50) & (py < 700); px = px[ok]; py = py[ok]
        ix = np.round((px-40)/GS).astype(int); iy = np.round((py-40)/GS).astype(int)
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                jx = ix+dx; jy = iy+dy; m = (jx >= 0) & (jx < len(GX)) & (jy >= 0) & (jy < len(GY))
                jx = jx[m]; jy = jy[m]
                d = np.hypot(px[m]-GX[jx], py[m]-GY[jy]) < 44
                H[i, jx[d], jy[d]] = True
    return H


def main(lay, top=25):
    fuelf = int(round(lay['fuel']*60))
    lay['period'] = int(round(2*np.pi/abs(lay['moon']['w'])*60)); Ls = range(0, lay['period'], lay.get('Lstep', 8)); offs = lay.get('offs', [0, 20, 40])
    lens = sorted(set(range(*lay.get('lenr', [8, fuelf+1, 8]))) | {fuelf})
    grid = [(L, o, n) for L in Ls for o in offs for n in lens]
    Lv = np.array([g[0] for g in grid]); A = Lv + np.array([g[1] for g in grid]); B = A + np.array([g[2] for g in grid])
    Hm = hitmap(lay, Lv, A, B, True); Hn = hitmap(lay, Lv, A, B, False)
    P = lay['planet']; M = lay['moon']; lmax0 = lay.get('lmax0', 30)
    ratio = np.array([min(g[2], fuelf)/fuelf for g in grid])
    okfuel = (ratio >= 0.7) & (ratio <= 0.95); early = Lv <= lmax0
    out = []
    for a, gx in enumerate(GX):
        for b, gy in enumerate(GY):
            if np.hypot(gx-P['p'][0], gy-P['p'][1]) < P['b']+60: continue
            if np.hypot(gx-M['c'][0], gy-M['c'][1]) < M['R']+50: continue
            if 690 < gx and gy > 540: continue  # 출발 패널
            if abs(gy - lay['ship'][1]) < lay.get('linemin', 0): continue  # 직선 경로에서 먼 Goal만
            w = Hm[:, a, b]
            if Hn[:, a, b].any(): continue
            if (w & (ratio < lay.get('cheap', 0.0))).any(): continue  # 연료를 적게 쓰는 지름길이 있으면 버린다
            wf = w & okfuel
            if not wf.any(): continue
            # 출발 위상 창: 아무 WIN이 없는 L 구간(원형, 한 주기)이 gapmin 이상이어야 '바로 출발 = 실패'로 둘 수 있다
            Lany = sorted(set(Lv[w].tolist())); per = lay['period']
            gaps = [(Lany[(i+1) % len(Lany)] - Lany[i]) % per for i in range(len(Lany))] if len(Lany) > 1 else [per]
            if max(gaps) < lay.get('gapmin', 90): continue
            Lw = sorted(set(Lv[wf].tolist()))
            full = w & (ratio >= 1.0)  # 연료 바닥까지 누르기 = WIN인 출발 L 수 (조작 여유)
            Lfull = set(Lv[full].tolist()) & set(Lw)
            out.append((len(Lfull), len(Lw), int(wf.sum()), (int(gx), int(gy)), Lw[0], Lw[-1], max(gaps)))
    out.sort(reverse=True)
    return out[:top]


if __name__ == '__main__':
    for o in main(json.loads(sys.argv[1])): print(o)

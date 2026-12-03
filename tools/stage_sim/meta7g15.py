# T15b Stage 7: 출발 후 바로 누르는 "길이" 여유를 점수로 보는 배치 탐색.
# 각 Goal: 달 끔 WIN 0, 연료 50% 미만 WIN 0, WIN 없는 출발 구간 >= 150프레임(그 가운데를 frame 0으로 둔다).
# 점수 = 연료 70~95% WIN 길이가 3개 이상인 출발 L 수.
import sys, json, itertools, numpy as np
from goalmap7 import hitmap, GX, GY
def score(lay, Lstep=8, lstep=4, top=3):
    per = int(round(2*np.pi/abs(lay['moon']['w'])*60)); ff = int(round(lay['fuel']*60))
    g = [(L, n) for L in range(0, per, Lstep) for n in range(lstep, ff+1, lstep)]
    Lv = np.array([x[0] for x in g]); A = Lv.copy(); B = A + np.array([x[1] for x in g])
    Hm = hitmap(lay, Lv, A, B, True); Hn = hitmap(lay, Lv, A, B, False)
    ratio = np.array([x[1]/ff for x in g]); ok = (ratio >= 0.7) & (ratio <= 0.95)
    P = lay['planet']; M = lay['moon']; out = []
    for a, gx in enumerate(GX):
        for b, gy in enumerate(GY):
            if np.hypot(gx-P['p'][0], gy-P['p'][1]) < P['b']+60: continue
            if np.hypot(gx-M['c'][0], gy-M['c'][1]) < M['R']+50: continue
            if gx > 690 and gy > 540: continue
            w = Hm[:, a, b]
            if not w.any() or Hn[:, a, b].any() or (w & (ratio < 0.5)).any(): continue
            Lany = sorted(set(Lv[w].tolist()))
            gaps = [((Lany[(i+1) % len(Lany)] - Lany[i]) % per or per, Lany[i]) for i in range(len(Lany))]
            gmax, gstart = max(gaps)
            if gmax < 150: continue
            cnt = {}
            for L in Lv[w & ok]: cnt[L] = cnt.get(L, 0) + 1
            s = sum(1 for v in cnt.values() if v >= 3)
            if s: out.append((s, int(gx), int(gy), gmax, (gstart + gmax//2) % per, min(cnt), max(cnt)))
    out.sort(reverse=True); return out[:top]
if __name__ == '__main__':
    pc = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    PL = {0: (2.7e6, 200, 60, 40), 1: (6.75e6, 240, 60, 50)}
    for cls, R, w, sy, v in itertools.product(pc.get('cls', [0]), pc.get('R', [190, 220]), pc.get('w', [0.3, -0.3, 0.45, -0.45]), pc.get('sy', [450]), pc.get('v', [50])):
        s, r, md, b = PL[cls]
        lay = {"ship": [90, sy], "v0": [v, 0], "fuel": 2.0, "planet": {"p": [600, 240], "s": s, "r": r, "md": md, "b": b},
               "moon": {"c": [600, 240], "R": R, "w": w, "phase": 0.0, "s": 1.1e6, "r": 130, "md": 40}}
        print(cls, R, w, sy, v, score(lay), flush=True)

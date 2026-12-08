# T59 Goal·별 자리 미세 조정: 태양 정지·플레어 끔(period 0)으로 길이 0..F 결과(경로는 L 무관).
# 조건: 꾹(F) 실패, 별 안 먹는 WIN 길이 연속 ≥ 30, 별 WIN 길이 연속 ≥ 20, 별 길이 < 기본 길이.
# python t59g.py "<lay>" R step [star_dx_range]
import sys, numpy as np, sim14 as S
from t40 import runs
lay = eval(sys.argv[1]); Rr = int(sys.argv[2]); st = int(sys.argv[3])
F = int(round(lay['fuel'] * 60)); lens = np.arange(F + 1)
base = dict(lay, sun=[dict(lay['sun'][0], period=0)])
def lr(v):
    r = runs(lens, v); return max([b - a + 1 for a, b in r], default=0), r
out = []
for gx in range(lay['G'][0] - Rr, lay['G'][0] + Rr + 1, st):
    for gy in range(lay['G'][1] - Rr, lay['G'][1] + Rr + 1, st):
        o = S.run(dict(base, G=(gx, gy)), np.zeros(F + 1, int), lens, maxf=900)
        W = o['res'] == 1; G = o['got']
        if W[-1]: continue
        b, rb = lr(W & ~G); s, rs = lr(W & G)
        if b >= 30 and s >= 20: out.append((b + s, (gx, gy), rb, rs))
out.sort(key=lambda r: -r[0])
for r in out[:12]: print(r)
print('n', len(out))

# T158d 다섯째 바퀴(148 t158c_star8 틀)(INBOX 2026-12-26 22:30 ②·22:45): 별을 층 3 기본 해법 길 위에 → 기본 해법 = 별 해법(144 t156d_star8 틀).
# 기본 해법 궤적 위 자리마다 L·A·N ±9 이웃의 "이김 & 별 먹음" 연속 띠(세 축 최소)를 잼. python t158c_star8.py -> t158d_star8.json
import json, math, numpy as np, sim43, t158d_fast as F
from sim42 import STAR_R
J = json.load(open('t158d_D.json')); D = J['D']; SOL = tuple(J['sol'][2]); lay = sim43.main3(D, 0, 0); BD = np.arange(-9, 10)
P = []
for k in range(3):
    for d in BD:
        u = list(SOL); u[k] = (u[k] + d) % 720 if k == 0 else max(u[k] + d, 0 if k == 1 else 1); P.append(u)
P = np.array(P); z = F.run(lay, P[:, 0], P[:, 1], P[:, 2], maxf=1100, trace=True); win = z['res'] == 1
x = np.array([t[0] for t in z['tr']], np.float64); y = np.array([t[1] for t in z['tr']], np.float64); f = np.arange(len(x))[:, None]; x[f >= z['fr'][None]] = np.nan
print('win per axis', win.reshape(3, 19).sum(1), 'base res', int(z['res'][9]), 'fr', int(z['fr'][9]))
b = 9; xb = x[:, b][~np.isnan(x[:, b])]; yb = y[:, b][~np.isnan(y[:, b])]
ob = [p['p'] for p in lay['planets'] if p['p'][0] < 2000] + [lay['G'], D['holeA'], D['holeB']] + [q['p'] for q in lay['worm']] + [q['p'] for q in lay['turret']] + [q['p'] for q in lay.get('smbh', [])] + [q['p'] for q in lay.get('sun', [])]
W, H = D['base']['wb'][2], D['base']['wb'][3]
def run(h):
    if not h[9]: return 0
    i = j = 9
    while i > 0 and h[i-1]: i -= 1
    while j < 18 and h[j+1]: j += 1
    return j - i + 1
out = []
for i in range(0, len(xb), 3):
    px, py = float(xb[i]), float(yb[i])
    if min(math.dist((px, py), o_) for o_ in ob) < 75: continue
    if not (40 < px < W - 40 and 80 < py < H - 40): continue
    got = (np.nanmin(np.hypot(x - px, y - py), 0) < STAR_R) & win
    bb = [run(got.reshape(3, 19)[k]) for k in range(3)]
    out.append((min(bb), i, (round(px, 1), round(py, 1)), bb, round(math.dist((px, py), lay['G']), 1)))
out.sort(key=lambda t: (-t[0], -t[4])); json.dump(out, open('t158d_star8.json', 'w')); print('n', len(out)); [print(t) for t in out[:15]]

# T156d 다섯째 바퀴(INBOX 2026-12-26 22:30 ②): 별을 기본 해법 길 위에 → 기본 해법 = 별 해법.
# 기본 해법 궤적 위 자리마다 L·A·N ±9 이웃의 "이김 & 별 먹음" 연속 띠(세 축 최소)를 잼. python t156d_star8.py → t156d_star8.json
import json, math, numpy as np, t156d_mv, t156d_g as g
o, l, S = json.load(open('t156d_m6.json'))[0]; SOL = [174, 56, 27]; R_ = g.M.STAR_R; BD = np.arange(-9, 10)
P = []
for k in range(3):
    for d in BD:
        u = list(SOL); u[k] = (u[k] + d) % g.PER if k == 0 else max(u[k] + d, 0 if k == 1 else 1); P.append(u + [0, 0])
z = g.go(l, [np.array(c) for c in np.array(P).T], trace=True); win = z['res'] == 1
x = np.array([t[0] for t in z['tr']], np.float32); y = np.array([t[1] for t in z['tr']], np.float32); f = np.arange(len(x))[:, None]; x[f >= z['fr'][None]] = np.nan
print('win per axis', win.reshape(3, 19).sum(1))
b = len(BD) // 2; xb = x[:, b][~np.isnan(x[:, b])]; yb = y[:, b][~np.isnan(y[:, b])]
ob = [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [l['O_'], l['G'], l['ship'], tuple(g.dep_c(l['turret'][0]))]
def run(h):
    if not h[9]: return 0
    i = j = 9
    while i > 0 and h[i-1]: i -= 1
    while j < 18 and h[j+1]: j += 1
    return j - i + 1
out = []
for i in range(0, len(xb), 3):
    px, py = float(xb[i]), float(yb[i])
    if min(math.dist((px, py), o_) for o_ in ob) < 75 or math.dist((px, py), l['GE_']['p']) < l['GE_']['r'] + 25: continue
    if not (40 < px < l['wb'][2] - 40 and 40 < py < l['wb'][3] - 40): continue
    got = (np.nanmin(np.hypot(x - px, y - py), 0) < R_) & win
    bb = [run(got.reshape(3, 19)[k]) for k in range(3)]
    out.append((min(bb), i, (round(px, 1), round(py, 1)), bb, round(math.dist((px, py), l['G']), 1)))
out.sort(key=lambda t: (-t[0], -t[4])); json.dump(out, open('t156d_star8.json', 'w')); print('n', len(out)); [print(t) for t in out[:15]]

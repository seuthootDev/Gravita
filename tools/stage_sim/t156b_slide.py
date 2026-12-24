# T156b 둘째 바퀴: 포대를 자기 빔 줄 뒤로 밀어(사거리 +d, 극저온은 탄 시간만큼 phase −) 답 바람 띠 윤곽에서 떼기.
# 빔·탄 길은 그대로라 결과가 같아야 함 → 띠 ↔ 포대 틈 · 기본 해법 · 이긴 칸 같음을 잼.
# python t156b_slide.py geo | chk <dL> <dC> [out.json]
import sys, json, math, copy, numpy as np
o0, l0, S0 = json.load(open('t156b_c2.json'))[0]
def rect_gap(p, w):  # 점 p ↔ 회전 사각 띠 윤곽 거리(안이면 음수)
    a = math.radians(w['ang']); rx, ry = p[0]-w['p'][0], p[1]-w['p'][1]; x = abs(rx*math.cos(a)+ry*math.sin(a))-w['size'][0]/2; y = abs(-rx*math.sin(a)+ry*math.cos(a))-w['size'][1]/2
    return math.hypot(max(x, 0), max(y, 0)) + min(max(x, y), 0)
def slide(l, k, d):
    t = l['turret'][k]; a = math.radians(t['aim']); t['p'] = (round(t['p'][0]-d*math.cos(a), 1), round(t['p'][1]-d*math.sin(a), 1)); t['reach'] = round(t['reach']+d, 1)
    if t['kind'] != 'laser': t['phase'] = round((t['phase'] + d/260.0) % 4.0, 4)
    return l
def gaps(l): return [round(rect_gap(t['p'], l['W_']) - 18, 1) for t in l['turret']]
if sys.argv[1] == 'geo':
    for d in range(0, 160, 13): print(d, 'la', gaps(slide(copy.deepcopy(l0), 0, d))[0], slide(copy.deepcopy(l0), 0, d)['turret'][0]['p'], 'cr', gaps(slide(copy.deepcopy(l0), 1, d))[1], slide(copy.deepcopy(l0), 1, d)['turret'][1]['p'])
else:
    import t156b_g as g
    dL, dC = float(sys.argv[2]), float(sys.argv[3]); l = slide(slide(copy.deepcopy(l0), 0, dL), 1, dC); print('gaps', gaps(l), 'tur', [t['p'] for t in l['turret']], 'FRB', l['planets'][0]['p'])
    for md in (2, 1, 0):
        A = g.grid(l0, md)[3]; B = g.grid(l, md)[3]; print('mode', md, 'diff cells', int((A != B).sum()), 'of', A.size, 'win', int((A == (17 if md == 1 else 1)).sum()), int((B == (17 if md == 1 else 1)).sum()))
    print('sol', g.go(l, [[s] for s in [152, 33, 21, 0, 0]])['res'][0], 'bands', g.bands(l, [152, 33, 21, 0, 0]), 'idle', g.idle(l, 2), g.idle(l, 1))
    if len(sys.argv) > 4: json.dump([[o0, l, S0]], open(sys.argv[4], 'w')); print('wrote', sys.argv[4])

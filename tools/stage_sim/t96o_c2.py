# T96o 압축 사슬(모든 물체 x ≥ 1600 → 옛 실패 줄 중 흘러가는 줄만 닿음) + 평행 이동 탐색.
#  사용: python t96o_c2.py one [dx dy] | search
import sys, numpy as np, t96o as K, t96o_b as B, t96o_filt as F
R1 = [(1640,690),(1640,620),(1675,575),(1730,560),(1790,560)]
R2 = [(1870,560),(1930,560),(1965,520),(1965,460),(1930,420),(1870,410),(1820,410)]
R3 = [(1740,410),(1690,410),(1655,370),(1660,310),(1700,280),(1760,280)]
R4 = [(1840,280),(1900,280),(1940,250),(1990,240),(2040,250)]
CH = [(1830,560),(1780,410),(1800,280)]
def cfg(dx=0, dy=0, pd=80, fg=150, cls=0, side=-1):
    m = lambda p: (p[0]+dx, p[1]+dy)
    rails = [[m(p) for p in r] for r in (R1, R2, R3, R4)]
    E = rails[3][-1]; e2 = rails[3][-2]; th = np.degrees(np.arctan2(E[1]-e2[1], E[0]-e2[0]))
    P = (E[0] - side*np.sin(np.radians(th))*pd, E[1] + side*np.cos(np.radians(th))*pd)  # side 1 = 진행 방향 오른쪽, -1 = 왼쪽(위)
    r, t = F.path(E, th, P, cls); G = tuple(np.round(t[fg]).astype(int)) if fg < len(t) else None
    return dict(X1=rails[0][0], rails=rails, ch=[m(c) for c in CH], pl=[(P, cls)], G=G, vmax=200.0)
def drift_eval(c):
    d = K.drift_rows(2400, 756); l = B.lay(c); r = K.run(l, d, maxf=4000)
    return int((r['res'] == 1).sum()), int((r['res'] == 0).sum())
if __name__ == '__main__':
    if sys.argv[1] == 'one':
        dx, dy = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 0)
        c = cfg(dx, dy); print('G', c['G'], 'P', c['pl'])
        import t96o_chk as Ch
        g, sw, sn, cn, q, C, r0, w = Ch.goal_rate(B.lay(c)); fr = q['fr'][q['res'] == 1] - r0['fr'][w][q['res'] == 1]
        print('goal %.4f star %d/%d' % (g, sw, sn), cn, 'finale frames', np.percentile(fr, [0, 50, 100]) if len(fr) else '-')
        print('drift', drift_eval(c)); p, _ = Ch.puzzle_check(B.lay(c)); print('puzzle', p)
    if sys.argv[1] == 'search':
        res = []
        for dx in range(-60, 61, 20):
            for dy in range(-60, 31, 15):
                c = cfg(dx, dy)
                if c['G'] is None: continue
                res.append((sum(drift_eval(c)), drift_eval(c), dx, dy))
        res.sort()
        for z in res[:10]: print(z)

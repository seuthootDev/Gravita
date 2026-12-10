# T96o 굽이 = 속도 거름: 레일 끝 E에서 방향 th(도)로 속도 v(상한 410, 피날레 아닌 떠돌이)로 나간 궤적이 Goal g(v=200 궤적 fg 프레임 점)에 닿는지.
#  떠돌이 속도 50..410 중 Goal 닿음·끝없음(3000프레임) 띠 + 200 탈출 창. 사용: python t96o_filt.py  (격자: 거리 × 안쪽 각)
import sys, numpy as np, sim26 as S
def lay1(E, th, P, cls, v, cap, G=None):
    a = np.radians(th)
    l = dict(ship=E, v0=(v*np.cos(a), v*np.sin(a)), fuel=0.5, wb=(0, 0, 2400, 756), vmax=cap, planets=[dict(p=P, cls=cls)])
    if cap < 400: l['fin'] = dict(p=E, r=5.0, vmax=cap)
    if G is not None: l['G'] = G
    return l
def path(E, th, P, cls, v=200.0, cap=200.0, maxf=400):
    o = S.run(lay1(E, th, P, cls, v, cap), [0], [0], maxf=maxf, trace=True)
    return int(o['res'][0]), np.array([np.stack(q) for q in o['tr']])[:, :2, 0]
def scan(E, th, P, cls, g):
    vs = np.arange(50, 411, 5); out = []
    for v in vs:
        o = S.run(lay1(E, th, P, cls, float(v), 410.0, G=tuple(g)), [0], [0], maxf=3000); out.append(int(o['res'][0]))
    return vs, np.array(out)
if __name__ == '__main__':
    cls = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    E = (1000.0, 400.0); res = []
    for dist in (70, 80, 90, 100, 110, 125, 140):
        for inward in (0, 10, 20, 30, 40):
            P = (E[0], E[1] + dist); th = float(inward)  # 동쪽 = 0, 행성은 아래 → 안쪽 = +각
            r, t = path(E, th, P, cls)
            if r not in (0, 4): continue
            for fg in (90, 120, 150, 180):
                if fg >= len(t): continue
                g = t[fg]; vs, o = scan(E, th, P, cls, g)
                win = vs[o == 1]; endl = vs[o == 0]
                res.append((len(endl), len(win), dist, inward, fg, (int(win.min()), int(win.max())) if len(win) else None, list(endl[:6])))
    res.sort()
    for z in res[:20]: print(z)

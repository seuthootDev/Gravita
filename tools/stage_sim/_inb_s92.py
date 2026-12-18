# INBOX 2026-12-19 01:03: Stage 92 소행성 셋(같은 줄, 간격 6.26/3초) → 맵 밖 출입 흐름(같은 속도·같은 간격, n개)
import sys, sim33 as S, t132b_lay as T
GAP = 6.26/3
def stream(x_start=-30.0, n=14):
    p0 = (855.4, 239.1); v = (52.3, 8.7); t0 = (x_start - p0[0]) / v[0]
    P = (x_start, p0[1] + v[1]*t0)
    return [dict(p=P, v=v, period=GAP*n, phase=round((-t0 + GAP*i) % (GAP*n), 4)) for i in range(n)]
if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 14
    A = stream(n=n); e = A[0]; print('start', e['p'], 'end', (e['p'][0]+e['v'][0]*e['period'], e['p'][1]+e['v'][1]*e['period']), 'period', e['period'])
    for nm, ast, st in [('old', None, (1004.0, 162.0)), ('new', A, (1004.0, 162.0))]:
        l = T.lay(G=T.G, ast=ast, star=st)
        for k, L, th in [('base', 104, [114,128,284,310]), ('star', 104, [131,141,281,310])]:
            q = S.run(l, [th[0]], [th[1]], A2=[th[2]], B2=[th[3]], L=L, maxf=L+1300)
            print(nm, k, q['res'][0], q['fr'][0], round(float(q['fuel'][0]),3), q['got'][0])

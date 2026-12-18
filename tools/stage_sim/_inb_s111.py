# INBOX 2026-12-19 01:03: Stage 111 표류 줄 → 맵 밖 출입 흐름(같은 속도·같은 4초 간격, 여러 개 위상 차)
import json, sys, copy
def stream(o, y_start, n, per=4.0):
    # 원래 (p, v, phase, period=per) 하나를 같은 줄 위 n개(주기 per*n)로. 시작점 y = y_start
    vx, vy = o['v']; t0 = (y_start - o['p'][1]) / vy
    S = [o['p'][0] + vx*t0, y_start]
    return [dict(p=S, v=[vx, vy], phase=round((o['phase'] - t0 + per*i) % (per*n), 4), period=per*n) for i in range(n)]
def lay(cy=950.0, ay=-30.0, n=5):
    l = json.load(open('t142a_final.json'))
    l['comet'] = stream(l['comet'][0], cy, n); l['ast'] = stream(l['ast'][0], ay, n)
    return l
if __name__ == '__main__':
    import sim36
    l = lay()
    for c in l['comet'] + l['ast']: print(c)
    for name, L, th, items in [('base', 152, [160,188,364,385], None), ('star', 152, [152,182,320,326], None)]:
        q = sim36.run(l, [th[0]], [th[1]], A2=[th[2]], B2=[th[3]], L=L, maxf=L+1300)
        print(name, q['res'][0], q['fr'][0], round(float(q['fuel'][0]),3), q['got'][0])
    l0 = json.load(open('t142a_final.json'))
    for name, L, th in [('base0', 152, [160,188,364,385]), ('star0', 152, [152,182,320,326])]:
        q = sim36.run(l0, [th[0]], [th[1]], A2=[th[2]], B2=[th[3]], L=L, maxf=L+1300)
        print(name, q['res'][0], q['fr'][0], round(float(q['fuel'][0]),3), q['got'][0])

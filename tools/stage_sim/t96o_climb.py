# T96o 탈출 굽이(상한 V로 속도 고정 뒤): 레일 끝 E에서 방향 ang(도)·속도 V로 나와 행성 P 곁을 돈다.
#  입력 없는 궤적의 f_g 프레임 점 = 다음 길 입구 g. 밀기(시작 A × 길이 N)마다 g와의 최소 거리 → 탈출(> 45, 실패 아님) 창.
#  사용: python t96o_climb.py  (격자)  |  python t96o_climb.py one Ex Ey ang Px Py cls fg
import sys, numpy as np, sim26 as S
V = float(__import__('os').environ.get('T96O_V', 200))
def lay(E, ang, P, cls, fuel=0.5):
    a = np.radians(ang)
    return dict(ship=E, v0=(V*np.cos(a), V*np.sin(a)), fuel=fuel, wb=(0, 0, 2400, 756), vmax=V, planets=[dict(p=P, cls=cls)],
                fin=dict(p=E, r=5.0, vmax=V))
AS = np.arange(0, 121, 4); NS = np.array([6, 12, 18, 24, 30])
def ev(E, ang, P, cls, fg):
    l = lay(E, ang, P, cls)
    o = S.run(l, [0], [0], maxf=400, trace=True)
    if o['res'][0] not in (0, 4): return None
    t = np.array([np.stack(q) for q in o['tr']])[:, :2, 0]
    if fg >= len(t): return None
    g = t[fg]
    if not (60 < g[0] < 2340 and 60 < g[1] < 700): return None
    A = np.repeat(AS, len(NS)); B = A + np.tile(NS, len(AS))
    q = S.run(l, A, B, maxf=400, trace=True); tt = np.array([np.stack(z) for z in q['tr']])
    d = np.hypot(tt[:, 0, :] - g[0], tt[:, 1, :] - g[1]).min(0)
    esc = (d > 45) & (q['res'] != 2)
    turn = np.degrees(np.arctan2(*(t[fg]-t[fg-5])[::-1]) - np.radians(ang)) % 360
    return esc.reshape(len(AS), len(NS)), g, turn, q
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'one':
    E = (float(sys.argv[2]), float(sys.argv[3])); ang = float(sys.argv[4]); P = (float(sys.argv[5]), float(sys.argv[6])); cls = int(sys.argv[7]); fg = int(sys.argv[8])
    r = ev(E, ang, P, cls, fg); esc, g, turn, q = r
    print('gate', g.round(), 'turn', round(turn)); print('N', NS)
    for i, a in enumerate(AS): print(a, ''.join('#' if e else '.' for e in esc[i]))
elif __name__ == '__main__':
    E = (1840.0, 230.0); res = []
    for cls in (0, 1):
        for dist in (90, 110, 130, 150):
            for side in (1, -1):
                P = (E[0], E[1] + side*dist)  # 동쪽으로 나가며 행성이 아래(1)/위(-1)
                for fg in (60, 90, 120, 150):
                    r = ev(E, 0.0, P, cls, fg)
                    if r is None: continue
                    esc = r[0]; res.append((int(esc.sum()), int(esc[:, -1].sum()), cls, dist, side, fg, r[1].round(), round(r[2])))
    res.sort(key=lambda z: -z[0])
    for z in res[:15]: print(z)

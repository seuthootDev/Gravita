# T50 구간 1 탐색(P1 = 화염 행성, fdiff = 최고 열)(속도 상한 설계): 출발 + 행성 P1 + 상한 vmax. 첫 추진 (A, N1)이 상한에 닿으면(N1 >= Nsat) 길이와 무관하게
#  같은 길로 P1을 돌아 나간다. 좋은 배치 = 방치 충돌 · 짧은 추진(N1 <= Nsat/2) 충돌 · (A 0..120, N1 Nsat..Nsat+30) 모두 살아서
#  P1 영향권을 나가고 나간 방향 퍼짐이 작음. 점수 = 퍼짐(도) 작고 휜 각이 큼. 사용: python t50a.py <seed> <초>
import sys, time, numpy as np, sim12 as S
WB = (0, 0, 1728, 756)


def gen(rng):
    c = int(rng.choice([0, 1, 2])); b, R = S.PLANET[c][:2]
    sx = rng.uniform(150, 330); sy = rng.uniform(220, 560)
    px = rng.uniform(sx+R+60, sx+R+380); py = sy + rng.choice([-1, 1])*rng.uniform(60, R+40)
    if not (b+20 < py < WB[3]-b-20): return None
    vmax = float(rng.choice([220, 250, 280, 320])); sp = vmax*rng.uniform(0.35, 0.6); ang = rng.uniform(-0.5, 0.5)
    return dict(ship=(round(sx), round(sy)), v0=(round(sp*np.cos(ang)), round(sp*np.sin(ang))), vmax=vmax, wb=WB, margin=160,
                planets=[dict(p=(round(px), round(py)), cls=c, ab='fire')], fuel=2.0)


def exit_state(lay, A, N): return exit_state_kw(lay, A, N)


def exit_state_kw(lay, A, N, **kw):
    o = S.run(lay, A, A+N, maxf=1200, trace=True, **kw)
    p = lay['planets'][0]; R = S.PLANET[p['cls']][1]
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    VX = np.array([t[2] for t in o['tr']]); VY = np.array([t[3] for t in o['tr']])
    d = np.hypot(X-p['p'][0], Y-p['p'][1]); inside = d < R
    entered = inside.any(0); last = len(X)-1-np.argmax(inside[::-1], 0)
    k = np.minimum(last+1, len(X)-1); idx = np.arange(len(A))
    return o['res'], entered, np.arctan2(VY[k, idx], VX[k, idx]), X[k, idx], Y[k, idx], o['fr'], last


def score(lay):
    vx, vy = lay['v0']; sp = np.hypot(vx, vy); nsat = int(np.ceil((lay['vmax']-sp)/S.TH*60))
    res, *_ = exit_state(lay, np.array([0, 0, 40]), np.array([0, nsat//2, nsat//2]))
    if (res[0] != 2) or (res[1:] == 0).all() and False: return None
    if res[0] != 2: return None
    AA, NN = np.meshgrid(np.arange(0, 121, 10), np.arange(nsat, nsat+31, 5), indexing='ij'); A = AA.ravel(); N = NN.ravel()
    res, ent, h, X, Y, fr, last = exit_state(lay, A, N)
    if not ((res == 0) | (res == 4)).all() or not ent.all(): return None
    if (last >= 1199).any(): return None
    spread = np.degrees(np.ptp(np.unwrap(h))); turn = np.degrees(abs(np.angle(np.exp(1j*(np.median(h)-np.arctan2(vy, vx))))))
    ph = S.run(lay, A, A+N, maxf=1200)['peak_heat']; fdiff = float(ph.max())
    short = exit_state(lay, np.arange(0, 121, 20), np.full(7, max(1, nsat//2)))[0]
    return dict(fdiff=round(float(fdiff), 1), spread=round(spread, 1), turn=round(turn, 1), nsat=nsat, short_crash=int((short == 2).sum()),
                exit=(round(float(np.median(X))), round(float(np.median(Y)))), head=round(float(np.median(h)), 2))


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; k = 0
    while time.time()-t0 < secs:
        lay = gen(rng)
        if lay is None: continue
        s = score(lay); k += 1
        if s and s['turn'] > 40 and s['spread'] < 8 and 0.25 < s['fdiff'] < 0.75: res.append((s['short_crash'], s['turn'], s, lay))
    res.sort(key=lambda r: (r[0], r[1]), reverse=True)
    for r in res[:8]: print(r[2], r[3])
    print('n', k, len(res), 'time', round(time.time()-t0, 1))

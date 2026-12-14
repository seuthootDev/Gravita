# INBOX 93 바늘: 태양 (760,380)에서 입구 E·출구 X·행성 M·Goal 지역 탐색(급유선·봉인 포대는 X에 붙여 옮김) — 점수 = (L,n0,a) 중 연속 n1 ≥ 6 수
import os, sim33, numpy as np, t132c_lay as T, t132c_loc as Lc, t93fix_full as F, sys, time, json
TK_D = dict(Lc.T.TANKER); SL_D = dict(Lc.T.SEAL)
TK0 = np.array([1160-1410, 575-650.]); SL0 = np.array([1130-1410, 566-650.])
def setl(s):
    if 'SHIP' in s: T.SHIP = tuple(s['SHIP'])
    if 'SPR' in s: T.SPR = dict(T.SPR, p=tuple(s['SPR']))
    T.SUN = dict(T.SUN, p=tuple(s['S'])); T.E = tuple(s['E']); T.X = tuple(s['X']); T.PM = dict(T.PM, p=tuple(s['PM'])); T.G = tuple(s['G'])
    X = np.array(s['X'], float)
    T.TANKER = dict(TK_D, p=tuple(X+TK0)); T.SEAL = dict(SL_D, p=tuple(X+SL0))
    if s.get('TK'): T.TANKER = dict(TK_D, p=tuple(s['TK'][:2]), aim=s['TK'][2])
    if s.get('SL'): T.SEAL = dict(SL_D, p=tuple(s['SL'][:2]), aim=s['SL'][2])
    if 'th' in s:   # 급유선은 출구에서 th 방향 R 떨어져 출구 쪽으로 쏨, 봉인 포대는 그 옆 30px
        th = np.radians(s['th']); u = np.array([np.cos(th), np.sin(th)]); tk = X + s['R']*u; nv = np.array([-u[1], u[0]])
        ad = float(np.degrees(np.arctan2(-u[1], -u[0])))
        T.TANKER = dict(TK_D, p=tuple(tk), aim=ad, reach=s['R']+10); T.SEAL = dict(SL_D, p=tuple(tk+30*u), aim=ad, reach=s["R"]+40)   # 옛 배치처럼 같은 줄 위, 급유선 뒤 30px
    if os.environ.get('NOTK'): T.TANKER = None; T.SEAL = None
    if os.environ.get('FUEL'): Lc.F = float(os.environ['FUEL'])
def shortcut(s):
    l = T.lay(fuel=Lc.F, G=T.G, pm=T.PM); w = 0
    r = sim33.run(l, np.arange(0, 300, 3), np.arange(0, 300, 3), maxf=2000); w += int((r['res'] == 1).sum())
    for L1 in range(0, 300, 20):
        N = np.arange(1, 60); r = sim33.run(l, L1+0*N, L1+N, L=L1, maxf=L1+1800); w += int((r['res'] == 1).sum())
    P = np.array([(n0, a, n1) for n0 in (14, 18, 22, 26, 30) for a in range(150, 320, 4) for n1 in range(2, 50, 3)])
    for L1 in (0, 60, 120, 180, 240):
        r = sim33.run(l, L1+0*P[:, 0], L1+P[:, 0], A2=L1+P[:, 1], B2=L1+P[:, 1]+P[:, 2], L=L1, maxf=L1+1500)
        w += int(((r['res'] == 1) & (r['warped'] == 0)).sum())   # 웜홀 없이 Goal(떠나기만으로)
    return w
def score(s):
    setl(s); sc = shortcut(s); n6, mx, best = F.ev(tuple(s['E']), lay_kw=dict(G=tuple(s['G']), pm=T.PM))
    if not os.environ.get('COMP'): return n6-sc, mx, len(best), sc
    tk, sl = T.TANKER, T.SEAL
    T.TANKER = None; nt = F.ev(tuple(s['E']), lay_kw=dict(G=tuple(s['G']), pm=T.PM))[0]; T.TANKER = tk
    T.SEAL = None; ns = F.ev(tuple(s['E']), lay_kw=dict(G=tuple(s['G']), pm=T.PM))[0]; T.SEAL = sl
    return n6 + 2*(n6-nt) + min(ns-n6, 10) - 5*sc, mx, n6, nt, ns, sc
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); its = int(sys.argv[2])
    st = json.loads(sys.argv[3]) if len(sys.argv) > 3 else dict(S=[760, 380], E=[685, 95], X=[1410, 650], PM=[1272, 517], G=[1358, 145])
    t0 = time.time(); cur = score(st); print('start', cur, st, flush=True)
    for it in range(its):
        if time.time()-t0 > 260: break
        s = {k: (list(v) if isinstance(v, list) else v) for k, v in st.items()}
        for k in rng.choice(['S', 'E', 'X', 'PM', 'G'] + (['th', 'R'] if 'th' in s else []), size=rng.integers(1, 3), replace=False):
            if k == 'th': s[k] = round(s[k]+rng.normal(0, 12)); continue
            if k == 'R': s[k] = round(min(320, max(120, s[k]+rng.normal(0, 25)))); continue
            sg = {'E': 8, 'S': 12, 'G': float(os.environ.get('GSIG', 25))}.get(k, 25)
            s[k] = [round(s[k][0]+rng.normal(0, sg)), round(s[k][1]+rng.normal(0, sg))]
        s['X'][0] = min(s['X'][0], 1415); s['X'][1] = min(s['X'][1], 720); s['G'][1] = max(s['G'][1], 40)
        dd = lambda a, b: float(np.hypot(a[0]-b[0], a[1]-b[1]))
        if dd(s['G'], s['S']) < 175 or dd(s['X'], s['S']) < 220 or dd(s['PM'], s['S']) < 220 or dd(s['G'], s['PM']) < 110 or dd(s['G'], [300, 420]) < 200: continue
        sc = score(s)
        if (sc[0], sc[1]) > (cur[0], cur[1]): cur, st = sc, s; print(it, cur, json.dumps(st), round(time.time()-t0), flush=True)
    print('end', cur, json.dumps(st))

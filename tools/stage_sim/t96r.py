# T96r Stage 15 피날레 다시: 평행 통로(T96i) → 핀볼처럼 흩은 반사판. 퍼즐·진입 = t96i 그대로.
import sys, numpy as np, t96i as I, sim24 as S
LF = I.LF

def noinput():
    """퍼즐 WIN 입력(추진을 옛 WIN 프레임에서 자름) A, Bc, 별 여부."""
    o = I.old_sets(); r0 = o['r0']; w = np.where(r0['res'] == 1)[0]
    return o['A'][w], np.minimum(o['B'][w], r0['fr'][w]), r0['got'][w], r0['fr'][w]

if __name__ == '__main__' and sys.argv[1] == 'fan':
    A, Bc, got, fr = noinput(); lay = I.old_lay(); lay['wb'] = (0, -2000, 4000, 4000); lay['G'] = None; lay['star'] = None
    sel = np.arange(0, len(A), 7)
    tr = S.run(lay, A[sel], Bc[sel], L=LF, maxf=LF+1200, trace=True)['tr']; T = np.array([np.stack(t) for t in tr])
    for dt in (0, 30, 60, 90, 120, 180):
        P = np.array([T[min(int(fr[sel][k])-1-LF+dt, T.shape[0]-1), :, k] for k in range(len(sel))])
        ang = np.degrees(np.arctan2(P[:, 3], P[:, 2])); sp = np.hypot(P[:, 2], P[:, 3])
        for nm, m in (('base', ~got[sel]), ('star', got[sel])):
            print(dt, nm, 'x %.0f..%.0f y %.0f..%.0f ang %.0f..%.0f (p5 %.0f p95 %.0f) sp %.0f..%.0f' % (P[m, 0].min(), P[m, 0].max(), P[m, 1].min(), P[m, 1].max(), ang[m].min(), ang[m].max(), np.percentile(ang[m], 5), np.percentile(ang[m], 95), sp[m].min(), sp[m].max()))

def rays(dt=150, step=1):
    """입력 없이 진입한 길을 빈 넓은 맵에서 진입 + dt 프레임의 (x,y,vx,vy) — 행성 영향권 밖 직선 구간."""
    A, Bc, got, fr = noinput(); lay = I.old_lay(); lay['wb'] = (0, -3000, 5000, 5000); lay['G'] = None; lay['star'] = None
    sel = np.arange(0, len(A), step)
    tr = S.run(lay, A[sel], Bc[sel], L=LF, maxf=LF+int(fr.max())+dt+5, trace=True)['tr']; T = np.array([np.stack(t) for t in tr])
    P = np.array([T[min(int(fr[sel][k])-1-LF+dt, T.shape[0]-1), :, k] for k in range(len(sel))])
    return P, got[sel]

def waist(P):
    d = P[:, 2:4] / np.hypot(P[:, 2], P[:, 3])[:, None]; M = np.zeros((2, 2)); b = np.zeros(2)
    for p, u in zip(P[:, :2], d):
        Q = np.eye(2) - np.outer(u, u); M += Q; b += Q @ p
    c = np.linalg.solve(M, b); n = np.stack([-d[:, 1], d[:, 0]], 1); dist = ((P[:, :2]-c)*n).sum(1)
    return c, dist

if __name__ == '__main__' and sys.argv[1] == 'waist':
    P, got = rays()
    for nm, m in (('all', slice(None)), ('base', ~got), ('star', got)):
        c, dist = waist(P[m]); print(nm, len(P[m]), 'src %.0f,%.0f' % tuple(c), 'perp p5..p95 %.1f..%.1f max %.1f' % (np.percentile(dist, 5), np.percentile(dist, 95), np.abs(dist).max()))

F1B = np.array([1008.0, 111.0]); F1S = np.array([1025.0, 231.0])  # 'waist' 결과: 기본·별 길 가상 점광원

def ell_pt(F1, F2, K, th):
    u = np.array([np.cos(np.radians(th)), np.sin(np.radians(th))]); d = np.asarray(F2, float) - F1
    r = (K*K - d @ d) / (2*(K - u @ d)); return F1 + r*u

OFF = [0.0]; FL_EXT = [25.0]; FL_OFF = [8.0]; OFFK = [0.0]  # 실제 판 = 설계 선에서 OFF + OFFK·cos(입사각)만큼 뒤로(선체 앞 10.5 + 접촉 9)  # 범퍼 꺾은선을 타원 바깥으로 미는 거리(우주선 선체·판 두께만큼 먼저 닿는 것 보정)
def arc(F1, F2, K, th0, th1, n):
    """F1→F2 타원(합 K)의 th0..th1(도) 부분을 판 n장 꺾은선으로(바깥 법선으로 OFF[0]만큼)."""
    pts = []
    for t in np.linspace(th0, th1, n+1):
        p = ell_pt(F1, F2, K, t); a = (p-F1)/np.hypot(*(p-F1)); b = (p-np.asarray(F2, float))/np.hypot(*(p-np.asarray(F2, float)))
        nn = (a+b)/np.hypot(*(a+b)); ci = np.sqrt(max(0.0, (1 + a @ b)/2)); pts.append(p + (OFF[0] + OFFK[0]*ci)*nn)
    return [(pts[i], pts[i+1]) for i in range(n)]

def board(a, b, ext=0.0):
    a = np.asarray(a, float); b = np.asarray(b, float); c = (a+b)/2; v = b-a
    return dict(p=(round(float(c[0]), 1), round(float(c[1]), 1)), ang=round(float(np.arctan2(v[1], v[0])), 4), len=round(float(np.hypot(*v)+ext), 1))

def mirror_pt(P, a, b):
    a = np.asarray(a, float); u = (np.asarray(b, float)-a); u /= np.hypot(*u); w = np.asarray(P, float)-a
    return a + 2*(w @ u)*u - w

def build(F2, rb, nb, ns, flats=(), thb=(50, 86), ths=(82, 110), sjoin=None, W=None, H=648, rs=None):
    """곡면 범퍼(기본·별 두 타원, 초점 F2) + 그 뒤 평판들. rb = 기본 길 가운데 각도(68°)에서 범퍼까지 거리.
    flats = [(t, ang)]: 수렴 원뿔을 범퍼→초점 길의 t 비율 자리에서 가로지르는 평판(각도 ang 도), 상을 거울에 비춰 다음으로.
    별 타원 합 Ks는 두 호가 thb[1]·ths[0] 경계에서 만나도록(sjoin 없으면 자동)."""
    F2 = np.asarray(F2, float)
    pb = F1B + rb*np.array([np.cos(np.radians(68)), np.sin(np.radians(68))]); Kb = np.hypot(*(pb-F1B)) + np.hypot(*(pb-F2))
    # 별 호: 기본 호 왼쪽 끝 점(thb[1])을 지나는 별 타원
    pj = ell_pt(F1B, F2, Kb, thb[1]) if sjoin is None else np.asarray(sjoin, float)
    if rs is not None: pj = F1S + rs*np.array([np.cos(np.radians(96)), np.sin(np.radians(96))])
    Ks = np.hypot(*(pj-F1S)) + np.hypot(*(pj-F2))
    segs = arc(F1B, F2, Kb, thb[0], thb[1], nb) + arc(F1S, F2, Ks, ths[0], ths[1], ns)
    lay = I.old_lay(); RF = list(lay['refl']); boards = [board(a, b) for a, b in segs]
    # 수렴 원뿔 가장자리(범퍼 양 끝) → 초점
    ends = [segs[0][0], segs[nb-1][1], segs[nb][0], segs[-1][1]]
    E = np.array(ends); img = F2.copy(); fl = []
    for t, hd in flats:  # t = 지금 원뿔(가장자리 → 상) 길의 비율, hd = 원뿔 가운데 줄이 판에서 나갈 방향(도)
        if isinstance(t, tuple):  # ('y', 값) 또는 ('x', 값): 원뿔 가운데가 그 좌표인 자리
            ax = 1 if t[0] == 'y' else 0; m0 = E.mean(0)[ax]; t = (t[1] - m0) / (img[ax] - m0)
        C = E + t*(img - E); c = C.mean(0)
        din = img - E.mean(0); din /= np.hypot(*din); dout = np.array([np.cos(np.radians(hd)), np.sin(np.radians(hd))])
        nrm = dout - din; nrm /= np.hypot(*nrm); u = np.array([-nrm[1], nrm[0]]); n = nrm
        s = []
        for e in E:
            dv = img - e; den = dv @ n
            if abs(den) < 1e-6: continue
            k = ((c - e) @ n) / den; s.append(((e + k*dv) - c) @ u)
        a = c + (min(s)-FL_EXT[0])*u; b = c + (max(s)+FL_EXT[0])*u
        side = np.sign((E.mean(0) - c) @ n); fo = FL_OFF[0] + OFFK[0]*abs(din @ n)
        fl.append(board(a - side*fo*n, b - side*fo*n))  # 실제 판은 접촉 거리만큼 뒤로
        E = np.array([mirror_pt(e + (((c - e) @ n) / ((img-e) @ n))*(img-e), a, b) for e in E]); img = mirror_pt(img, a, b)
    lay['refl'] = RF + boards + fl; lay['_F2'] = tuple(F2)
    lay['G'] = (round(float(img[0])), round(float(img[1])))
    xs = [b['p'][0] for b in boards+fl] + [img[0]]
    lay['wb'] = (0, 0, W or int(np.ceil((max(xs)+150)/8)*8), H)
    return lay

def quick(lay, maxf=LF+3000):
    A, Bc, got, fr = noinput(); r = S.run(lay, A, Bc, L=LF, maxf=maxf)
    return float((r['res'] == 1).mean()), float((r['res'][~got] == 1).mean()), float((r['res'][got] == 1).mean()), {int(k): int(v) for k, v in zip(*np.unique(r['res'], return_counts=True))}, r

if __name__ == '__main__' and sys.argv[1] == 'try1':
    for F2 in ((1350, 250), (1450, 300), (1300, 150)):
        for rb in (380, 450):
            lay = build(F2, rb, 6, 4); q = quick(lay)
            print(F2, rb, 'G', lay['G'], 'all %.3f base %.3f star %.3f' % q[:3], q[3], 'bounce med', int(np.median(q[4]['bounces'])))

def diag(lay, maxf=LF+1500):
    A, Bc, got, fr = noinput(); P, g2 = rays()
    ang = np.degrees(np.arctan2(P[:, 3], P[:, 2]))
    o = S.run(lay, A, Bc, L=LF, maxf=maxf, trace=True); T = np.array([np.stack(t) for t in o['tr']])
    G = np.array(lay['G']); dmin = np.hypot(T[:, 0, :]-G[0], T[:, 1, :]-G[1]).min(0)
    miss = o['res'] != 1
    h, e = np.histogram(ang[miss], bins=np.arange(50, 112, 4)); ht, _ = np.histogram(ang, bins=e)
    print('miss by angle:', ' '.join('%d:%d/%d' % (e[i], h[i], ht[i]) for i in range(len(h)) if ht[i]))
    print('miss dmin p10/50/90 %.0f %.0f %.0f' % tuple(np.percentile(dmin[miss], (10, 50, 90))), 'bounces miss', np.bincount(o['bounces'][miss]))
    return o

if __name__ == '__main__' and sys.argv[1] == 'diag':
    diag(build((1350, 250), 380, 6, 4))

def hits(lay, A, Bc, maxf=LF+1500, nb0=1):
    """각 입력이 마지막으로 맞은 판 번호(lay['refl'] 기준)와 그 뒤 직선이 Goal에서 비껴가는 거리(부호)."""
    o = S.run(lay, A, Bc, L=LF, maxf=maxf, trace=True); T = np.array([np.stack(t) for t in o['tr']])
    G = np.array(lay['G'], float); RF = lay['refl']
    C = np.array([b['p'] for b in RF]); U = np.array([[np.cos(b['ang']), np.sin(b['ang'])] for b in RF]); Ln = np.array([b['len'] for b in RF])
    seq = []; miss = []
    for k in range(T.shape[2]):
        v = T[:, 2:4, k]; ch = np.where(np.abs(np.angle((v[1:, 0]+1j*v[1:, 1])/(v[:-1, 0]+1j*v[:-1, 1]+1e-9))) > 0.15)[0] + 1
        s = []
        for i in ch:
            p = T[i, :2, k]; d = p - C; along = (d*U).sum(1); perp = np.abs(d[:, 0]*U[:, 1]-d[:, 1]*U[:, 0])
            dd = np.where(np.abs(along) <= Ln/2+12, perp, np.hypot(np.maximum(np.abs(along)-Ln/2, 0), perp)); s.append(int(np.argmin(dd)))
        seq.append(s)
        # 마지막 꺾임 뒤 직선과 Goal 사이 부호 거리
        i = ch[-1] if len(ch) else 0; p = T[i, :2, k]; u = v[i]/max(np.hypot(*v[i]), 1e-9)
        miss.append(float((G-p)[0]*u[1]-(G-p)[1]*u[0]))
    return o, seq, np.array(miss)

def rot_board(lay, j, d):
    b = dict(lay['refl'][j]); b['ang'] = round(b['ang'] + d, 5); lay = dict(lay); lay['refl'] = list(lay['refl']); lay['refl'][j] = b; return lay

def tune(lay, idx, it=4, step=2, verbose=True):
    """범퍼 판(idx)마다 각도를 고쳐 그 판에 처음 맞는 빛줄기들의 Goal 비껴감 중앙값을 0으로(수치 미분)."""
    A, Bc, got, fr = noinput(); sel = np.arange(0, len(A), step); A, Bc = A[sel], Bc[sel]
    for t in range(it):
        o, seq, miss = hits(lay, A, Bc); first = np.array([s[1] if len(s) > 1 else -1 for s in seq])
        if verbose: print('it', t, 'win %.3f' % (o['res'] == 1).mean(), flush=True)
        for j in idx:
            m = np.where(first == j)[0]
            if len(m) < 6: continue
            med = np.median(miss[m]); _, _, m2 = hits(rot_board(lay, j, np.radians(0.5)), A[m], Bc[m])
            der = (np.median(m2) - med) / np.radians(0.5)
            if abs(der) < 1: continue
            d = float(np.clip(-med/der, -np.radians(3), np.radians(3))); lay = rot_board(lay, j, d)
    o, seq, miss = hits(lay, A, Bc)
    if verbose: print('final win %.3f' % (o['res'] == 1).mean())
    return lay

def arc_pts(F1, F2, K, th0, th1, n):
    return [p for p in (ell_pt(F1, F2, K, t) for t in np.linspace(th0, th1, n+1))]

def build2(F2, rb, rs, nb, ns, G, r2, n2, thb=(50, 84), ths=(84, 103), H=648, pad=(0, 0)):
    """범퍼1(기본·별 타원, 초점 F2 실제 점) → 범퍼2(F2 → G 타원, F2에서 r2 거리, 판 n2장). pad = 범퍼2 각도 여유(도)."""
    F2 = np.asarray(F2, float); G = np.asarray(G, float)
    pb = F1B + rb*np.array([np.cos(np.radians(68)), np.sin(np.radians(68))]); Kb = np.hypot(*(pb-F1B)) + np.hypot(*(pb-F2))
    pj = F1S + rs*np.array([np.cos(np.radians(96)), np.sin(np.radians(96))]); Ks = np.hypot(*(pj-F1S)) + np.hypot(*(pj-F2))
    s1 = arc(F1B, F2, Kb, thb[0], thb[1], nb) + arc(F1S, F2, Ks, ths[0], ths[1], ns)
    ends = [s1[0][0], s1[nb-1][1], s1[nb][0], s1[-1][1]]
    angs = [np.degrees(np.arctan2(*(F2 - e)[::-1])) for e in ends]  # F2를 지나 나가는 방향
    a0, a1 = min(angs) - pad[0], max(angs) + pad[1]
    mid = np.radians((a0+a1)/2); pm = F2 + r2*np.array([np.cos(mid), np.sin(mid)]); K2 = np.hypot(*(pm-F2)) + np.hypot(*(pm-G))
    s2 = arc(F2, G, K2, a0, a1, n2)
    lay = I.old_lay(); RF = list(lay['refl'])
    lay['refl'] = RF + [board(a, b) for a, b in s1 + s2]; lay['G'] = (round(float(G[0])), round(float(G[1])))
    xs = [b['p'][0] for b in lay['refl']] + [G[0]]; lay['wb'] = (0, 0, int(np.ceil((max(xs)+120)/8)*8), H)
    lay['_n'] = (nb, ns, n2); lay['_F2'] = tuple(F2)
    return lay

def span(lay):
    P = np.array([b['p'] for b in lay['refl'][1:]]); return P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max()

if __name__ == '__main__' and sys.argv[1] == 'geo2':
    OFF[0] = 8
    for F2 in ((1350, 330), (1400, 300), (1450, 350)):
        for G, r2 in (((1500, 450), 350), ((1550, 250), 350), ((1450, 500), 300)):
            lay = build2(F2, 480, 260, 7, 4, G, r2, 8)
            print(F2, G, r2, 'span x %.0f..%.0f y %.0f..%.0f' % span(lay), 'b2', [b['p'] for b in lay['refl'][12::3]])

def hits_k(lay, A, Bc, maxf=LF+1500):
    """입력마다 [(판 번호, 꺾인 뒤 점, 방향)] 목록."""
    o = S.run(lay, A, Bc, L=LF, maxf=maxf, trace=True); T = np.array([np.stack(t) for t in o['tr']])
    RF = lay['refl']; C = np.array([b['p'] for b in RF]); U = np.array([[np.cos(b['ang']), np.sin(b['ang'])] for b in RF]); Ln = np.array([b['len'] for b in RF])
    out = []
    for k in range(T.shape[2]):
        v = T[:, 2:4, k]; z = v[:, 0]+1j*v[:, 1]; ch = np.where(np.abs(np.angle(z[1:]/(z[:-1]+1e-9))) > 0.15)[0] + 1; s = []
        for i in ch:
            p = T[i, :2, k]; d = p - C; along = (d*U).sum(1); perp = np.abs(d[:, 0]*U[:, 1]-d[:, 1]*U[:, 0])
            dd = np.hypot(np.maximum(np.abs(along)-Ln/2, 0), perp); s.append((int(np.argmin(dd)), p, v[i]/max(np.hypot(*v[i]), 1e-9)))
        out.append(s)
    return o, out

def _miss(p, u, X): return float((X-p)[0]*u[1]-(X-p)[1]*u[0])

def tune2(lay, stages, it=4, step=2, verbose=True):
    """stages = [(판 번호 목록, 그 판이 몇 번째 꺾임인지 k, 겨냥점)]: 판마다 k번째 꺾임 뒤 직선이 겨냥점을 지나게 각도를 고친다."""
    A, Bc, got, fr = noinput(); sel = np.arange(0, len(A), step); A, Bc = A[sel], Bc[sel]
    for t in range(it):
        for idx, kk, X in stages:
            o, H = hits_k(lay, A, Bc); X = np.asarray(X, float)
            if verbose and kk == stages[0][1]: print(' it', t, 'win %.3f' % (o['res'] == 1).mean(), flush=True)
            for j in idx:
                m = [i for i, s in enumerate(H) if len(s) > kk and s[kk][0] == j]
                if len(m) < 6: continue
                med = np.median([_miss(H[i][kk][1], H[i][kk][2], X) for i in m])
                _, H2 = hits_k(rot_board(lay, j, np.radians(0.5)), A[m], Bc[m])
                m2 = [_miss(s[kk][1], s[kk][2], X) for s in H2 if len(s) > kk and s[kk][0] == j]
                if len(m2) < 3: continue
                der = (np.median(m2) - med) / np.radians(0.5)
                if abs(der) < 1: continue
                lay = rot_board(lay, j, float(np.clip(-med/der, -np.radians(3), np.radians(3))))
    return lay

def stages_of(lay):
    nb, ns, n2 = lay['_n']; i1 = list(range(1, 1+nb+ns)); i2 = list(range(1+nb+ns, 1+nb+ns+n2))
    return [(i1, 1, lay['_F2']), (i2, 2, lay['G'])]

if __name__ == '__main__' and sys.argv[1] == 'try2':
    import time; t = time.time(); OFF[0] = 8
    for F2, G, r2, n2 in (((1350, 330), (1450, 500), 300, 8), ((1450, 350), (1450, 500), 300, 8), ((1450, 350), (1550, 250), 350, 10)):
        lay = build2(F2, 480, 260, 7, 4, G, r2, n2); q0 = quick(lay)[0]
        lay = tune2(lay, stages_of(lay), it=3, verbose=False); q = quick(lay)
        print(F2, G, r2, n2, 'untuned %.3f' % q0, 'all %.3f base %.3f star %.3f' % q[:3], q[3], '%.0fs' % (time.time()-t), flush=True)

def pocket(lay, back=70.0, half=80.0, front=40.0, nb_idx=None):
    """Goal 둘레 U자 주머니(뒤 벽 + 옆 벽 둘): 범퍼 가운데 → Goal 축 기준. 옆 벽은 Goal 앞 front부터 뒤 벽까지."""
    G = np.array(lay['G'], float); idx = nb_idx or range(1, len(lay['refl']))
    Cb = np.mean([lay['refl'][i]['p'] for i in idx], 0); ax = G - Cb; ax /= np.hypot(*ax); n = np.array([-ax[1], ax[0]])
    bk = G + ax*back; boards = [board(bk - n*half, bk + n*half)]
    for sgn in (-1, 1):
        boards.append(board(G - ax*front + sgn*n*half, bk + sgn*n*half))
    lay = dict(lay); lay['refl'] = list(lay['refl']) + boards; return lay

if __name__ == '__main__' and sys.argv[1] == 'pocket':
    import time; t = time.time(); OFF[0] = 8
    lay0 = build((1400, 330), 480, 7, 4, thb=(50, 84), ths=(84, 103), rs=260)
    lay0 = tune(lay0, list(range(1, 12)), it=3, verbose=False); print('bumper only %.3f' % quick(lay0)[0], flush=True)
    for back, half, front in ((70, 80, 40), (60, 70, 60), (80, 100, 20), (55, 65, 80), (90, 90, 0)):
        lay = pocket(lay0, back, half, front, range(1, 12)); q = quick(lay)
        print(back, half, front, 'all %.3f base %.3f star %.3f' % q[:3], q[3], 'cand', I.evaluate(lay, quick=True)['new_win'], '%.0fs' % (time.time()-t), flush=True)

def build_x(F2, rb, rs, nb, ns, Xj, th_b0=50, th_s1=103, **kw):
    """기본 호와 별 호가 x = Xj에서 만나게 각도를 정한 build."""
    F2 = np.asarray(F2, float)
    pb = F1B + rb*np.array([np.cos(np.radians(68)), np.sin(np.radians(68))]); Kb = np.hypot(*(pb-F1B)) + np.hypot(*(pb-F2))
    pj = F1S + rs*np.array([np.cos(np.radians(96)), np.sin(np.radians(96))]); Ks = np.hypot(*(pj-F1S)) + np.hypot(*(pj-F2))
    tb = np.linspace(60, 110, 2001); xb = np.array([ell_pt(F1B, F2, Kb, t)[0] for t in tb]); t1 = tb[np.argmin(np.abs(xb-Xj))]
    ts = np.linspace(60, 110, 2001); xs = np.array([ell_pt(F1S, F2, Ks, t)[0] for t in ts]); t0 = ts[np.argmin(np.abs(xs-Xj))]
    return build(F2, rb, nb, ns, thb=(th_b0, t1), ths=(t0, th_s1), rs=rs, **kw)

if __name__ == '__main__' and sys.argv[1] == 'xj':
    OFF[0] = 8
    for Xj in (1040, 1050, 1060, 1070):
        for rs in (240, 260, 290):
            lay = build_x((1400, 330), 480, rs, 7, 4, Xj); q = quick(lay)
            print(Xj, rs, 'all %.3f base %.3f star %.3f' % q[:3], q[3], flush=True)

def lay_from(P):
    """t96r_refine 매개변수(json) → 배치."""
    OFF[0] = P['off']; FL_EXT[0] = P['ext']; FL_OFF[0] = P['fo']
    return build_x(tuple(P['F2']), P['rb'], P['rs'], 7, 4, P['Xj'], flats=((('x', P['xa']), P['ha']), (P['tb'], P['hb'])))

def trim_flats(lay, nfl=2, margin=20.0):
    """평판(마지막 nfl장)을 실제로 맞는 구간 + margin으로 자른다(옛 표 전체 입력 기준)."""
    o = I.old_sets(); A, B = o['A'], o['B']
    out = S.run(lay, A, B, L=LF, maxf=LF+3000, trace=True); T = np.array([np.stack(t) for t in out['tr']])
    lay = dict(lay); lay['refl'] = list(lay['refl'])
    for j in range(len(lay['refl'])-nfl, len(lay['refl'])):
        b = lay['refl'][j]; c = np.array(b['p']); u = np.array([np.cos(b['ang']), np.sin(b['ang'])]); n = np.array([-u[1], u[0]])
        d = T[:, :2, :] - c[None, :, None]; al = d[:, 0]*u[0] + d[:, 1]*u[1]; pp = np.abs(d[:, 0]*n[0] + d[:, 1]*n[1])
        m = (pp < 16) & (np.abs(al) <= b['len']/2 + 2); s = al[m]
        lo, hi = max(s.min()-margin, -b['len']/2), min(s.max()+margin, b['len']/2); c2 = c + u*(lo+hi)/2
        lay['refl'][j] = dict(p=(round(float(c2[0])), round(float(c2[1]))), ang=round(b['ang'], 3), len=round(float(hi-lo)))
    return lay

def fin_lay():
    """T96r 최종 배치: t96r_best.json 그대로(판 좌표 0.1px·각도 0.0001 rad — 씬도 이 값. 반올림·자르기는 별 해법을 깨뜨림)."""
    import json, os
    lay = lay_from(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 't96r_best.json'))))
    lay.pop('_F2', None)
    # 평판 둘이 X로 겹치는 꼬리(교점 너머)를 자른다 — 선은 그대로(중심은 소수 둘째 자리), V 모서리는 교점 + 10px
    a, b = lay['refl'][-2], lay['refl'][-1]
    def ends(q):
        c = np.array(q['p']); u = np.array([np.cos(q['ang']), np.sin(q['ang'])]); return c, u
    ca, ua = ends(a); cb, ub = ends(b)
    t = np.linalg.solve(np.array([ua, -ub]).T, cb - ca); X = ca + t[0]*ua
    for j, (c, u, q) in ((-2, (ca, ua, a)), (-1, (cb, ub, b))):
        s0, s1 = -q['len']/2, q['len']/2; sx = (X - c) @ u
        if sx > 0: s1 = min(s1, sx + 10)
        else: s0 = max(s0, sx - 10)
        c2 = c + u*(s0+s1)/2; lay['refl'][j] = dict(p=(round(float(c2[0]), 2), round(float(c2[1]), 2)), ang=q['ang'], len=round(float(s1-s0), 2))
    return lay

if __name__ == '__main__' and sys.argv[1] == 'check':
    lay = fin_lay(); print('wb', lay['wb'], 'G', lay['G']); [print(' refl', b) for b in lay['refl'][1:]]
    e = I.evaluate(lay); print(e)
    o = I.old_sets(); n = S.run(lay, o['A'], o['B'], L=LF, maxf=LF+4000)
    print('res0 at 4000: new', int((n['res'] == 0).sum()), 'old', int((o['r0']['res'] == 0).sum()), 'both', int(((n['res'] == 0) & (o['r0']['res'] == 0)).sum()))
    print('new WIN on whole table', int(((n['res'] == 1) & (o['r0']['res'] != 1)).sum()), 'star kept', int(((n['res'] == 1) & n['got']).sum()), '/', int(((o['r0']['res'] == 1) & o['r0']['got']).sum()))
    for nm, a, b in (('sol', 30, 138), ('star', 30, 133), ('idle', 0, 0), ('hold', 30, 2000), ('late', 150, 260), ('wait-hold', 198, 2000), ('l0', 0, 108)):
        r = S.run(lay, [a], [b], L=LF, maxf=3000); print(nm, I.NAMES[int(r['res'][0])], int(r['fr'][0]), bool(r['got'][0]), 'bounces', int(r['bounces'][0]), 'fuel', round(float(r['fuel'][0]), 2))

if __name__ == '__main__' and sys.argv[1] == 'harness':
    # 엔진 하네스 목록: 입력 없이(진입에서 추진 자름) 무작위 180 + 실패 20 → JSON [{a,b,res,fr}]
    import json
    lay = fin_lay(); A, Bc, got, fr = noinput(); cn = S.run(lay, A, Bc, L=LF, maxf=LF+3000); rng = np.random.default_rng(0)
    pick = list(rng.choice(np.where(cn['res'] != 0)[0], 180, replace=False)) + list(rng.choice(np.where((cn['res'] != 0) & (cn['res'] != 1))[0], 20, replace=False))
    out = [dict(a=int(A[i]), b=int(Bc[i]), res=I.NAMES[int(cn['res'][i])], fr=int(cn['fr'][i]), star=bool(got[i])) for i in pick]
    json.dump(out, open(sys.argv[2], 'w')); print(len(out), {k: sum(1 for x in out if x['res'] == k) for k in ('WIN', 'PLANET', 'MAP_OUT')})

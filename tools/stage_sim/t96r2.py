# T96r2 Stage 15 피날레 다시(INBOX 2026-12-11): 띄엄띄엄 놓인 짧은 반사판 4~7장.
# 진입 길은 행성 영향권을 벗어나면 직선이고 가상 점광원 두 개(기본 F1B·별 F1S, t96r 'waist')에서 퍼진다.
# 1층 판 = 부채꼴을 각도 조각으로 나눠 조각마다 짧은 판 하나(프레넬 거울: 조각마다 반지름이 달라 판끼리 떨어짐),
# 각 판은 그 조각을 G'(= Goal을 뒤 판 B에 비춘 상)로 보낸다 → B에 튕겨 Goal. 피날레 튕김 2번(퍼즐 판 포함 3번).
import sys, json, time, numpy as np, t96r as R, t96i as I, sim24 as S
LF = I.LF; F1B, F1S = R.F1B, R.F1S
def u(th): return np.array([np.cos(np.radians(th)), np.sin(np.radians(th))])

def seg_board(F, ta, tb, r, T, off):
    """F에서 ta..tb(도) 조각을 가운데 반지름 r에서 받아 T로 보내는 판(양 끝 = 조각 경계 빛줄기와 판 선의 교점)."""
    p = F + r*u((ta+tb)/2); a = (F-p)/np.hypot(*(F-p)); b = (T-p)/np.hypot(*(T-p)); n = (a+b)/np.hypot(*(a+b))
    t = np.array([-n[1], n[0]]); ends = []
    for th in (ta, tb):
        d = u(th); k = ((p-F) @ n)/(d @ n); ends.append(F + k*d)
    e0, e1 = ends; e0 = e0 - off*n; e1 = e1 - off*n  # 접촉 거리만큼 뒤로
    return R.board(e0, e1)

def mirror(P, c, ang):
    t = np.array([np.cos(ang), np.sin(ang)]); w = np.asarray(P, float)-c; return c + 2*(w @ t)*t - w

def build(P):
    """P: G, phi(B 법선 각, 도), d(G에서 B 선까지), LB, sB, secs=[[src, ta, tb, r]], off, ext."""
    G = np.array(P['G'], float); n = u(P['phi']); c = G + P['d']*n; t = np.array([-n[1], n[0]]); cb = c + P['sB']*t
    angB = float(np.arctan2(t[1], t[0])); Gp = G + 2*P['d']*n
    lay = I.old_lay(); RF = list(lay['refl']); bd = []
    for sc in P['secs']:
        src, ta, tb, r = sc[:4]; tl = sc[4] if len(sc) > 4 else 0.0
        F = F1B if src == 0 else F1S
        b = seg_board(F, ta - P['ext'], tb + P['ext'], r, Gp, P['off']); b['ang'] = round(b['ang'] + np.radians(tl), 4); bd.append(b)
    bd.append(dict(p=(round(float(cb[0]), 1), round(float(cb[1]), 1)), ang=round(angB, 4), len=round(float(P['LB']), 1)))
    lay['refl'] = RF + bd; lay['G'] = (int(round(G[0])), int(round(G[1])))
    xs = [b['p'][0] + b['len']/2 for b in bd] + [G[0]]
    lay['wb'] = (0, 0, int(np.ceil((max(xs)+150)/8)*8), 648)
    return lay

def segs(lay):
    out = []
    for b in lay['refl'][1:]:
        c = np.array(b['p']); t = np.array([np.cos(b['ang']), np.sin(b['ang'])]); out.append((c - t*b['len']/2, c + t*b['len']/2))
    return out

def seg_dist(a, b):
    def pd(p, s):
        v = s[1]-s[0]; k = np.clip((p-s[0]) @ v / (v @ v), 0, 1); return np.hypot(*(p - s[0] - k*v))
    return min(pd(a[0], b), pd(a[1], b), pd(b[0], a), pd(b[1], a))

def geo_ok(lay, gap=60, lmax=110):
    S_ = segs(lay); L = [b['len'] for b in lay['refl'][1:]]
    if max(L) > lmax: return False, 'len'
    for i in range(len(S_)):
        for j in range(i+1, len(S_)):
            if seg_dist(S_[i], S_[j]) < gap: return False, 'gap'
    ys = [p[1] for s in S_ for p in s] + [lay['G'][1]]
    if min(ys) < 40 or max(ys) > 610: return False, 'y'
    # 옛 Goal 진입 원(1008,168 r44)과 판 사이도 떨어뜨림
    for s in S_:
        if seg_dist((np.array([1008., 168.]), np.array([1008., 168.])), s) < 44 + 40: return False, 'entry'
    return True, ''

def mingap(lay):
    S_ = segs(lay); return min(seg_dist(S_[i], S_[j]) for i in range(len(S_)) for j in range(i+1, len(S_)))

def penalty(lay, gap=60, lmax=110):
    S_ = segs(lay); L = [b['len'] for b in lay['refl'][1:]]; pen = max(0.0, max(L) - lmax)/100
    for i in range(len(S_)):
        for j in range(i+1, len(S_)): pen += max(0.0, gap - seg_dist(S_[i], S_[j]))/100
    ys = [p[1] for s in S_ for p in s] + [lay['G'][1]]; pen += max(0.0, 40 - min(ys))/100 + max(0.0, max(ys) - 610)/100
    for s in S_: pen += max(0.0, 84 - seg_dist((np.array([1008., 168.]), np.array([1008., 168.])), s))/100
    return pen

def score(P, full=False):
    lay = build(P); pen = penalty(lay)
    q = R.quick(lay); w = q[4]['res'] == 1
    mb = int(np.median(q[4]['bounces'][w])) if w.any() else 0
    few = float((w & (q[4]['bounces'] < 3)).mean())
    r = S.run(lay, [30, 30], [138, 133], L=LF, maxf=3000)
    if not ((r['res'] == 1).all() and r['got'][1] and not r['got'][0]): pen += 0.2
    s = q[0] - 0.3*few - pen
    return s, ('few %.3f' % few, round(q[0], 4), round(q[1], 3), round(q[2], 3), q[3], mb, 'pen %.3f' % pen), lay, q

P0 = dict(G=[1330, 400], phi=30.0, d=40.0, LB=90.0, sB=0.0, off=8.0, ext=0.5,
          secs=[[0, 53, 57.5, 330], [0, 57.5, 63, 430], [0, 63, 72, 320], [0, 72, 84.5, 420], [1, 83, 94, 230], [1, 94, 105, 320]])

if __name__ == '__main__' and sys.argv[1] == 'one':
    P = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else P0
    s, info, lay, q = score(P); print(s, info); [print(' ', b) for b in lay['refl'][1:]]; print('G', lay['G'], 'wb', lay['wb'])
    if s > 0: print('mingap %.0f' % mingap(lay), I.evaluate(lay, quick=True))

if __name__ == '__main__' and sys.argv[1] == 'search':
    seed, TL = int(sys.argv[2]), float(sys.argv[3]); rng = np.random.default_rng(seed); t0 = time.time()
    P = json.load(open(sys.argv[4])) if len(sys.argv) > 4 and sys.argv[4] else json.loads(json.dumps(P0))
    if len(sys.argv) > 5: P['G'] = [float(sys.argv[5]), float(sys.argv[6])]; P['phi'] = float(sys.argv[7])
    best = score(P)[0]; print('start', best, flush=True)
    while time.time() - t0 < TL:
        Q = json.loads(json.dumps(P)); k = rng.integers(0, 6)
        if k == 0: Q['G'] = [Q['G'][0] + rng.normal()*25, Q['G'][1] + rng.normal()*25]
        elif k == 1: Q['phi'] += rng.normal()*8; Q['d'] = float(np.clip(Q['d'] + rng.normal()*10, 15, 140))
        elif k == 2: Q['LB'] = float(np.clip(Q['LB'] + rng.normal()*10, 40, 110)); Q['sB'] += rng.normal()*10
        elif k == 3:
            i = rng.integers(len(Q['secs'])); Q['secs'][i][3] = float(np.clip(Q['secs'][i][3] + rng.normal()*rng.choice([15, 60]), 140, 700))
        elif k == 4:
            i = rng.integers(len(Q['secs'])-1)
            if Q['secs'][i][0] == Q['secs'][i+1][0]:
                v = Q['secs'][i][2] + rng.normal()*1.5
                if Q['secs'][i][1] < v < Q['secs'][i+1][2]: Q['secs'][i][2] = Q['secs'][i+1][1] = float(v)
        elif k == 5 and rng.random() < 0.6:
            i = rng.integers(len(Q['secs'])); sc = Q['secs'][i]
            if len(sc) < 5: sc.append(0.0)
            sc[4] = float(sc[4] + rng.normal()*1.5)
        elif k == 5 and rng.random() < 0.5:
            i = rng.choice([0, len(Q['secs'])-1]); j = 1 if i == 0 else 2; Q['secs'][i][j] = float(Q['secs'][i][j] + rng.normal()*0.7)
        else: Q['off'] = float(np.clip(Q['off'] + rng.normal()*2, 0, 16)); Q['ext'] = float(np.clip(Q['ext'] + rng.normal()*0.5, 0, 3))
        s, info, lay, q = score(Q)
        if s > best:
            if penalty(lay) == 0:
                e = I.evaluate(lay, quick=True)
                if e['new_win'] or e['new_endless']: continue
            best, P = s, Q; print('%.4f' % s, info, 'gap %.0f' % mingap(lay), '%.0fs' % (time.time()-t0), flush=True)
    json.dump(P, open('_r2_best%d.json' % seed, 'w')); print('best', best)

def fin_lay():
    """T96r2 최종 배치 = t96r2_best.json(판 좌표 0.1px·각도 0.0001 rad 그대로 씬에)."""
    import os
    lay = build(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 't96r2_best.json'))))
    lay['refl'] = [dict(p=b['p'], ang=float(b['ang']), len=float(b['len'])) for b in lay['refl']]; return lay

if __name__ == '__main__' and sys.argv[1] == 'check':
    lay = fin_lay(); print('wb', lay['wb'], 'G', lay['G'], 'mingap %.0f' % mingap(lay), 'pen', penalty(lay)); [print(' refl', b) for b in lay['refl'][1:]]
    e = I.evaluate(lay); print(e)
    o = I.old_sets(); n = S.run(lay, o['A'], o['B'], L=LF, maxf=LF+4000)
    print('res0 at 4000: new', int((n['res'] == 0).sum()), 'old', int((o['r0']['res'] == 0).sum()), 'both', int(((n['res'] == 0) & (o['r0']['res'] == 0)).sum()))
    print('new WIN on whole table', int(((n['res'] == 1) & (o['r0']['res'] != 1)).sum()), 'star kept', int(((n['res'] == 1) & n['got']).sum()), '/', int(((o['r0']['res'] == 1) & o['r0']['got']).sum()))
    A, Bc, got, fr = R.noinput(); q = S.run(lay, A, Bc, L=LF, maxf=LF+3000); w = q['res'] == 1
    print('noinput %.4f base %.4f star %.4f' % (w.mean(), w[~got].mean(), w[got].mean()), 'bounces win min/med/max', q['bounces'][w].min(), int(np.median(q['bounces'][w])), q['bounces'][w].max(), 'b>=3 %.3f' % (q['bounces'][w] >= 3).mean())
    for nm, a, b in (('sol', 30, 138), ('star', 30, 133), ('idle', 0, 0), ('hold', 30, 2000), ('late', 150, 260), ('wait-hold', 198, 2000), ('l0', 0, 108)):
        r = S.run(lay, [a], [b], L=LF, maxf=3000); print(nm, I.NAMES[int(r['res'][0])], int(r['fr'][0]), bool(r['got'][0]), 'bounces', int(r['bounces'][0]), 'fuel', round(float(r['fuel'][0]), 2))

if __name__ == '__main__' and sys.argv[1] == 'harness':
    # 엔진 하네스 목록: 입력 없이(진입에서 추진 자름) 무작위 180 + 실패 20 → JSON [{a,b,res,fr}]
    lay = fin_lay(); A, Bc, got, fr = R.noinput(); cn = S.run(lay, A, Bc, L=LF, maxf=LF+3000); rng = np.random.default_rng(0)
    pick = list(rng.choice(np.where(cn['res'] != 0)[0], 180, replace=False)) + list(rng.choice(np.where((cn['res'] != 0) & (cn['res'] != 1))[0], 20, replace=False))
    out = [dict(a=int(A[i]), b=int(Bc[i]), res=I.NAMES[int(cn['res'][i])], fr=int(cn['fr'][i]), star=bool(got[i])) for i in pick]
    json.dump(out, open(sys.argv[2], 'w')); print(len(out), {k: sum(1 for x in out if x['res'] == k) for k in ('WIN', 'PLANET', 'MAP_OUT')})

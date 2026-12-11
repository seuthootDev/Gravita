# T96q Stage 10 피날레 다시: 주황 쪽 가짜 피날레(끝 = 블랙홀). 퍼즐·진짜 피날레 = t96h 그대로.
import sys, numpy as np, t96h as H, sim24 as S
AIN = (627, 423); AOUT_OLD = (180, 440)

def amber_states(maxf=1500):
    """옛 배치에서 주황 입구로 들어가는 입력과 들어가는 순간의 (x,y,vx,vy)."""
    o = H.old_sets(); A, B = o['A'], o['B']; lay = H.old_lay()
    r = o['r0']; idx = np.where((r['res'] == 5))[0]
    st = []; keep = []
    for s in range(0, len(idx), 3000):
        ii = idx[s:s+3000]
        tr = S.run(lay, A[ii], B[ii], maxf=maxf, trace=True)['tr']
        T = np.array([np.stack(t) for t in tr])  # (T,5,n)
        for k in range(len(ii)):
            d = np.hypot(T[:, 0, k]-AOUT_OLD[0], T[:, 1, k]-AOUT_OLD[1])
            j = np.where(d < 40)[0]
            if len(j) and j[0] > 0:
                st.append(T[j[0], :, k]); keep.append(ii[k])
    return np.array(keep), np.array(st)

if __name__ == '__main__' and sys.argv[1] == 'amb':
    k, st = amber_states()
    print('amber inputs', len(k))
    sp = np.hypot(st[:, 2], st[:, 3]); ang = np.degrees(np.arctan2(st[:, 3], st[:, 2]))
    for q in (0, 5, 25, 50, 75, 95, 100): print(q, '%.1f %.0f' % (np.percentile(ang, q), np.percentile(sp, q)))
    print('fuel left', st[:, 4].min(), st[:, 4].max())

BLUE_PTS = None
def blue_pts():
    lay, pairs = H.fin_lay()
    return [p for pr in pairs for p in pr] + [lay['G']], lay

def build(X0, Js, Ds, BHd, off=(0, 30), ang=90.0):
    """주황 쌍 출구 = X0(옛 (180,440) 대신). 짝 i: 앞 출구 + off + D_i·u = 입구 E_i, 출구 X_i = E_i + J_i. 끝 출구 + off + BHd = 새 블랙홀."""
    u = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))])
    lay, _ = H.fin_lay(); W = [dict(w) for w in lay['worm']]
    W[3] = dict(W[3], p=tuple(map(float, X0))); W[2] = dict(W[2], off=off); W[3]['off'] = off
    pairs = [(AIN, tuple(map(float, X0)))]
    x = np.array(X0, float)
    for J, D in zip(Js, Ds):
        e = np.round(x + np.array(off) + D*u); xx = e + np.array(J, float); k = len(W)
        W += [dict(p=(float(e[0]), float(e[1])), partner=k+1, off=off), dict(p=(float(xx[0]), float(xx[1])), partner=k, off=off)]
        pairs.append((tuple(map(float, e)), tuple(map(float, xx)))); x = xx
    bh = tuple(map(float, np.round(x + np.array(off) + np.array(BHd, float))))
    lay['worm'] = W; lay['bh'] = list(lay['bh']) + [bh]
    return lay, pairs, bh

_C = {}
def cand(maxf=2400):
    """옛 비WIN 중 주황 쪽(아래 오른쪽 x>700, y>370)에 가는 입력 + 주황 입력."""
    if 'c' in _C: return _C['c']
    o = H.old_sets(); A, B = o['A'], o['B']; lay = H.old_lay(); lay['wb'] = (0, 0, 1840, 648); lay['G'] = (-9999, -9999)
    hit = np.zeros(len(A), bool)
    for s in range(0, len(A), 3000):
        tr = S.run(lay, A[s:s+3000], B[s:s+3000], maxf=maxf, trace=True)['tr']
        T = np.array([np.stack(t) for t in tr])
        hit[s:s+3000] = ((T[:, 0, :] > 700) & (T[:, 1, :] > 370)).any(0)
    w = (o['r0']['res'] == 1) | (o['r1']['res'] == 1)
    _C['c'] = np.where(~w & hit)[0]; return _C['c']

def evaluate(lay, maxf=3000, full=False):
    o = H.old_sets(); A, B = o['A'], o['B']
    out = {}
    idx = np.arange(len(A)) if full else cand()
    for lg in (0, 1):
        r = S.run(lay, A[idx], B[idx], maxf=maxf, lag=lg)
        old = (o['r0'] if lg == 0 else o['r1'])['res'][idx]
        out['new_win%d' % lg] = int(((r['res'] == 1) & (old != 1)).sum())
        out['lost_win%d' % lg] = int(((r['res'] != 1) & (old == 1)).sum())
        out['endless%d' % lg] = int((r['res'] == 0).sum())
        if lg == 0: r0 = r
    am = (o['r0']['res'][idx] == 5)
    # 주황 입력 = 옛 배치에서 주황 출구를 지난 것
    out['amber_n'] = int(am.sum())
    return out, r0, idx

# T96q 최종 후보(t96q_search seed 2)
FX0 = (866, 413); FJS = [(129, -55), (88, -149), (101, -44), (111, -137), (148, -80)]; FDS = [80.0]*5; FBHD = (69, 80)
def fin_lay(): return build(FX0, FJS, FDS, FBHD)

if __name__ == '__main__' and sys.argv[1] == 'check':
    lay, pr, bh = fin_lay()
    print('bh', bh); [print(' pair', a, '->', b) for a, b in pr]
    o = H.old_sets(); A, B = o['A'], o['B']; NM = H.NAMES
    hl, _ = H.fin_lay()
    for lg in (0, 1):
        r = S.run(lay, A, B, maxf=4000, lag=lg); h = S.run(hl, A, B, maxf=4000, lag=lg)
        old = (o['r0'] if lg == 0 else o['r1'])['res']
        print('lag', lg, 'new_win', int(((r['res'] == 1) & (old != 1)).sum()), 'endless', int((r['res'] == 0).sum()),
              'win', int((r['res'] == 1).sum()), 'T96h win', int((h['res'] == 1).sum()),
              'same res as T96h', int((r['res'] == h['res']).sum()), '/', len(A),
              'win frames same', bool((r['fr'][h['res'] == 1] == h['fr'][h['res'] == 1]).all()),
              'star', int(((r['res'] == 1) & r['got']).sum()))
        d = np.where(r['res'] != h['res'])[0]
        print('  changed:', {(NM.get(int(a), a), NM.get(int(b), b)): int(c) for (a, b), c in zip(*np.unique(np.stack([h['res'][d], r['res'][d]], 1), axis=0, return_counts=True))} if len(d) else {})
    print('input-free (real finale):', H.evaluate(lay)['l0'], H.evaluate(lay)['l1'])
    ak, _ = amber_states(); ra = S.run(lay, A[ak], B[ak], maxf=4000)
    print('amber', len(ak), 'ride all 6 + BH', int(((ra['warped'] >= 6) & (ra['res'] == 5)).sum()),
          {NM.get(int(k), k): int(v) for k, v in zip(*np.unique(ra['res'], return_counts=True))},
          'warped hist', np.bincount(ra['warped'].astype(int)).tolist())
    for nm, a, b in (('sol', 0, 76), ('idle', 0, 0), ('amber36', 0, 36), ('amber42', 0, 42), ('amber49', 0, 49), ('item', 0, 50)):
        r = S.run(lay, [a], [b], maxf=2400); print(nm, NM.get(int(r['res'][0])), int(r['fr'][0]), bool(r['got'][0]), int(r['warped'][0]))

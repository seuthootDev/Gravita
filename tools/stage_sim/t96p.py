# T96p Stage 45 피날레(바람 띠 일직선 + 급유). 퍼즐 = T79 배치 그대로, 옛 Goal (1164,300) 자리 → 피날레 진입.
#  표 = 엔진 출발 L 0..177/3(FRB 주기 180) × 첫 추진(BF 111 = 탑승 / 0 = 출발부터) 길이 N1 0..30/2 × 충전 다음 프레임부터 N2 0..9.
#  시뮬 프레임 = 엔진 프레임 − L (엔진 결과 프레임 = 시뮬 fr + L + 1). FRB 위상 = 0.6 + L/60(t79c 표 L = 엔진 L + 36).
#  사용: python t96p.py sol | ent | wide W
import sys, numpy as np, sim26 as S
NAMES = {0: 'run', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 5: 'BH', 8: 'HEAT'}
OLDG = (1164, 300); BF = 111
LS = list(range(0, 180, 3))
def old_lay(L=0, item=None, W=1400):
    fr = dict(p=(1074, 135), cls=1, ab='frb', phase=0.6 + L/60.0)
    if item: fr['item'] = item
    return dict(ship=(110, 600), v0=(200, 0), fuel=0.5, wb=(0, 0, W, 756), G=OLDG, star=(996, 204),
                wind=[dict(p=(320, 540), size=(280, 200), ang=-90)], rail=[dict(pts=[(513, 482), (603, 422), (631, 231), (729, 181)])],
                charger=[(900, 109)], planets=[fr, dict(p=(760, 420), cls=1)])
def plans():  # (A1, B1, N2)
    P = [(a, a + n1, n2) for a in (BF, 0) for n1 in range(0, 31, 2) for n2 in range(0, 10)]
    return np.array(P, np.int64)
def go(l, P, maxf=4000, **kw):
    o1 = S.run(l, P[:, 0], P[:, 1], maxf=maxf, **kw); cf = o1['charge_f']; A2 = np.where(cf >= 0, cf + 1, 10**6)
    return S.run(l, P[:, 0], P[:, 1], A2=A2, B2=A2 + P[:, 2], maxf=maxf, **kw), A2
_O = {}
def table(mk=old_lay, key='old', maxf=4000, **kw):
    """모든 L 결과를 이어 붙임: dict(L, P(행), res, fr, got, A2)"""
    if key in _O: return _O[key]
    P = plans(); out = dict(L=[], P=[], res=[], fr=[], got=[], A2=[])
    for L in LS:
        o, A2 = go(mk(L), P, maxf=maxf, **kw)
        out['L'].append(np.full(len(P), L)); out['P'].append(P); out['res'].append(o['res']); out['fr'].append(o['fr']); out['got'].append(o['got']); out['A2'].append(A2)
    _O[key] = {k: np.concatenate(v) for k, v in out.items()}; return _O[key]
def cnt(res): return {NAMES.get(int(k), int(k)): int(v) for k, v in zip(*np.unique(res, return_counts=True))}
SOL = (('base', 102, (111, 141, 229, 234)), ('star', 81, (111, 115, 252, 274)), ('item', 108, (111, 111, 0, 0)), ('idle', 102, (0, 0, 0, 0)))
if __name__ == '__main__' and sys.argv[1] == 'sol':
    for nm, L, (a, b, a2, b2) in SOL:
        l = old_lay(L, item='gravity_down' if nm == 'item' else None)
        o = S.run(l, [a], [b], A2=[a2], B2=[b2], maxf=3000)
        print(nm, NAMES.get(int(o['res'][0])), 'engine fr', int(o['fr'][0]) + L + 1, bool(o['got'][0]), 'charge_f', int(o['charge_f'][0]))
if __name__ == '__main__' and sys.argv[1] == 'ent':
    import time; t = time.time(); T = table(); w = T['res'] == 1
    print('rows', len(w), cnt(T['res']), 'star', int((w & T['got']).sum()), '%.1fs' % (time.time() - t))
    Ls = np.unique(T['L'][w]); print('L win', Ls.min(), Ls.max(), len(Ls))
def item_lay(L, W=1400): return old_lay(L, item='gravity_down', W=W)
def entries(include_item=True):
    """WIN 줄의 진입 상태(옛 Goal 닿은 프레임) + 진입에서 추진 자른 행. 반환 [(L, item, A1, B1, A2, B2, fr)]"""
    E = []
    for key, mk in (('old', old_lay), ('item', item_lay)) if include_item else (('old', old_lay),):
        T = table(mk, key); w = np.where(T['res'] == 1)[0]
        for i in w:
            a, b, n2 = T['P'][i]; fr = int(T['fr'][i]); a2 = int(T['A2'][i])
            E.append((int(T['L'][i]), key == 'item', int(min(a, fr)), int(min(b, fr)), int(min(a2, fr)), int(min(a2 + n2, fr)), fr, bool(T['got'][i])))
    return np.array(E, np.int64)
def run_rows(mkL, E, maxf=4000, trace=False, **kw):
    """E 행마다 L별 배치로 돌림. 결과 dict(res, fr, got, ...) 원래 순서"""
    n = len(E); res = np.zeros(n, int); fr = np.zeros(n, int); got = np.zeros(n, bool); tr = [None]*n; ex = {}
    for (L, it) in set((int(e[0]), int(e[1])) for e in E):
        idx = np.where((E[:, 0] == L) & (E[:, 1] == it))[0]; e = E[idx]
        o = S.run(mkL(L, bool(it)), e[:, 2], e[:, 3], A2=e[:, 4], B2=e[:, 5], maxf=maxf, trace=trace, **kw)
        res[idx] = o['res']; fr[idx] = o['fr']; got[idx] = o['got']
        for k in ('fin_f', 'exit_f', 'charge_f'):
            ex.setdefault(k, np.zeros(n, int))[idx] = o[k]
        if trace:
            t = np.array([np.stack(q) for q in o['tr']])
            for j, i in enumerate(idx): tr[i] = t[:, :, j]
    return dict(res=res, fr=fr, got=got, tr=tr, **ex)
if __name__ == '__main__' and sys.argv[1] == 'state':
    E = entries(); print('entries', len(E), 'item', int(E[:, 1].sum()), 'star', int(E[:, 7].sum()))
    o = run_rows(lambda L, it: (item_lay if it else old_lay)(L), E, trace=True)
    st = np.array([o['tr'][i][min(E[i, 6], len(o['tr'][i]) - 1)] for i in range(len(E))])
    sp = np.hypot(st[:, 2], st[:, 3]); ang = np.degrees(np.arctan2(st[:, 3], st[:, 2]))
    for nm, m in (('all', E[:, 1] == 0), ('item', E[:, 1] == 1)):
        print(nm, 'x %.0f..%.0f y %.0f..%.0f' % (st[m, 0].min(), st[m, 0].max(), st[m, 1].min(), st[m, 1].max()),
              'ang', np.round(np.percentile(ang[m], [0, 5, 50, 95, 100]), 1), 'sp', np.round(np.percentile(sp[m], [0, 5, 50, 95, 100])),
              'fuel', np.round(np.percentile(st[m, 4], [0, 50, 100]), 2))
def drift(W=2400):
    """옛 실패(WIN 아님) 중 넓힌 맵에서 결과가 바뀌거나 더 오래 사는 줄: [(L, item, A1, B1, A2, B2)]"""
    out = []
    for key, mk in (('old', old_lay), ('item', item_lay)):
        T = table(mk, key); Tw = table(lambda L: mk(L, W=W), key + 'W%d' % W)
        m = (T['res'] != 1) & ((Tw['res'] != T['res']) | (Tw['fr'] > T['fr']))
        for i in np.where(m)[0]:
            a, b, n2 = T['P'][i]; a2 = int(T['A2'][i]); out.append((int(T['L'][i]), key == 'item', a, b, a2, a2 + n2, 0, 0))
    return np.array(out, np.int64)
if __name__ == '__main__' and sys.argv[1] == 'wide':
    W = int(sys.argv[2]); D = drift(W); print('drift rows', len(D))
    o = run_rows(lambda L, it: dict((item_lay if it else old_lay)(L, W=W), G=None), D, trace=True, maxf=3000)
    print(cnt(o['res']))
    Hh = np.zeros((10, (W + 300)//100), int)
    for t in o['tr']:
        seen = set()
        for xx, yy in t[::3, :2]:
            if -100 <= yy < 900 and -100 <= xx < W + 200: seen.add((int((yy+100)//100), int((xx+100)//100)))
        for c in seen: Hh[c] += 1
    np.set_printoptions(linewidth=250); print('cols x from -100 step 100; rows y from -100'); print(Hh)

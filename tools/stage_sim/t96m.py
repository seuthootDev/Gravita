# T96m Stage 30 피날레(웜홀 + 자기장 행성). 퍼즐 = T53 H2 배치 그대로(출발 L30), 옛 Goal (1092,108) 자리 → 피날레 진입.
#  표 = t53c 두 번 밀기 표(A1 0..180/6 × N1 1..74/3 × 충전 뒤 d 0..196/4 × N2 꾹/10/20) + 한 번 밀기(A 0..398/2 × N 1..74).
#  사용: python t96m.py ent | wide [W] | check | harness <out.json> [n]
import sys, numpy as np, sim26 as S
NAMES = {0: 'run', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 5: 'BH', 8: 'HEAT'}
LF = 30; F = 74; OLDG = (1092, 108)
def old_lay():
    return {'ship': (230, 503), 'v0': (98, -5), 'vmax': 250.0, 'wb': (0, 0, 1728, 756), 'margin': 160, 'fuel': 1.23, 'G': OLDG, 'star': (1224, 324),
            'planets': [{'p': (801, 360), 'cls': 0, 'ab': 'fire'}, {'p': (1230, 197), 'cls': 0, 'ab': 'mag', 'spin': 1}],
            'worm': [{'p': (929, 109), 'partner': 1, 'off': (0, 0)}, {'p': (1291, 544), 'partner': 0, 'off': (0, 0)}], 'charger': [(1288, 366)]}

_OLD = {}
def rows():
    if 'R' in _OLD: return _OLD['R']
    As = np.arange(0, 181, 6); N1s = np.arange(1, F+1, 3)
    AA, NN = np.meshgrid(As, N1s, indexing='ij'); A = AA.ravel(); N = NN.ravel()
    cf = S.run(old_lay(), LF+A, LF+A+N, L=LF, maxf=LF+1500)['charge_f']; ok = cf >= 0
    R = [(LF+a, LF+a+n, c+1+d, c+1+d+m) for a, n, c in zip(A[ok], N[ok], cf[ok]) for d in range(0, 200, 4) for m in (2*F, 10, 20)]
    SA, SN = np.meshgrid(np.arange(0, 400, 2), np.arange(1, F+1), indexing='ij')
    R += [(LF+a, LF+a+n, 0, 0) for a, n in zip(SA.ravel(), SN.ravel())]
    R += [(0, 0, 0, 0)]
    _OLD['R'] = np.array(R, np.int64); return _OLD['R']

def run(lay, R, maxf=LF+2400, **kw):
    return S.run(lay, R[:, 0], R[:, 1], A2=R[:, 2], B2=R[:, 3], L=LF, maxf=maxf, **kw)

def old_sets(maxf=LF+4000):
    if 'r0' not in _OLD: _OLD['r0'] = run(old_lay(), rows(), maxf=maxf)
    return rows(), _OLD['r0']

def clip(R, fr):  # 진입(옛 Goal 닿은 프레임)에서 추진 자르기
    C = R.copy(); C[:, 1] = np.minimum(C[:, 1], fr); C[:, 3] = np.minimum(C[:, 3], fr); C[:, 2] = np.minimum(C[:, 2], C[:, 3]); return C

def entry_states(lay, R, maxf=LF+2400):
    r = run(lay, R, maxf=maxf); w = np.where(r['res'] == 1)[0]
    o = run(lay, R[w], maxf=maxf, trace=True); tr = np.array([np.stack(t) for t in o['tr']])
    st = np.array([tr[min(int(r['fr'][i]) - 1 - LF, tr.shape[0]-1), :, k] for k, i in enumerate(w)])
    return r, w, st

if __name__ == '__main__' and (len(sys.argv) < 2 or sys.argv[1] == 'ent'):
    R, r0 = old_sets(); r, w, st = entry_states(old_lay(), R)
    print('rows', len(R), 'win', len(w), 'star', int(r['got'][w].sum()), 'res', {NAMES[int(k)]: int(v) for k, v in zip(*np.unique(r0['res'], return_counts=True))})
    for nm, msk in (('all', np.ones(len(w), bool)), ('star', r['got'][w].astype(bool)), ('nostar', ~r['got'][w].astype(bool))):
        s = st[msk]
        if not len(s): continue
        sp = np.hypot(s[:, 2], s[:, 3]); ang = np.degrees(np.arctan2(s[:, 3], s[:, 2]))
        print(nm, len(s), 'pos x %.0f..%.0f y %.0f..%.0f' % (s[:, 0].min(), s[:, 0].max(), s[:, 1].min(), s[:, 1].max()),
              'ang', np.round(np.percentile(ang, [0, 5, 50, 95, 100]), 1), 'sp', np.round(np.percentile(sp, [0, 5, 50, 95, 100])),
              'fuel %.2f..%.2f' % (s[:, 4].min(), s[:, 4].max()))
    for nm, T in (('base', (90, 160, 485, 505)), ('star', (60, 130, 523, 671)), ('idle', (0, 0, 0, 0))):
        q = run(old_lay(), np.array([T]), maxf=3000); print(nm, NAMES[int(q['res'][0])], int(q['fr'][0]), bool(q['got'][0]))

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'wide':
    W = int(sys.argv[2]) if len(sys.argv) > 2 else 2200; Hh = int(sys.argv[3]) if len(sys.argv) > 3 else 756
    R, r0 = old_sets(); lay = old_lay(); lay['wb'] = (0, 0, W, Hh); lay['G'] = (-9999, -9999)
    r = run(lay, R)
    print('wide res', {NAMES[int(k)]: int(v) for k, v in zip(*np.unique(r['res'], return_counts=True))})
    idx = np.where(r0['res'] != 1)[0]; sm = np.random.default_rng(0).choice(idx, min(3000, len(idx)), replace=False)
    q = run(lay, R[sm], trace=True); tr = np.array([np.stack(t) for t in q['tr']])
    x = tr[:, 0, :]; y = tr[:, 1, :]
    H = np.zeros((10, max(1, (W+200)//100)), int)
    for k in range(len(sm)):
        for xx, yy in zip(x[::5, k], y[::5, k]):
            if -100 <= yy < 900 and 0 <= xx < W+200: H[min(int((yy+100)//100), 9), int(xx//100)] += 1
    np.set_printoptions(linewidth=250); print('visits rows (y+100)/100, cols x/100 (sample %d non-WIN):' % len(sm)); print(H)

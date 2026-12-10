# T96n Stage 35 피날레(태양 + 붉은 요정 + 웜홀). 퍼즐 = T63 배치 그대로, 옛 Goal (1007,71) 자리 → 피날레 진입.
#  표 = B1 4..40/2 × A2 80..318/2 × 둘째 길이 1..31 + 꾹(999) + 한 번 밀기(B1 1..31) + 방치. sim26(lag 0).
#  사용: python t96n.py ent | wide [W] [H]
import sys, json, numpy as np, sim26 as S
NAMES = {0: 'run', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 5: 'BH', 8: 'HEAT', 9: 'STORM', 10: 'CORONA'}
OLDG = (1007, 71)
def old_lay():
    return dict(ship=(173, 403), v0=(-157, -90), fuel=0.52, vmax=600.0, wb=(0, 0, 1152, 648), G=OLDG, star=(776, 204),
                planets=[dict(p=(258, 255), cls=2, ab='sprite', fan=90)], sun=[dict(p=(697, 317), period=0)],
                storm=[dict(p=(624, 124), r=40.0)],
                worm=[dict(p=(792, 140), partner=1, off=(0, 0)), dict(p=(1056, 120), partner=0, off=(0, 0))])
_O = {}
def rows():
    if 'R' in _O: return _O['R']
    R = [(0, b1, a2, a2 + n) for b1 in range(4, 41, 2) for a2 in range(80, 320, 2) for n in list(range(1, 32)) + [999]]
    R += [(0, b1, 0, 0) for b1 in range(1, 60)] + [(0, 0, 0, 0)]
    _O['R'] = np.array(R, np.int64); return _O['R']
def run(lay, R, maxf=2400, **kw):
    return S.run(lay, R[:, 0], R[:, 1], A2=R[:, 2], B2=R[:, 3], maxf=maxf, **kw)
def old_sets(maxf=4000):
    if 'r0' not in _O: _O['r0'] = run(old_lay(), rows(), maxf=maxf)
    return rows(), _O['r0']
def clip(R, fr):
    C = R.copy(); C[:, 1] = np.minimum(C[:, 1], fr); C[:, 3] = np.minimum(C[:, 3], fr); C[:, 2] = np.minimum(C[:, 2], C[:, 3]); return C
def entry_states(lay, R, maxf=2400):
    r = run(lay, R, maxf=maxf); w = np.where(r['res'] == 1)[0]
    o = run(lay, R[w], maxf=maxf, trace=True); tr = np.array([np.stack(t) for t in o['tr']])
    st = np.array([tr[min(int(r['fr'][i]) - 1, tr.shape[0]-1), :, k] for k, i in enumerate(w)])
    return r, w, st
def entries():
    R, r0 = old_sets(); w = np.where(r0['res'] == 1)[0]; return R, r0, w, clip(R[w], r0['fr'][w])
if __name__ == '__main__' and (len(sys.argv) < 2 or sys.argv[1] == 'ent'):
    R, r0 = old_sets(); r, w, st = entry_states(old_lay(), R)
    print('rows', len(R), 'win', len(w), 'star', int(r['got'][w].sum()), 'res', {int(k): int(v) for k, v in zip(*np.unique(r0['res'], return_counts=True))})
    for nm, msk in (('all', np.ones(len(w), bool)), ('star', r['got'][w].astype(bool))):
        s = st[msk]
        if not len(s): continue
        sp = np.hypot(s[:, 2], s[:, 3]); ang = np.degrees(np.arctan2(s[:, 3], s[:, 2]))
        print(nm, len(s), 'pos x %.0f..%.0f y %.0f..%.0f' % (s[:, 0].min(), s[:, 0].max(), s[:, 1].min(), s[:, 1].max()),
              'ang', np.round(np.percentile(ang, [0, 5, 50, 95, 100]), 1), 'sp', np.round(np.percentile(sp, [0, 5, 50, 95, 100])),
              'fuel', np.round(np.percentile(s[:, 4], [0, 50, 100]), 2), 'fr', np.percentile(r['fr'][w], [0, 50, 100]))
    for nm, T in (('base', (0, 24, 154, 176)), ('star', (0, 24, 138, 162)), ('idle', (0, 0, 0, 0))):
        q = run(old_lay(), np.array([T]), maxf=3000); print(nm, NAMES.get(int(q['res'][0])), int(q['fr'][0]), bool(q['got'][0]))
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'wide':
    W = int(sys.argv[2]) if len(sys.argv) > 2 else 1800; Hh = int(sys.argv[3]) if len(sys.argv) > 3 else 648
    R, r0 = old_sets(); lay = old_lay(); lay['wb'] = (0, 0, W, Hh); lay['G'] = (-9999, -9999)
    r = run(lay, R, maxf=4000)
    print('wide res', {int(k): int(v) for k, v in zip(*np.unique(r['res'], return_counts=True))})
    idx = np.where(r0['res'] != 1)[0]; sm = np.random.default_rng(0).choice(idx, min(3000, len(idx)), replace=False)
    q = run(lay, R[sm], trace=True, maxf=3000); tr = np.array([np.stack(t) for t in q['tr']])
    x = tr[:, 0, :]; y = tr[:, 1, :]
    H = np.zeros((10, max(1, (W+200)//100)), int)
    for k in range(len(sm)):
        for xx, yy in zip(x[::5, k], y[::5, k]):
            if -100 <= yy < 900 and 0 <= xx < W+200: H[min(int((yy+100)//100), 9), int(xx//100)] += 1
    np.set_printoptions(linewidth=250); print(H)
def drift_rows(W=None, H=648):
    W = W or int(__import__('os').environ.get('T96N_W', 2000)); key = 'D%d' % W  # 옛 MAP_OUT 중 넓힌 맵에서 더 오래 사는 줄(넓힌 쪽으로 흘러가는 퍼즐 길)
    if key in _O: return _O[key]
    R, r0 = old_sets(); lay = old_lay(); lay['wb'] = (0, 0, W, H)
    r = run(lay, R, maxf=4000); m = (r0['res'] != 1) & ((r['res'] != r0['res']) | (r['fr'] > r0['fr']))
    _O[key] = R[m]; return _O[key]

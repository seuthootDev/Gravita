# T96o Stage 40 피날레(은하수 길 연쇄 + 급유 + 탈출 길). 퍼즐 = T70 배치 그대로, 옛 Goal (972,324) 자리 → 피날레 진입.
#  표 = 출발 L 150..300/5 × 추진 시작 A(출발 기준) 300..720/3 × 길이 N 0..30 + 꾹. sim26, L 은 shift(폭풍 위상)로 넣음.
#  사용: python t96o.py ent | wide [W] [H]
import sys, numpy as np, sim26 as S
NAMES = {0: 'run', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 5: 'BH', 8: 'HEAT', 9: 'STORM', 10: 'CORONA'}
OLDG = (972, 324)
RAIL0 = [(426, 375), (520, 300), (590, 180), (640, 130), (676, 133), (736, 186)]
def old_lay():
    return dict(ship=(230, 650), v0=(0, -200), fuel=0.5, wb=(0, 0, 1400, 756), G=OLDG, star=(1020, 372),
                geo=[dict(p=(230, 500), r=90.0, flip=3.0, phase=3.0)], rail=[dict(pts=RAIL0)],
                planets=[dict(p=(831, 490), cls=1)], refl=[dict(p=(514, 647), ang=-1.545, len=129.0)])
_O = {}
def rows():  # 열: L, A, B (출발 기준 프레임)
    if 'R' in _O: return _O['R']
    R = [(L, a, a + n) for L in range(150, 301, 5) for a in range(300, 721, 3) for n in list(range(0, 31)) + [999]]
    _O['R'] = np.array(R, np.int64); return _O['R']
def run(lay, R, maxf=2400, **kw):
    return S.run(lay, R[:, 1], R[:, 2], shift=R[:, 0], maxf=maxf, **kw)
def old_sets(maxf=4000):
    if 'r0' not in _O: _O['r0'] = run(old_lay(), rows(), maxf=maxf)
    return rows(), _O['r0']
def clip(R, fr):
    C = R.copy(); C[:, 2] = np.minimum(C[:, 2], fr); C[:, 1] = np.minimum(C[:, 1], C[:, 2]); return C
def entries():
    R, r0 = old_sets(); w = np.where(r0['res'] == 1)[0]; return R, r0, w, clip(R[w], r0['fr'][w])
def entry_states(lay, R, maxf=2400):
    r = run(lay, R, maxf=maxf); w = np.where(r['res'] == 1)[0]
    o = run(lay, R[w], maxf=maxf, trace=True); tr = np.array([np.stack(t) for t in o['tr']])
    st = np.array([tr[min(int(r['fr'][i]) - 1, tr.shape[0]-1), :, k] for k, i in enumerate(w)])
    return r, w, st
def cnt(r): return {NAMES.get(int(k), int(k)): int(v) for k, v in zip(*np.unique(r['res'], return_counts=True))}
SOL = (('base', (200, 425, 447)), ('star', (200, 425, 451)), ('idle', (200, 0, 0)))  # 저장 해법 625/647 - L 200
if __name__ == '__main__' and (len(sys.argv) < 2 or sys.argv[1] == 'ent'):
    import time; t = time.time()
    R, r0 = old_sets(); r, w, st = entry_states(old_lay(), R)
    print('rows', len(R), 'win', len(w), 'star', int(r['got'][w].sum()), cnt(r0), '%.1fs' % (time.time()-t))
    for nm, msk in (('all', np.ones(len(w), bool)), ('star', r['got'][w].astype(bool))):
        s = st[msk]
        if not len(s): continue
        sp = np.hypot(s[:, 2], s[:, 3]); ang = np.degrees(np.arctan2(s[:, 3], s[:, 2]))
        print(nm, len(s), 'pos x %.0f..%.0f y %.0f..%.0f' % (s[:, 0].min(), s[:, 0].max(), s[:, 1].min(), s[:, 1].max()),
              'ang', np.round(np.percentile(ang, [0, 5, 50, 95, 100]), 1), 'sp', np.round(np.percentile(sp, [0, 5, 50, 95, 100])),
              'fuel', np.round(np.percentile(s[:, 4], [0, 50, 100]), 2), 'fr', np.percentile(r['fr'][w], [0, 50, 100]))
    for nm, T in SOL:
        q = run(old_lay(), np.array([T]), maxf=3000); print(nm, NAMES.get(int(q['res'][0])), int(q['fr'][0]), bool(q['got'][0]))
def drift_rows(W=1400, H=756, lay=None):
    key = 'D%d_%d' % (W, H)  # 옛 MAP_OUT 중 넓힌 맵에서 더 오래 사는 줄
    if key in _O: return _O[key]
    R, r0 = old_sets(); l = old_lay(); l['wb'] = (0, 0, W, H)
    r = run(l, R, maxf=4000); m = (r0['res'] != 1) & ((r['res'] != r0['res']) | (r['fr'] > r0['fr']))
    _O[key] = R[m]; return _O[key]
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'wide':
    W = int(sys.argv[2]); H = int(sys.argv[3]); d = drift_rows(W, H); print('drift rows', len(d))
    l = old_lay(); l['wb'] = (0, 0, W, H); l['G'] = (-9999, -9999)
    q = run(l, d, trace=True, maxf=3000); tr = np.array([np.stack(t) for t in q['tr']])
    x = tr[:, 0, :]; y = tr[:, 1, :]; Hh = np.zeros(((H+299)//100, (W+299)//100), int)
    for k in range(len(d)):
        for xx, yy in zip(x[::5, k], y[::5, k]):
            if -100 <= yy < H+100 and -100 <= xx < W+100: Hh[int((yy+100)//100), int((xx+100)//100)] += 1
    np.set_printoptions(linewidth=250); print(Hh)

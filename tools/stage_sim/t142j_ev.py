# T142j 전체 배치(t142j_lay) 평가: 격자(t142i_g 축) 위 승리·좋은 승리(허리케인 끔·밀기 하나로는 못 이김)·창·깊이·방치·변형(캐링턴 끔·제트 무효)
# python t142j_ev.py [ST] → 표준 출력. 저장: t142j_ev.npz(W, Wh, Wc, Wj, 축)
import sys, os, json, copy, numpy as np, sim37, t142i_g as g, t142j_lay as LY
g.W_ = 2160; g.PER = 720; MF = 2700
st = tuple(int(x) for x in (sys.argv[1] if len(sys.argv) > 1 else '12,10,3,20,3').split(','))
os.environ['GMIN0'] = str(max(0, LY.REF[3] - 60)); os.environ['GMAX'] = str(LY.REF[3] + 60)
def lat(l, ax=None):
    ax = ax or g.axes(l, st); m = np.meshgrid(*ax[1:], indexing='ij'); a1, n1, gg, n2 = (x.ravel() for x in m); sh = tuple(len(x) for x in ax)
    R = np.zeros(sh, np.int8); U = np.zeros(sh, np.float32)
    for i, L in enumerate(ax[0]):
        A = L + a1; B = A + n1; A2 = B + gg; B2 = A2 + n2
        q = sim37.run(l, A, B, A2=A2, B2=B2, L=int(L), maxf=int(L) + MF); R[i] = np.asarray(q['res']).reshape(sh[1:]); U[i] = np.asarray(q['used']).reshape(sh[1:])
    return ax, R, U
def var(what):
    l = LY.base(); nG = len(LY._l['geo'])
    if what == 'hu_off': l['storm'][0]['item'] = 'ability_off'
    if what == 'car_off': l['geo'][0]['item'] = 'ability_off'
    if what == 'jet_off': [p.update(item='ability_off') for p in l['planets'] if p.get('ab') == 'giant']
    if what == 'frb_off': [p.update(item='ability_off') for p in l['planets'] if p.get('ab') == 'frb']
    return l
if __name__ == '__main__':
    l = LY.base(); ax, R, U = lat(l); W = R == 1
    idle = [L for L in range(0, 720, 2) if sim37.run(l, [10**6], [10**6], L=L, maxf=L + MF)['res'][0] == 1]
    Wh = lat(var('hu_off'), ax)[1] == 1; Wc = lat(var('car_off'), ax)[1] == 1; Wj = lat(var('jet_off'), ax)[1] == 1
    good = W & ~Wh & ~W[:, :, :1] & ~W[:, :, :, :, :1]
    u, c = np.unique(R, return_counts=True)
    print('axes', [len(a) for a in ax], 'res', dict(zip(u.tolist(), c.tolist())))
    print('W', int(W.sum()), 'good', int(good.sum()), 'idle L', idle[:10], len(idle))
    print('window any', round(float(W.any(axis=(1, 2, 3, 4)).mean()), 3), 'good', round(float(good.any(axis=(1, 2, 3, 4)).mean()), 3), 'depth good', round(g.depth(good, st), 1), 'depth W', round(g.depth(W, st), 1))
    print('hu_off W', int(Wh.sum()), 'car_off W', int(Wc.sum()), 'win&car_off', int((W & Wc).sum()), 'jet_off window', round(float(Wj.any(axis=(1, 2, 3, 4)).mean()), 3))
    print('fuel used good pct', np.percentile(U[good], [5, 50, 95]).round(2) if good.any() else None)
    np.savez('t142j_ev.npz', R=R, U=U, Wh=Wh, Wc=Wc, Wj=Wj, **{f'ax{i}': a for i, a in enumerate(ax)})

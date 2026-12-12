# T120d Stage 79 배치 확인(sim31). 배치 = t120d_c.json[KEY](G·fuel 포함). 건 주기 300(강화 → 마그네타 planets[0]). bh 대신 laser_off·mgr_off. L은 실제 출발 프레임(run(L=L)).
#  사용: python t119ac.py sum            → 출발 창·WIN 수·A/N 띠·꾹·톡·방치·레이저 무효·서리 무효·중력 끔·구조(WIN 중 끈 것)·연료 70~95%
#        python t119ac.py row L          → 그 L에서 A마다 WIN N 목록(구조 = R)
#        python t119ac.py sol L A N [x y] → 한 입력 결과(+ 별 자리)
#  env KEY(기본 a), NOCAP=1(캡슐 뺌), GX GY(Goal 덮어씀), FUEL(덮어씀), LST(10)
import os, sys, json, numpy as np
import sim31 as S
from t111g import circ, bands
D = json.load(open(os.path.join(os.path.dirname(__file__), 't120d_c.json'), encoding='utf-8'))
lay = D[os.environ.get('KEY', 'c13')]
if os.environ.get('NOCAP'): lay = dict(lay, rescue=[])
if os.environ.get('GX'): lay = dict(lay, G=[float(os.environ['GX']), float(os.environ['GY'])])
if os.environ.get('FUEL'): lay = dict(lay, fuel=float(os.environ['FUEL']))
nf = int(round(lay['fuel']*60)); PER = 300; LST = int(os.environ.get('LST', 10)); Ls = np.arange(0, PER, LST)
As = np.arange(0, int(os.environ.get('AMX', 141)), 2); Ns = np.arange(0, nf + 1)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()


def off(l, key, cond):
    return dict(l, **{key: [dict(t, item='ability_off') if cond(t) else t for t in l[key]]})


def table(l, **kw):
    W = np.zeros((len(Ls), len(AA)), bool); R = np.zeros_like(W); U = np.zeros((len(Ls), len(AA)))
    for i, L in enumerate(Ls):
        o = S.run(l, AA + L, AA + NN + L, L=int(L), maxf=int(L) + int(os.environ.get('MAXF', 1500)), **kw)
        W[i] = o['res'] == 1; R[i] = o['frz_n'] > 0; U[i] = 1 - o['fuel']/lay['fuel']
    return W, R, U


def summ():
    W, R, U = table(lay); base = W.sum(); sh = (len(Ls), len(As), len(Ns)); Wr = W.reshape(sh)
    print('fuel', lay['fuel'], 'nf', nf, 'G', lay['G'], 'WIN', int(base), 'window', circ(W.any(1))*LST,
          'Ls', [int(L) for L in Ls[W.any(1)]])
    print(' A bands', bands(As[Wr.any((0, 2))], 2), ' N bands', bands(Ns[Wr.any((0, 1))], 1))
    print(' hold(A..,N=nf)', int(Wr[:, :, -1].sum()), ' A0', int(Wr[:, 0, :].sum()), ' tap N<=2', int(Wr[:, :, :3].sum()),
          ' fuel70-95', int((W & (U >= 0.7) & (U <= 0.95)).sum()), ' frozenWIN', int((W & R).sum()))
    for L in [0, 75, 150, 225]:
        o = S.run(lay, [0], [0], L=L, maxf=L + 2400); print(' idle L', L, int(o['res'][0]), int(o['fr'][0]) - L)
    tw = lambda k: dict(lay, turret=[dict(t, item='ability_off') if t['kind'] == k else t for t in lay['turret']])
    for nm, l2, kw in [('gun_off', tw('gun'), {}), ('gun_down', dict(lay, turret=[dict(t, up=False) for t in lay['turret']]), {}),
                       ('frz_off', tw('freeze'), {}), ('laser_off', tw('laser'), {}), ('mgr_off', dict(lay, planets=[dict(p, item='ability_off') if p.get('ab') == 'magnetar' else p for p in lay['planets']]), {}),
                       ('ally', lay, dict(ally=True)), ('grav_off', lay, dict(grav=False))]:
        W2, _, _ = table(l2, **kw); print(' ', nm, int(W2.sum()), round(float(W2.sum()/max(base, 1)), 2), 'window', circ(W2.any(1))*LST,
                                          'A', bands(np.tile(AA, (len(Ls), 1))[W2], 2), flush=True)
    if lay.get('rescue'):
        NNg = np.tile(NN, (len(Ls), 1))
        if R.any(): print(' resc N mean', round(float(NNg[R].mean()), 1), 'nores N mean', round(float(NNg[W & ~R].mean()), 1),
                          'resc Ls', [int(L) for L in Ls[R.any(1)]], 'resc A', bands(np.tile(AA, (len(Ls), 1))[R], 2))


def row(L):
    o = S.run(lay, AA + L, AA + NN + L, L=L, maxf=L + 1500)
    W = (o['res'] == 1).reshape(len(As), len(Ns)); R = o['resc'].reshape(len(As), len(Ns)); res = o['res'].reshape(len(As), len(Ns))
    for i, a in enumerate(As):
        if W[i].any() or R[i].any():
            print(a, ' '.join(('%dF' if R[i, j] else '%d') % Ns[j] for j in range(len(Ns)) if W[i, j]), '| codes', np.unique(res[i]).tolist())


def sol(L, A, N, sx=None, sy=None):
    l = dict(lay, star=[sx, sy]) if sx is not None else lay
    if os.environ.get('MGI'): l = dict(l, planets=[dict(p, item=os.environ['MGI']) if p.get('ab') == 'magnetar' else p for p in l['planets']])
    o = S.run(l, [L + A], [L + A + N], L=L, maxf=L + 2400)
    print('res', int(o['res'][0]), 'fr', int(o['fr'][0]), 'flight', int(o['fr'][0]) - L, 'fuel_left', round(float(o['fuel'][0]), 3),
          'star', bool(o['got'][0]), 'frz_n', int(o['frz_n'][0]), 'gun_f', int(o['gun_f'][0]), 'mgr_f', int(o['mgr_f'][0]), 'code', int(o['res'][0]))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'sum': summ()
    elif a[0] == 'row': row(int(a[1]))
    elif a[0] == 'sol': sol(*[int(x) for x in a[1:4]], *[float(x) for x in a[4:6]])

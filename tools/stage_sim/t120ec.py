# T120e Stage 80 퍼즐 확인(t120bc 복사)(sim31, t120ac 틀). 배치 = t120e_c.json[KEY]. planets[0] = 행성 M, turret[0] = 설치탄(바람 띠), [1] = 레이저, rail[0] = 은하수 길.
#  사용: python t120ac.py sum            → 출발 창·WIN 수·A/N 띠·꾹·톡·방치·설치 무효·자기장 무효·행성 M 끔·중력 끔·ALLY·연료 70~95%
#        python t120ac.py row L          → 그 L에서 A마다 WIN N 목록
#        python t120ac.py sol L A N [x y] → 한 입력 결과(+ 별 자리)
#  env KEY(기본 a1), GX GY(Goal 덮어씀), FUEL(덮어씀), LST(10)
import os, sys, json, numpy as np
import sim31 as S
from t111g import circ, bands
D = json.load(open(os.path.join(os.path.dirname(__file__), 't120e_c.json'), encoding='utf-8'))
lay = D[os.environ.get('KEY', 'e27n')]
if os.environ.get('GX'): lay = dict(lay, G=[float(os.environ['GX']), float(os.environ['GY'])])
if os.environ.get('FUEL'): lay = dict(lay, fuel=float(os.environ['FUEL']))
nf = int(round(lay['fuel']*60)); PER = lay['turret'][0]['period']; LST = int(os.environ.get('LST', 10)); Ls = np.arange(0, PER, LST)
As = np.arange(0, int(os.environ.get('AMX', 141)), 2); Ns = np.arange(0, nf + 1)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()


def dep_off(l): return dict(l, turret=[dict(t, item='ability_off') if t['kind'] == 'deploy' else t for t in l['turret']])
def mag_off(l): return dict(l, turret=[dict(t, item='ability_off') if t['kind'] == 'laser' else t for t in l['turret']])  # 레이저 무효(지름길)
def pm(l, it): return dict(l, planets=[dict(p, item=it) if not p.get('ab') else p for p in l['planets']])


def table(l, **kw):
    W = np.zeros((len(Ls), len(AA)), bool); U = np.zeros((len(Ls), len(AA))); F = np.zeros((len(Ls), len(AA)), int)
    for i, L in enumerate(Ls):
        o = S.run(l, AA + L, AA + NN + L, L=int(L), maxf=int(L) + int(os.environ.get('MAXF', 1500)), **kw)
        W[i] = o['res'] == 1; U[i] = 1 - o['fuel']/lay['fuel']; F[i] = o['fr'] - L
    return W, U, F


def summ():
    W, U, F = table(lay); base = W.sum(); sh = (len(Ls), len(As), len(Ns)); Wr = W.reshape(sh)
    cL = Wr.sum((1, 2))
    print('fuel', lay['fuel'], 'nf', nf, 'G', lay['G'], 'WIN', int(base), 'window(any)', circ(W.any(1))*LST, 'window(30%)', circ(cL >= 0.3*cL.max())*LST,
          'Ls', [int(L) for L in Ls[W.any(1)]])
    print(' per L', {int(L): int(c) for L, c in zip(Ls, cL) if c})
    print(' A bands', bands(As[Wr.any((0, 2))], 2), ' N bands', bands(Ns[Wr.any((0, 1))], 1), ' flight med', int(np.median(F[W])) if base else 0)
    print(' hold(N=nf)', int(Wr[:, :, -1].sum()), ' A0 hold', int(Wr[:, 0, -1].sum()), ' tap N<=2', int(Wr[:, :, :3].sum()),
          ' fuel70-95', int((W & (U >= 0.7) & (U <= 0.95)).sum()))
    for L in range(0, PER, PER//8):
        o = S.run(lay, [0], [0], L=L, maxf=L + 2400); print(' idle L', L, int(o['res'][0]), int(o['fr'][0]) - L)
    for nm, l2, kw in [('dep_off', dep_off(lay), {}), ('mag_off', mag_off(lay), {}), ('pm_off', pm(lay, 'gravity_off'), {}),
                       ('pm_down', pm(lay, 'gravity_down'), {}), ('pm_up', pm(lay, 'gravity_up'), {}),
                       ('rail_off', lay, dict(rail_on=False)), ('grav_off', lay, dict(grav=False))]:
        W2, _, _ = table(l2, **kw); print(' ', nm, int(W2.sum()), round(float(W2.sum()/max(base, 1)), 2), 'window', circ(W2.any(1))*LST,
                                          'A', bands(np.tile(AA, (len(Ls), 1))[W2], 2), flush=True)


def row(L):
    o = S.run(lay, AA + L, AA + NN + L, L=L, maxf=L + 1500)
    W = (o['res'] == 1).reshape(len(As), len(Ns)); res = o['res'].reshape(len(As), len(Ns))
    for i, a in enumerate(As):
        if W[i].any(): print(a, ' '.join('%d' % Ns[j] for j in range(len(Ns)) if W[i, j]), '| codes', np.unique(res[i]).tolist())


def sol(L, A, N, sx=None, sy=None):
    l = dict(lay, star=[sx, sy]) if sx is not None else lay
    o = S.run(l, [L + A], [L + A + N], L=L, maxf=L + 2400)
    print('res', int(o['res'][0]), 'fr', int(o['fr'][0]), 'flight', int(o['fr'][0]) - L, 'fuel_left', round(float(o['fuel'][0]), 3),
          'star', bool(o['got'][0]), 'wind_f', int(o['wind_f'][0]), 'board', int(o['board_f'][0]) - L, 'exit', int(o['exit_f'][0]) - L)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'sum': summ()
    elif a[0] == 'row': row(int(a[1]))
    elif a[0] == 'sol': sol(*[int(x) for x in a[1:4]], *[float(x) for x in a[4:6]])

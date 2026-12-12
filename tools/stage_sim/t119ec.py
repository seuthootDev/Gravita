# T119e Stage 75 퍼즐 배치 확인(sim30). 배치 = t119e_c.json[KEY](G = 문(은하수 길 입구), GR 38). planets[0] = 행성 M(건 목표), [1] = FRB.
#  사용: python t119ec.py sum              → 출발 창·WIN·A/N 띠·꾹·톡·방치·건 무효·FRB 무효·봉인 무효·행성 제거·중력 끔·구조·런 길이·연료 70~95%
#        python t119ec.py row L            → 그 L에서 A마다 WIN N 목록(R = 구조)
#        python t119ec.py sol L A N [x y]  → 한 입력 결과(+ 별 자리)
#  env KEY, GX GY(문 덮어씀), FUEL, LST(10), AMX(141), MAXF(1500), LAY(json 덮어쓰기 — 키를 합침)
import os, sys, json, numpy as np
import sim30 as S
from t111g import circ, bands
from t119eg import runlen
D = json.load(open(os.path.join(os.path.dirname(__file__), 't119e_c.json'), encoding='utf-8'))
lay = D[os.environ.get('KEY', 'a3')]
if os.environ.get('LAY'): lay = dict(lay, **json.loads(os.environ['LAY']))
if os.environ.get('GX'): lay = dict(lay, G=[float(os.environ['GX']), float(os.environ['GY'])])
if os.environ.get('FUEL'): lay = dict(lay, fuel=float(os.environ['FUEL']))
nf = int(round(lay['fuel']*60)); PER = 360; LST = int(os.environ.get('LST', 10)); Ls = np.arange(0, PER, LST)
As = np.arange(0, int(os.environ.get('AMX', 141)), 2); Ns = np.arange(0, nf + 1)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
MAXF = int(os.environ.get('MAXF', 1500))


def tw(l, k): return dict(l, turret=[dict(t, item='ability_off') if t['kind'] == k else t for t in l['turret']])
def frb_off(l): return dict(l, planets=[dict(p, item='ability_off') if p.get('ab') == 'frb' else p for p in l['planets']])
def rm(l, k, it='gravity_off'): return dict(l, planets=[dict(p, item=it) if i == k else p for i, p in enumerate(l['planets'])])


def table(l, **kw):
    W = np.zeros((len(Ls), len(AA)), bool); R = np.zeros_like(W); U = np.zeros((len(Ls), len(AA))); Z = np.zeros_like(W)
    for i, L in enumerate(Ls):
        o = S.run(l, AA + L, AA + NN + L, L=int(L), maxf=int(L) + MAXF, **kw)
        W[i] = o['res'] == 1; R[i] = o['resc']; U[i] = 1 - o['fuel']/l['fuel']; Z[i] = o['seal_n'] > 0
    return W, R, U, Z


def summ():
    W, R, U, Z = table(lay); base = W.sum(); sh = (len(Ls), len(As), len(Ns)); Wr = W.reshape(sh)
    cL = Wr.sum((1, 2))
    print('fuel', lay['fuel'], 'nf', nf, 'G', lay['G'], 'WIN', int(base), 'window', circ(W.any(1))*LST, 'window30%', circ(cL >= 0.3*cL.max())*LST,
          'Ls', [int(L) for L in Ls[W.any(1)]])
    print(' A bands', bands(As[Wr.any((0, 2))], 2), ' N bands', bands(Ns[Wr.any((0, 1))], 1), ' runlen', round(runlen(Wr), 2))
    print(' hold(N=nf)', int(Wr[:, :, -1].sum()), ' A0', int(Wr[:, 0, :].sum()), ' tap N<=2', int(Wr[:, :, :3].sum()),
          ' fuel70-95', int((W & (U >= 0.7) & (U <= 0.95)).sum()), ' sealedWIN', int((W & Z).sum()), ' resc', int(R.sum()))
    for L in range(0, 360, 30):
        o = S.run(lay, [0], [0], L=L, maxf=L + 2400); print(' idle L', L, int(o['res'][0]), int(o['fr'][0]) - L, end=';')
    print()
    for nm, l2, kw in [('gun_off', tw(lay, 'gun'), {}), ('gun_down', dict(lay, turret=[dict(t, up=False) for t in lay['turret']]), {}),
                       ('shell_off', tw(lay, 'shell'), {}), ('frb_off', frb_off(lay), {}), ('rm_M', rm(lay, 0), {}), ('rm_F', rm(lay, 1), {}),
                       ('down_M', rm(lay, 0, 'gravity_down'), {}), ('down_F', rm(lay, 1, 'gravity_down'), {}), ('ab_off_all', tw(frb_off(lay), 'shell'), {}),
                       ('ally', lay, dict(ally=True)), ('grav_off', lay, dict(grav=False))]:
        W2, _, _, _ = table(l2, **kw); print(' ', nm, int(W2.sum()), round(float(W2.sum()/max(base, 1)), 2), 'window', circ(W2.any(1))*LST,
                                             'A', bands(np.tile(AA, (len(Ls), 1))[W2], 2), flush=True)
    if R.any():
        NNg = np.tile(NN, (len(Ls), 1))
        print(' resc N mean', round(float(NNg[R].mean()), 1), 'nores N mean', round(float(NNg[W & ~R].mean()), 1),
              'resc Ls', [int(L) for L in Ls[R.any(1)]], 'resc A', bands(np.tile(AA, (len(Ls), 1))[R], 2))


def row(L):
    o = S.run(lay, AA + L, AA + NN + L, L=L, maxf=L + MAXF)
    W = (o['res'] == 1).reshape(len(As), len(Ns)); R = o['resc'].reshape(len(As), len(Ns)); res = o['res'].reshape(len(As), len(Ns))
    for i, a in enumerate(As):
        if W[i].any():
            print(a, ' '.join(('%dR' if R[i, j] else '%d') % Ns[j] for j in range(len(Ns)) if W[i, j]), '| codes', np.unique(res[i]).tolist())


def sol(L, A, N, sx=None, sy=None):
    l = dict(lay, star=[sx, sy]) if sx is not None else lay
    o = S.run(l, [L + A], [L + A + N], L=L, maxf=L + 2400)
    print('res', int(o['res'][0]), 'fr', int(o['fr'][0]), 'flight', int(o['fr'][0]) - L, 'fuel_left', round(float(o['fuel'][0]), 3),
          'star', bool(o['got'][0]), 'seal_n', int(o['seal_n'][0]), 'gun_f', int(o['gun_f'][0]), 'frb_n', int(o['frb_n'][0]),
          'tow', int(o['tow_f'][0]), 'resc', bool(o['resc'][0]))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'sum': summ()
    elif a[0] == 'row': row(int(a[1]))
    elif a[0] == 'sol': sol(*[int(x) for x in a[1:4]], *[float(x) for x in a[4:6]])

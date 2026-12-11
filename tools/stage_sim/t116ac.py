# T116a Stage 66 후보 확인·해법 고르기(sim29). 사용: python t116ac.py <what> [인자]  (env KEY = CANDS 키)
#  sum       : L×A×N 표 요약 — 방치·꾹, L 창(기본·포대 무효·펄서 끔·중력 끔), A 띠, L마다 WIN A 범위와 빙결 맞은 WIN 수
#  hold      : L마다 "A부터 연료 끝까지 꾹"(사람 조작) WIN A 범위
#  row L     : 그 L의 A마다 WIN N 범위 + 빙결 여부
#  star x y  : 별을 둔 표 — 별/WIN, 별 출발 창
#  sol L A N [x y] : 한 입력(별 자리 선택) → 결과·프레임·연료·빙결
import os, sys, numpy as np
import sim29 as S
from t116ag import at_L
from t111g import with_item, circ, bands
PER = 240
CANDS = {
    'c4': ({"fuel": 0.75, "ship": [474, 218], "v0": [-60, 126], "planets": [{"cls": 1, "p": [635, 376]}], "pulsar": [{"p": [278, 264], "on": 1.0, "off": 3.0, "phase": 3.5667}],
            "turret": [{"p": [462, 465], "kind": "freeze", "aim": -88.4, "reach": 452, "period": 240, "phase": 1.8667}]}, (1068, 540)),
}
KEY = os.environ.get('KEY', 'c4'); lay0, G = CANDS[KEY]; LAY = dict(lay0, G=list(G), star=None)
nf = int(round(LAY['fuel']*60)); MAXF = int(os.environ.get('MAXF', 1500)); LST = int(os.environ.get('LST', 5)); AST = int(os.environ.get('AST', 2))
AMAX = int(os.environ.get('AMAX', 150))


def run_L(lay, L, A, B, **kw):
    return S.run(at_L(lay, int(L)), A, B, L=0, maxf=MAXF, shift=int(L), **kw)


def table(lay, Ls, As, Ns, out=None, **kw):
    AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel(); W = []
    for L in Ls:
        o = run_L(lay, L, AA, AA + NN, **kw)
        W.append((o['res'] == 1).reshape(len(As), len(Ns)))
        if out is not None: out.append(o)
    return np.array(W)


def summary(lay):
    Ls = np.arange(0, PER, LST); As = np.arange(0, AMAX + 1, AST); Ns = np.arange(0, nf + 1)
    oo = []; W = table(lay, Ls, As, Ns, out=oo)
    print('WIN', int(W.sum()), 'idle WIN', int(W[:, :, 0].sum()), 'kkuk A0', int(W[:, 0, -1].sum()), 'tok N<=2', int(W[:, :, :3].sum()))
    o0 = S.run(lay, [0], [0], L=0, maxf=3000); print('방치 res', int(o0['res'][0]), 'fr', int(o0['fr'][0]))
    print('L 창', circ(W.any((1, 2)))*LST, '/ L WIN 칸', [int(x) for x in Ls[W.any((1, 2))]])
    FZ = np.array([(o['frz_n'] > 0).reshape(len(As), len(Ns)) for o in oo])
    U = np.array([o['used'].reshape(len(As), len(Ns)) for o in oo])
    print('WIN 중 빙결', int((W & FZ).sum()), '빙결 WIN L', [int(x) for x in Ls[(W & FZ).any((1, 2))]], '안 맞은 WIN L', [int(x) for x in Ls[(W & ~FZ).any((1, 2))]])
    print('연료 70~95%', int((W & (U >= 0.70) & (U <= 0.95)).sum()))
    for nm, l2, kw in (('포대 무효', with_item(lay, 'turret', 0, 'ability_off'), {}), ('펄서 끔', lay, dict(pulsar_on_flag=False)),
                       ('중력 끔', lay, dict(grav=False))):
        W2 = table(l2, Ls, As, Ns, **kw); print(nm, 'L 창', circ(W2.any((1, 2)))*LST, 'WIN', int(W2.sum()))
    print('A 띠', bands(As[W.any((0, 2))], AST))
    for i, L in enumerate(Ls):
        if not W[i].any(): continue
        rows = [(int(As[j]), int(Ns[W[i, j]].min()), int(Ns[W[i, j]].max())) for j in range(len(As)) if W[i, j].any()]
        print('L', int(L), 'A', bands(As[W[i].any(1)], AST), 'N 앞·가운데·뒤', rows[0][1:], rows[len(rows)//2][1:], rows[-1][1:], 'cnt', int(W[i].sum()), 'frz', int((W[i] & FZ[i]).sum()))
    return W


if __name__ == '__main__':
    w = sys.argv[1]
    if w == 'sum': summary(LAY)
    elif w == 'hold':
        As = np.arange(0, 150); out = []
        for L in range(0, PER, 5):
            o = run_L(LAY, L, As, As + 600); ok = As[o['res'] == 1]; out.append(len(ok) > 0)
            print('L', L, 'hold WIN A', bands(ok, 1), 'frz', bands(As[(o['res'] == 1) & (o['frz_n'] > 0)], 1))
        print('hold 창', circ(np.array(out))*5)
    elif w == 'row':
        L = int(sys.argv[2]); As = np.arange(0, 151); Ns = np.arange(0, nf + 1)
        AA, NN = np.meshgrid(As, Ns, indexing='ij'); o = run_L(LAY, L, AA.ravel(), (AA + NN).ravel())
        W = (o['res'] == 1).reshape(len(As), len(Ns)); U = o['used'].reshape(len(As), len(Ns)); F = o['frz_n'].reshape(len(As), len(Ns))
        R = o['res'].reshape(len(As), len(Ns))
        for i, a in enumerate(As):
            if W[i].any(): print('A', a, 'N', bands(Ns[W[i]], 1), 'used%', round(100*U[i][W[i]].min()), '-', round(100*U[i][W[i]].max()), 'frz', sorted(set(F[i][W[i]].tolist())))
        if os.environ.get('FAIL'): print('fail codes at N=nf', R[:, -1].tolist())
    elif w == 'star':
        sx, sy = float(sys.argv[2]), float(sys.argv[3]); lay = dict(LAY, star=[sx, sy])
        As = np.arange(0, AMAX + 1, 2); Ns = np.arange(0, nf + 1); AA, NN = np.meshgrid(As, Ns, indexing='ij')
        win = got = 0; sl = []
        for L in range(0, PER, 5):
            o = run_L(lay, L, AA.ravel(), (AA + NN).ravel()); wv = o['res'] == 1; g = wv & o['got']
            win += wv.sum(); got += g.sum(); sl.append(g.any())
            if g.any(): print('L', L, 'star A', bands(AA.ravel()[g], 2), 'frz', sorted(set(o['frz_n'][g].tolist())))
        print('별/WIN', round(got/max(win, 1), 3), 'WIN', int(win), '별 출발 창', circ(np.array(sl))*5)
    elif w == 'sol':
        L, A, N = (int(x) for x in sys.argv[2:5]); lay = dict(LAY, star=[float(sys.argv[5]), float(sys.argv[6])]) if len(sys.argv) > 6 else LAY
        o = run_L(lay, L, [A], [A + N], trace=True)
        print('res', int(o['res'][0]), 'fr', int(o['fr'][0]), 'used', round(float(o['used'][0]), 3), 'got', bool(o['got'][0]),
              'frz', int(o['frz_n'][0]), int(o['frz_f'][0]))
        if os.environ.get('PTS'):
            for t in range(0, len(o['tr']), 10): print(t, int(o['tr'][t][0][0]), int(o['tr'][t][1][0]))

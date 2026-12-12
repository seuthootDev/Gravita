# T116e Stage 70 후보 확인·해법 고르기(sim29). 사용: python t116ec.py <what> [인자]  (env KEY = t116e_c.json 키, GX GY = Goal(문) 바꿈,
#  ITEM = 'laser'|'freeze'(그 포대 능력 무효) 또는 'rm'|'down'|'up'(행성 M 제거·약화·강화))
#  표 = L(0~299, LST) × A1(AST) × N1(1..nf) → 급유 뒤 웜홀을 지난 원소만 A2 = 웜홀 출구 + 1 + D, N2(1..N2MAX).
#  sum : 방치·한 번 밀기·탱크 안 두 번 WIN, L 창, 띠, 빙결 맞음, 포대 무효·행성 아이템 비교, 연료 70~95%
#  row L · star x y · sol L A1 N1 N2 [x y] · dsc L A1 N1 (출구 뒤 기다림 D마다 N2 띠)
import os, sys, json, numpy as np
import sim29 as S
from t116eg import at_L, kind_off, planet_item, warp_frames
from t111g import circ, bands
PER = 300
CANDS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 't116e_c.json')))
KEY = os.environ.get('KEY', 'c1'); LAY = dict(CANDS[KEY]); LAY['star'] = None
if os.environ.get('GX'): LAY['G'] = [int(os.environ['GX']), int(os.environ['GY'])]


def apply_item(lay, it):
    if it in ('laser', 'freeze'): return kind_off(lay, it)
    return planet_item(lay, {'rm': 'gravity_off', 'down': 'gravity_down', 'up': 'gravity_up'}[it])


if os.environ.get('ITEM'): LAY = apply_item(LAY, os.environ['ITEM'])
nf = int(round(LAY['fuel']*60)); MAXF = int(os.environ.get('MAXF', 1500)); LST = int(os.environ.get('LST', 5)); AST = int(os.environ.get('AST', 2))
AMAX = int(os.environ.get('AMAX', 90)); CFMAX = int(os.environ.get('CFMAX', 150)); WMAX = int(os.environ.get('WMAX', 120)); D = int(os.environ.get('D', 0))
N2MAX = int(os.environ.get('N2MAX', int(round(nf*S.CAP_RATIO)) + 4))


def run_L(lay, L, A, B, **kw):
    return S.run(at_L(lay, int(L)), A, B, L=0, maxf=MAXF, shift=int(L), **kw)


def a2_of(o, AA, NN):
    Fu = np.array([t[4] for t in o['tr']]); X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    inc = np.diff(Fu, axis=0) > 1e-9; has = inc.any(0); cf = np.where(has, inc.argmax(0) + 1, -1); has &= cf <= AA + NN + CFMAX
    wf = warp_frames(X, Y); has &= (wf > cf) & (wf <= cf + WMAX) & (wf < np.where(o['fr'] > 0, o['fr'], 10**6))
    return has, wf + 1 + D, cf, wf


def table(lay, Ls, As, star=None):
    N1s = np.arange(1, nf + 1); N2s = np.arange(1, N2MAX + 1)
    AA, NN = np.meshgrid(As, N1s, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
    W1 = np.zeros((len(Ls), len(As), len(N1s)), bool); W2 = np.zeros((len(Ls), len(As), len(N1s), len(N2s)), bool)
    FRZ = np.zeros_like(W1); ST = np.zeros_like(W2); FL = np.zeros(W2.shape)
    l2 = dict(lay, star=star) if star else lay
    for i, L in enumerate(Ls):
        o = run_L(l2, L, AA, AA + NN, trace=True)
        W1[i] = (o['res'] == 1).reshape(len(As), len(N1s)); FRZ[i] = (o['frz_n'] > 0).reshape(len(As), len(N1s))
        has, A2b, _, _ = a2_of(o, AA, NN); idx = np.where(has)[0]
        if not len(idx): continue
        I = np.repeat(idx, len(N2s)); N2 = np.tile(N2s, len(idx)); A2 = A2b[I]
        o2 = run_L(l2, L, AA[I], AA[I] + NN[I], A2=A2, B2=A2 + N2)
        ai, ni = np.unravel_index(I, (len(As), len(N1s)))
        W2[i, ai, ni, N2 - 1] = o2['res'] == 1; FL[i, ai, ni, N2 - 1] = o2['fuel']
        if star: ST[i, ai, ni, N2 - 1] = o2['got'] & (o2['res'] == 1)
    table.ST = ST; table.FL = FL; table.FRZ = FRZ
    return W1, W2


def summary(lay, label='기본'):
    Ls = np.arange(0, PER, LST); As = np.arange(0, AMAX + 1, AST)
    W1, W2 = table(lay, Ls, As); FL = table.FL; FRZ = table.FRZ
    N1s = np.arange(1, nf + 1)[None, None, :, None]; N2s = np.arange(1, N2MAX + 1)[None, None, None, :]
    inn = (N1s + N2s) <= nf; Wv = W2 & ~inn
    o0 = S.run(lay, [0], [0], L=0, maxf=3000)
    print(label, 'WIN', int(Wv.sum()), '한 번 밀기 WIN', int(W1.sum()), '탱크 안 두 번 WIN', int((W2 & inn).sum()), '방치 res', int(o0['res'][0]), 'fr', int(o0['fr'][0]))
    wl = Wv.any((1, 2, 3)) | W1.any((1, 2)); print('  L 창', circ(wl)*LST, 'L WIN', bands(Ls[wl], LST))
    print('  A1 띠', bands(As[Wv.any((0, 2, 3))], AST), 'N1 띠', bands(np.arange(1, nf + 1)[Wv.any((0, 1, 3))], 1), 'N2 띠', bands(np.arange(1, N2MAX + 1)[Wv.any((0, 1, 2))], 1))
    print('  연료 70~95% WIN', int((Wv & (FL/lay['fuel'] >= 0.05) & (FL/lay['fuel'] <= 0.30)).sum()))
    print('  빙결 맞은 1차 원소', int(FRZ.sum()), '/ 그중 WIN', int((Wv.any(3) & FRZ).sum()))
    return Wv, W1, Ls, As


if __name__ == '__main__':
    w = sys.argv[1]
    if w == 'sum':
        Wv, W1, Ls, As = summary(LAY)
        for it in (os.environ.get('ITEMS', 'freeze,laser,rm,down,up').split(',')):
            Wx, W1x, _, _ = summary(apply_item(LAY, it), it); print('   x', round(float((Wx.sum() + W1x.sum())/max(Wv.sum(), 1)), 2))
    elif w == 'row':
        L = int(sys.argv[2]); As = np.arange(0, AMAX + 1, 1); W1, W2 = table(LAY, [L], As)
        N1s = np.arange(1, nf + 1)[:, None]; N2s = np.arange(1, N2MAX + 1)[None, :]
        for j, A in enumerate(As):
            M = W2[0, j] & ((N1s + N2s) > nf)
            if M.any(): print('A1', A, 'N1', bands(np.arange(1, nf + 1)[M.any(1)], 1), 'N2', bands(np.arange(1, N2MAX + 1)[M.any(0)], 1), 'cells', int(M.sum()))
    elif w == 'star':
        sx, sy = int(sys.argv[2]), int(sys.argv[3]); Ls = np.arange(0, PER, LST); As = np.arange(0, AMAX + 1, AST)
        W1, W2 = table(LAY, Ls, As, star=[sx, sy]); ST = table.ST
        inn = (np.arange(1, nf + 1)[None, None, :, None] + np.arange(1, N2MAX + 1)[None, None, None, :]) <= nf
        ST = ST & ~inn; W2 = W2 & ~inn
        print('star WIN', int(ST.sum()), '/ WIN', int(W2.sum()), 'ratio', round(float(ST.sum()/max(W2.sum(), 1)), 2), '별 창', circ(ST.any((1, 2, 3)))*LST, 'L', bands(Ls[ST.any((1, 2, 3))], LST))
        k = np.argwhere(ST)
        for r in k[::max(1, len(k)//10)][:10]: print('  L', Ls[r[0]], 'A1', As[r[1]], 'N1', r[2] + 1, 'N2', r[3] + 1)
    elif w in ('sol', 'dsc'):
        L, A1, N1 = (int(x) for x in sys.argv[2:5]); l2 = dict(LAY)
        if w == 'sol' and len(sys.argv) > 7: l2['star'] = [int(sys.argv[6]), int(sys.argv[7])]
        o = run_L(l2, L, [A1], [A1 + N1], trace=True)
        has, A2b, cf, wf = a2_of(o, np.array([A1]), np.array([N1]))
        print('1차 res', int(o['res'][0]), 'fr', int(o['fr'][0]), 'cap', int(o['cap_n'][0]), 'cf', int(cf[0]), 'wf', int(wf[0]), 'frz', int(o['frz_n'][0]))
        if not has[0]: sys.exit()
        if w == 'sol':
            N2 = int(sys.argv[5]); a2 = int(A2b[0])
            o2 = run_L(l2, L, [A1], [A1 + N1], A2=[a2], B2=[a2 + N2], trace=True)
            print('2차 res', int(o2['res'][0]), 'fr', int(o2['fr'][0]), 'fuel', round(float(o2['fuel'][0]), 3), 'got', bool(o2['got'][0]), 'frz', int(o2['frz_n'][0]),
                  'fin_f', int(o2['fin_f'][0]), 'thrust(L기준)', [L + A1, L + A1 + N1, L + a2, L + a2 + N2])
            if os.environ.get('TR'):
                for t_ in range(0, len(o2['tr']), 20): print('   f', L + t_, [round(float(o2['tr'][t_][k][0]), 1) for k in range(5)])
        else:
            for d in range(0, 61, 3):
                a2 = int(wf[0]) + 1 + d; N2s = np.arange(1, N2MAX + 1)
                o2 = run_L(l2, L, np.full(len(N2s), A1), np.full(len(N2s), A1 + N1), A2=a2, B2=a2 + N2s)
                print('D', d, 'N2 WIN', bands(N2s[o2['res'] == 1], 1))

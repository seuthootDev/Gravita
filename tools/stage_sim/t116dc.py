# T116d Stage 69 후보 확인·해법 고르기(sim29). 사용: python t116dc.py <what> [인자]  (env KEY = CANDS 키, ITEM=1 마그네타 약화)
#  표 = L(0~299, LST) × A1(AST) × N1(1..nf) → 급유한 원소만 A2 = 급유 + 1, N2(1..N2MAX). WIN = 두 번째 밀기까지.
#  sum       : 방치·한 번 밀기·탱크 안 두 번 WIN, L 창, A1 띠, 봉인 맞음, 봉인 무효·마그네타 무효·마그네타 약화 비교, 연료 70~95%
#  row L     : 그 L의 A1마다 WIN (N1 범위, N2 범위)
#  star x y  : 별/WIN, 별 출발 창
#  sol L A1 N1 N2 [x y] : 한 입력 → 결과·프레임·연료·봉인·캡슐
import os, sys, json, numpy as np
import sim29 as S
from t116dg import at_L, seal_off, mag_item
from t111g import circ, bands
PER = 300
CANDS = {
    'a1': ({"fuel": 0.5, "ship": [656, 438], "v0": [145, -50], "planets": [{"cls": 1, "p": [610, 298]}, {"cls": 0, "p": [336, 334], "ab": "magnetar", "spin": -1, "phase": 4.8333}],
            "turret": [{"p": [114, 106], "kind": "tanker", "aim": 35.8, "reach": 542, "period": 300, "phase": 0.3167},
                       {"p": [348, 537], "kind": "shell", "aim": -71.5, "reach": 452, "period": 300, "phase": 4.7167}]}, (732, 156)),
    'b1': ({"fuel": 0.5, "ship": [379, 366], "v0": [171, 5], "planets": [{"cls": 1, "p": [351, 246]}, {"cls": 0, "p": [210, 403], "ab": "magnetar", "spin": -1, "phase": 2.35}],
            "turret": [{"p": [308, 145], "kind": "tanker", "aim": 90.6, "reach": 370, "period": 300, "phase": 4.6333},
                       {"p": [337, 462], "kind": "shell", "aim": -112.6, "reach": 296, "period": 300, "phase": 3.8333}]}, (156, 180)),
    'c1': ({"fuel": 0.5, "ship": [456, 137], "v0": [60, -133], "planets": [{"cls": 1, "p": [598, 238]}, {"cls": 0, "p": [673, 473], "ab": "magnetar", "spin": -1, "phase": 4.3333}],
            "turret": [{"p": [823, 33], "kind": "tanker", "aim": 118.6, "reach": 320, "period": 300, "phase": 4.8667},
                       {"p": [972, 128], "kind": "shell", "aim": -185.5, "reach": 432, "period": 300, "phase": 0.0}]}, (780, 516)),
    'e1': ({"fuel": 0.5, "ship": [410, 320], "v0": [-111, -87], "planets": [{"cls": 1, "p": [545, 217]}, {"cls": 0, "p": [742, 295], "ab": "magnetar", "spin": -1, "phase": 0.8}],
            "turret": [{"p": [833, 201], "kind": "tanker", "aim": 198.3, "reach": 373, "period": 300, "phase": 4.3333},
                       {"p": [671, 41], "kind": "shell", "aim": -211.9, "reach": 325, "period": 300, "phase": 4.4167}]}, (900, 228)),
    'e2': ({"fuel": 0.75, "ship": [334, 483], "v0": [198, 53], "planets": [{"cls": 1, "p": [350, 383]}, {"cls": 0, "p": [512, 500], "ab": "magnetar", "spin": -1, "phase": 0.2333}],
            "turret": [{"p": [653, 412], "kind": "tanker", "aim": 157.7, "reach": 517, "period": 300, "phase": 4.7167},
                       {"p": [421, 587], "kind": "shell", "aim": -142.0, "reach": 404, "period": 300, "phase": 4.9167}]}, (84, 420)),
    'e3': ({"fuel": 0.75, "ship": [334, 483], "v0": [198, 53], "planets": [{"cls": 1, "p": [350, 383]}, {"cls": 0, "p": [512, 500], "ab": "magnetar", "spin": -1, "phase": 0.2333}],
            "turret": [{"p": [659, 343], "kind": "tanker", "aim": 147.7, "reach": 420, "period": 300, "phase": 4.9833},
                       {"p": [421, 587], "kind": "shell", "aim": -142.0, "reach": 404, "period": 300, "phase": 4.9167}]}, (84, 460)),
}
KEY = os.environ.get('KEY', 'a1'); lay0, G = CANDS[KEY]; LAY = dict(lay0, G=list(G), star=None)
if os.environ.get('GX'): LAY['G'] = [int(os.environ['GX']), int(os.environ['GY'])]
if os.environ.get('ITEM'): LAY = mag_item(LAY, 'gravity_down')
nf = int(round(LAY['fuel']*60)); MAXF = int(os.environ.get('MAXF', 1500)); LST = int(os.environ.get('LST', 5)); AST = int(os.environ.get('AST', 2))
AMAX = int(os.environ.get('AMAX', 120)); CFMAX = int(os.environ.get('CFMAX', 150)); N2MAX = int(os.environ.get('N2MAX', int(round(nf*S.CAP_RATIO)) + 4))


def run_L(lay, L, A, B, **kw):
    return S.run(at_L(lay, int(L)), A, B, L=0, maxf=MAXF, shift=int(L), **kw)


def table(lay, Ls, As, star=None):
    """반환: W1 (L, A, N1) 한 번 밀기 WIN, W2 (L, A, N1, N2) 두 번 WIN, W2in(탱크 안), SEAL (L,A,N1) 봉인 맞음, used2"""
    N1s = np.arange(1, nf + 1); N2s = np.arange(1, N2MAX + 1)
    AA, NN = np.meshgrid(As, N1s, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
    W1 = np.zeros((len(Ls), len(As), len(N1s)), bool); W2 = np.zeros((len(Ls), len(As), len(N1s), len(N2s)), bool)
    SEAL = np.zeros_like(W1); ST = np.zeros_like(W2); FL = np.zeros(W2.shape)
    l2 = dict(lay, star=star) if star else lay
    for i, L in enumerate(Ls):
        o = run_L(l2, L, AA, AA + NN, trace=True)
        W1[i] = (o['res'] == 1).reshape(len(As), len(N1s)); SEAL[i] = (o['seal_n'] > 0).reshape(len(As), len(N1s))
        Fu = np.array([t[4] for t in o['tr']]); inc = np.diff(Fu, axis=0) > 1e-9
        has = inc.any(0); cf = np.where(has, inc.argmax(0) + 1, -1); has &= cf <= AA + NN + CFMAX; idx = np.where(has)[0]
        if not len(idx): continue
        I = np.repeat(idx, len(N2s)); N2 = np.tile(N2s, len(idx)); A2 = cf[I] + 1
        o2 = run_L(l2, L, AA[I], AA[I] + NN[I], A2=A2, B2=A2 + N2)
        ai, ni = np.unravel_index(I, (len(As), len(N1s)))
        W2[i, ai, ni, N2 - 1] = o2['res'] == 1; FL[i, ai, ni, N2 - 1] = o2['fuel']
        if star: ST[i, ai, ni, N2 - 1] = o2['got'] & (o2['res'] == 1)
    table.ST = ST; table.FL = FL; table.SEAL = SEAL
    return W1, W2


def summary(lay, label='기본'):
    Ls = np.arange(0, PER, LST); As = np.arange(0, AMAX + 1, AST)
    W1, W2 = table(lay, Ls, As); FL = table.FL; SEAL = table.SEAL
    N1s = np.arange(1, nf + 1)[None, None, :, None]; N2s = np.arange(1, N2MAX + 1)[None, None, None, :]
    inn = (N1s + N2s) <= nf; Wv = W2 & ~inn
    o0 = S.run(lay, [0], [0], L=0, maxf=3000)
    print(label, 'WIN', int(Wv.sum()), '한 번 밀기 WIN', int(W1.sum()), '탱크 안 두 번 WIN', int((W2 & inn).sum()), '방치 res', int(o0['res'][0]), 'fr', int(o0['fr'][0]))
    wl = Wv.any((1, 2, 3)); print('  L 창', circ(wl)*LST, 'L WIN', bands(Ls[wl], LST))
    print('  A1 띠', bands(As[Wv.any((0, 2, 3))], AST), 'N1 띠', bands(np.arange(1, nf + 1)[Wv.any((0, 1, 3))], 1), 'N2 띠', bands(np.arange(1, N2MAX + 1)[Wv.any((0, 1, 2))], 1))
    used = 1 - FL/lay['fuel']; print('  남은 연료 비율 WIN 중 5~30%(=사용 70~95%)', int((Wv & (FL/lay['fuel'] >= 0.05) & (FL/lay['fuel'] <= 0.30)).sum()))
    print('  봉인 맞은 1차 원소', int(SEAL.sum()), '/ 그중 WIN', int((Wv.any(3) & SEAL).sum()))
    return Wv, Ls, As


if __name__ == '__main__':
    w = sys.argv[1]
    if w == 'sum':
        Wv, Ls, As = summary(LAY)
        for nm, l2 in (('봉인 무효', seal_off(LAY)), ('마그네타 무효', mag_item(LAY, 'ability_off')), ('마그네타 약화', mag_item(LAY, 'gravity_down'))):
            Wx, _, _ = summary(l2, nm); print('   x', round(float(Wx.sum()/max(Wv.sum(), 1)), 2))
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
    elif w == 'sol':
        L, A1, N1, N2 = (int(x) for x in sys.argv[2:6]); l2 = dict(LAY)
        if len(sys.argv) > 7: l2['star'] = [int(sys.argv[6]), int(sys.argv[7])]
        o = run_L(l2, L, [A1], [A1 + N1], trace=True)
        Fu = np.array([t[4][0] for t in o['tr']]); cf = int(np.argmax(np.diff(Fu) > 1e-9)) + 1 if (np.diff(Fu) > 1e-9).any() else -1
        print('1차 res', int(o['res'][0]), 'fr', int(o['fr'][0]), 'cap', int(o['cap_n'][0]), 'cf', cf, 'seal', int(o['seal_n'][0]))
        if cf > 0:
            o2 = run_L(l2, L, [A1], [A1 + N1], A2=[cf + 1], B2=[cf + 1 + N2])
            print('2차 res', int(o2['res'][0]), 'fr', int(o2['fr'][0]), 'fuel', round(float(o2['fuel'][0]), 3), 'got', bool(o2['got'][0]), 'seal', int(o2['seal_n'][0]),
                  'mgr_f', int(o2['mgr_f'][0]), 'thrust(L기준)', [L + A1, L + A1 + N1, L + cf + 1, L + cf + 1 + N2])

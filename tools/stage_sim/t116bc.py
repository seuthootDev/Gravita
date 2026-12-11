# T116b Stage 67 후보 확인·해법 고르기(sim29). 사용: python t116bc.py <what> [인자]  (env KEY = CANDS 키)
#  sum          : 1차(L×A1×N1) + 2차(급유 + 1부터 N2) 표 요약 — 방치·꾹·급유선 없음·2차 없음 WIN, L 창(기본·레이저 무효·화염 무효),
#                 연료 70~95% WIN, L마다 A1 띠·N1 범위·N2 범위, N2 최대(급유 뒤 꾹)도 WIN 비율
#  hold         : 사람 조작 "A1부터 N1, 급유 뒤 끝까지 꾹" L마다 WIN 수
#  star x y     : 별을 둔 표 — 별/WIN, 별 출발 창
#  sol L A1 N1 D2 N2 [x y] : 한 입력 → 결과·프레임·연료·급유 프레임·열 최고  (2차 시작 = 급유 프레임 + 1 + D2)
import os, sys, json, numpy as np
import sim29 as S
from t116bg import at_L, laser_off, fire_off, no_tanker
from t111g import circ, bands
PER = 300
CANDS = {
    'a': ({"fuel": 0.75, "ship": [89, 368], "v0": [82, 198], "planets": [{"cls": 1, "p": [269, 384]}, {"cls": 1, "p": [609, 345], "ab": "fire"}],
           "turret": [{"p": [440, 330], "kind": "tanker", "aim": 33.8, "reach": 324, "period": 300, "phase": 4.4667},
                      {"p": [350, 452], "kind": "laser", "aim": -41.4, "reach": 253, "period": 300, "phase": 1.15}]}, (540, 108)),
    'b': ({"fuel": 0.75, "ship": [823, 185], "v0": [-129, -184], "planets": [{"cls": 1, "p": [680, 281]}, {"cls": 1, "p": [170, 357], "ab": "fire"}],
           "turret": [{"p": [100, 40], "kind": "tanker", "aim": 85.4, "reach": 414, "period": 300, "phase": 3.8833},
                      {"p": [385, 610], "kind": "laser", "aim": -115.7, "reach": 340, "period": 300, "phase": 4.9667}]}, (396, 300)),
    'd1': ({"fuel": 1.0, "ship": [286, 245], "v0": [-56, -218], "planets": [{"cls": 1, "p": [386, 214]}, {"cls": 0, "p": [463, 512], "ab": "fire"}],
            "turret": [{"p": [289, 344], "kind": "tanker", "aim": 11.7, "reach": 466, "period": 300, "phase": 0.1},
                       {"p": [472, 287], "kind": "laser", "aim": -73.8, "reach": 319, "period": 300, "phase": 3.95}]}, (636, 84)),
    'd2': ({"fuel": 1.0, "ship": [286, 245], "v0": [-56, -218], "planets": [{"cls": 1, "p": [386, 214]}, {"cls": 0, "p": [463, 512], "ab": "fire"}],
            "turret": [{"p": [289, 344], "kind": "tanker", "aim": 11.7, "reach": 466, "period": 300, "phase": 0.1},
                       {"p": [556, 307], "kind": "laser", "aim": -61.5, "reach": 452, "period": 300, "phase": 2.1167}]}, (852, 108)),
    'e1': ({"fuel": 0.5, "ship": [726, 511], "v0": [-157, 69], "planets": [{"cls": 1, "p": [682, 392], "ab": "fire"}],
            "turret": [{"p": [481, 234], "kind": "tanker", "aim": 28.5, "reach": 376, "period": 300, "phase": 3.55},
                       {"p": [734, 127], "kind": "laser", "aim": 80.9, "reach": 324, "period": 300, "phase": 1.4833}]}, (948, 324)),
    'e2': ({"fuel": 0.6, "ship": [726, 511], "v0": [-157, 69], "planets": [{"cls": 1, "p": [682, 392], "ab": "fire"}, {"cls": 0, "p": [1041, 105]}],
            "turret": [{"p": [481, 234], "kind": "tanker", "aim": 28.5, "reach": 376, "period": 300, "phase": 3.55},
                       {"p": [598, 100], "kind": "laser", "aim": 56.9, "reach": 241, "period": 300, "phase": 2.8833}]}, (948, 252)),
}
KEY = os.environ.get('KEY', 'a'); lay0, G = CANDS[KEY]; LAY = dict(lay0, G=list(G), star=None)
nf = int(round(LAY['fuel']*60)); MAXF = int(os.environ.get('MAXF', 1500)); LST = int(os.environ.get('LST', 5)); AST = int(os.environ.get('AST', 2))
AMAX = int(os.environ.get('AMAX', 100)); N2MAX = int(round(nf*S.CAP_RATIO)) + 8


def cap_frame(lay, L, A, B):
    o = S.run(at_L(dict(lay, G=None), int(L)), A, B, L=0, maxf=MAXF, trace=True)
    if not len(o['tr']): return np.full(len(A), -1)
    Fu = np.array([t[4] for t in o['tr']]); inc = np.diff(Fu, axis=0) > 1e-9
    return np.where(inc.any(0), inc.argmax(0) + 1, -1)


def table(lay, L, D2=0, **kw):
    """L 하나: (A1, N1) 1차 결과 + 급유한 것의 (A1, N1, N2) 2차 결과. 반환 W1 (A,N1), W2 (A,N1,N2), U2, cf"""
    As = np.arange(0, AMAX + 1, AST); N1s = np.arange(0, nf + 1); N2s = np.arange(0, N2MAX + 1)
    AA, NN = np.meshgrid(As, N1s, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
    lL = at_L(lay, int(L))
    o1 = S.run(lL, AA, AA + NN, L=0, maxf=MAXF, **kw)
    cf = cap_frame(lay, L, AA, AA + NN) if 'grav' not in kw else np.full(len(AA), -1)
    W1 = (o1['res'] == 1).reshape(len(As), len(N1s))
    W2 = np.zeros((len(As), len(N1s), len(N2s)), bool); U2 = np.zeros_like(W2, float)
    idx = np.where(cf >= 0)[0]
    if len(idx):
        I = np.repeat(idx, len(N2s)); N2 = np.tile(N2s, len(idx)); A2 = cf[I] + 1 + D2
        o2 = S.run(lL, AA[I], AA[I] + NN[I], L=0, A2=A2, B2=A2 + N2, maxf=MAXF, **kw)
        w = (o2['res'] == 1).reshape(len(idx), len(N2s)); u = o2['used'].reshape(len(idx), len(N2s))
        W2.reshape(-1, len(N2s))[idx] = w; U2.reshape(-1, len(N2s))[idx] = u
    return As, N1s, N2s, W1, W2, U2, cf.reshape(len(As), len(N1s))


def summary(lay):
    Ls = np.arange(0, PER, LST); rows = []; T = []
    for L in Ls: T.append(table(lay, L))
    As, N1s, N2s = T[0][:3]
    W1 = np.array([t[3] for t in T]); W2a = np.array([t[4] for t in T]); U2 = np.array([t[5] for t in T])
    OV = (N1s[:, None] + N2s[None, :] > nf)[None, None]; W2 = W2a & OV
    print('탱크 안 두 번 밀기 WIN(급유 불필요)', int((W2a & ~OV).sum()))
    o0 = S.run(lay, [0], [0], L=0, maxf=3000); print('방치(L0) res', int(o0['res'][0]), 'fr', int(o0['fr'][0]))
    print('2차 없는 WIN(급유 무관)', int(W1.sum()), '/ 방치 WIN', int(W1[:, :, 0].sum()), '/ N2=0 WIN', int(W2[..., 0].sum()))
    print('WIN(2차)', int(W2.sum()), 'L 창', circ(W2.any((1, 2, 3)))*LST, 'L 칸', [int(x) for x in Ls[W2.any((1, 2, 3))]])
    print('연료 70~95%', int((W2 & (U2 >= 0.70) & (U2 <= 0.95)).sum()), '/ N2 최대(꾹)도 WIN 비율', round(float(W2[..., -1].sum()/max(W2.any(3).sum(), 1)), 2))
    for nm, l2 in (('레이저 무효', laser_off(lay)), ('화염 무효', fire_off(lay))):
        Wx = []; Wx1 = []
        for L in Ls:
            t = table(l2, L); Wx.append(t[4] & OV[0]); Wx1.append(t[3])
        Wx = np.array(Wx); Wx1 = np.array(Wx1)
        print(nm, 'L 창', circ((Wx.any((1, 2, 3)) | Wx1.any((1, 2))))*LST, 'WIN2', int(Wx.sum()), 'WIN1', int(Wx1.sum()))
    print('A1 띠', bands(As[W2.any((0, 2, 3))], AST))
    for i, L in enumerate(Ls):
        if not W2[i].any(): continue
        a = As[W2[i].any((1, 2))]; n1 = N1s[W2[i].any((0, 2))]; n2 = N2s[W2[i].any((0, 1))]
        print('L', int(L), 'A1', bands(a, AST), 'N1', bands(n1, 1), 'N2', bands(n2, 1), 'cnt', int(W2[i].sum()))


if __name__ == '__main__':
    w = sys.argv[1]
    if w == 'sum': summary(LAY)
    elif w == 'hold':
        for L in range(0, PER, 5):
            As, N1s, N2s, W1, W2, U2, cf = table(LAY, L)
            print('L', L, 'N2=끝 WIN', int(W2[..., -1].sum()), 'A1', bands(As[W2[..., -1].any(1)], AST))
    elif w == 'star':
        sx, sy = float(sys.argv[2]), float(sys.argv[3]); lay = dict(LAY, star=[sx, sy]); win = got = 0; sl = []
        As = np.arange(0, AMAX + 1, AST); N1s = np.arange(0, nf + 1); N2s = np.arange(0, N2MAX + 1)
        for L in range(0, PER, 5):
            AA, NN = np.meshgrid(As, N1s, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
            cf = cap_frame(lay, L, AA, AA + NN); idx = np.where(cf >= 0)[0]
            if not len(idx): sl.append(False); continue
            I = np.repeat(idx, len(N2s)); N2 = np.tile(N2s, len(idx)); A2 = cf[I] + 1
            o = S.run(at_L(lay, L), AA[I], AA[I] + NN[I], L=0, A2=A2, B2=A2 + N2, maxf=MAXF)
            wv = o['res'] == 1; g = wv & o['got']; win += wv.sum(); got += g.sum(); sl.append(g.any())
            if g.any(): print('L', L, 'star A1', bands(AA[I][g], AST), 'N1', bands(NN[I][g], 1), 'N2', bands(N2[g], 1))
        print('별/WIN', round(got/max(win, 1), 3), 'WIN', int(win), '별 출발 창', circ(np.array(sl))*5)
    elif w == 'sol':
        L, A1, N1, D2, N2 = (int(x) for x in sys.argv[2:7])
        lay = dict(LAY, star=[float(sys.argv[7]), float(sys.argv[8])]) if len(sys.argv) > 8 else LAY
        cf = int(cap_frame(lay, L, [A1], [A1 + N1])[0]); A2 = cf + 1 + D2
        o = S.run(at_L(lay, L), [A1], [A1 + N1], L=0, A2=[A2], B2=[A2 + N2], maxf=MAXF, trace=True)
        print('res', int(o['res'][0]), 'fr', int(o['fr'][0]), 'used', round(float(o['used'][0]), 3), 'got', bool(o['got'][0]),
              'cap_f', cf, 'cap_n', int(o['cap_n'][0]), 'A2', A2, 'peak_heat', round(float(o['peak_heat'][0]), 2))
        print('엔진 입력(출발 L 기준 절대): launch', L, 'thrust', [L + A1, L + A1 + N1, L + A2, L + A2 + N2])
        if os.environ.get('PTS'):
            for t in range(0, len(o['tr']), 10): print(t, int(o['tr'][t][0][0]), int(o['tr'][t][1][0]), round(float(o['tr'][t][4][0]), 3))

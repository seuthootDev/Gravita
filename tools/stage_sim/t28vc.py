# T28 Stage 15 (b) 최종 검사 틀: 출발 L30, 추진 [30+A, 30+A+N). 정상 WIN 표(A마다 N 창), 연료 띠, 필수성(정거장 끔 N≤F, 반사판 끔, 중력 끔), 방치.
# 사용: python t28vc.py "<lay>"   (lay에 'G', 선택 'star')
import sys, numpy as np, sim11 as S
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 7: 'PULSAR'}; LF = 30
def one(lay, A, B, **kw):
    o = S.run(lay, [A], [B], L=LF, maxf=LF+3000, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0]), int(o['charge_f'][0]), int(o['bounces'][0])
def table(lay, As, lens, **kw):
    AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel()+LF; N = NN.ravel()
    o = S.run(lay, A, A+N, L=LF, maxf=LF+1800, **kw)
    return (o['res'] == 1).reshape(AA.shape), o['got'].reshape(AA.shape), o['used'].reshape(AA.shape), o
if __name__ == '__main__':
    lay = eval(sys.argv[1]); F = int(round(lay['fuel']*60))
    As = np.arange(0, 400, 2); lens = np.arange(0, int(F*1.4)+60)
    W, G, U, o = table(lay, As, lens)
    print('idle', one(lay, 0, 0), ' hold-all', one(lay, LF, LF+600))
    for k, kw, ln in (('charger off', dict(charger_on=False), lens[lens <= F]), ('refl off', dict(refl_on=False), lens), ('grav off', dict(grav=False), lens)):
        print(k, 'wins', int(table(lay, As, ln, **kw)[0].sum()))
    band = (U >= 0.7) & (U <= 0.95)
    print('wins', int(W.sum()), 'base', int((W & ~G).sum()), 'star', int((W & G).sum()), 'in-band base', int((W & ~G & band).sum()), 'low<70%', int((W & (U < 0.7)).sum()))
    for i in range(0, len(As), 5):
        w = lens[W[i] & ~G[i]]; s = lens[W[i] & G[i]]
        if len(w) or len(s): print('A=%3d base N %s..%s (%d)  star %s' % (As[i], w.min() if len(w) else '-', w.max() if len(w) else '-', len(w), list(s)[:12]))
    print('A with any win', [int(a) for a in As[W.any(1)]][:3], '..', int(As[W.any(1)].max()) if W.any() else None)

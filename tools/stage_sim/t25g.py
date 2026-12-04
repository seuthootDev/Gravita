# T25 배치 하나(Goal 포함)를 정확히 평가: (추진 시작 A × 길이) WIN 표, 침식, 저연료(<70%) WIN, 반사판 끔·중력 끔 WIN, 방치.
# 사용: python t25g.py "<lay>" "[(gx,gy), ...]"
import sys, numpy as np, sim11 as S
from scipy.ndimage import binary_erosion
AS = np.arange(0, 241, 2)
if len(sys.argv) > 3: AS = np.arange(*eval(sys.argv[3]))
def table(lay, maxf=1500, **kw):
    F = int(round(lay['fuel']*60)); lens = np.arange(0, F+1)
    AA, NN = np.meshgrid(AS, lens, indexing='ij')
    o = S.run(lay, AA.ravel(), (AA+NN).ravel(), L=0, maxf=maxf, **kw)
    sh = AA.shape
    return lens, (o['res'] == 1).reshape(sh), o['got'].reshape(sh), o['res'].reshape(sh), o['bounces'].reshape(sh)
def evaluate(lay):
    F = int(round(lay['fuel']*60))
    lens, W, G, R, Bn = table(lay)
    e = binary_erosion(W, np.ones((5, 9), bool), border_value=0)
    low = lens < 0.7*F
    _, Wr, _, _, _ = table(lay, refl_on=False)
    _, Wg, _, _, _ = table(lay, grav=False)
    return dict(win=int(W.sum()), ero=int(e.sum()), low=int(W[:, low].sum()), refl_off=int(Wr.sum()), grav_off=int(Wg.sum()),
                idle=int(W[:, 0].any()), star=int((W & G).sum()), nobounce=int((W & (Bn == 0)).sum()))
if __name__ == '__main__':
    lay = eval(sys.argv[1])
    for g in eval(sys.argv[2]):
        print(g, evaluate(dict(lay, G=g)))

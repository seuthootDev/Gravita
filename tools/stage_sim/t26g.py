# T26 배치 하나(Goal 포함) 정확 평가: (A × N) 한 구간 표, 연료 70~95% WIN, 저연료(<70%) WIN, 정거장 끔(한 구간·두 구간 거칠게)·중력 끔 WIN, 방치.
# 사용: python t26g.py "<lay>" "[(gx,gy), ...]"
import sys, numpy as np, sim11 as S
from scipy.ndimage import binary_erosion
AS = np.arange(0, 241, 2)
def table(lay, extra=60, maxf=1500, **kw):
    F = int(round(lay['fuel']*60)); lens = np.arange(0, int(F*1.3)+extra)
    AA, NN = np.meshgrid(AS, lens, indexing='ij')
    o = S.run(lay, AA.ravel(), (AA+NN).ravel(), L=0, maxf=maxf, **kw)
    sh = AA.shape
    return lens, (o['res'] == 1).reshape(sh), o['got'].reshape(sh), o['res'].reshape(sh), o['used'].reshape(sh), o['charge_f'].reshape(sh)
def two_seg_off(lay, **kw):  # 정거장 끔 + 두 구간(합 ≤ 지급량) 거칠게
    F = int(round(lay['fuel']*60)); A1 = []; B1 = []; A2 = []; B2 = []
    for a in range(0, 241, 8):
        for n1 in range(0, F+1, 4):
            for a2 in range(a+n1+4, a+n1+400, 12):
                n2 = F - n1; A1.append(a); B1.append(a+n1); A2.append(a2); B2.append(a2+n2)
    o = S.run(lay, np.array(A1), np.array(B1), L=0, A2=np.array(A2), B2=np.array(B2), maxf=1500, charger_on=False, **kw)
    return int((o['res'] == 1).sum()), len(A1)
def evaluate(lay, two=True):
    F = int(round(lay['fuel']*60))
    lens, W, G, R, U, C = table(lay)
    band = (U >= 0.7) & (U <= 0.95)
    e = binary_erosion(W & band, np.ones((5, 5), bool), border_value=0)
    _, Wc, _, _, _, _ = table(lay, extra=1, charger_on=False)
    _, Wg, _, _, _, _ = table(lay, grav=False)
    d = dict(win=int(W.sum()), band=int((W & band).sum()), ero=int(e.sum()), low=int((W & (U < 0.7)).sum()),
             hi=int((W & (U > 0.95)).sum()), chg_off=int(Wc.sum()), grav_off=int(Wg.sum()), idle=int(W[:, 0].any()),
             star=int((W & G).sum()), nocharge_win=int((W & (C < 0)).sum()))
    if two: d['chg_off2'] = two_seg_off(lay)
    return d
if __name__ == '__main__':
    lay = eval(sys.argv[1])
    for g in eval(sys.argv[2]):
        print(g, evaluate(dict(lay, G=g)), flush=True)

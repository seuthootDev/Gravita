# T24 배치 하나에서 Goal 후보 여러 개를 정확히(Goal 넣고) 평가: WIN 수, 침식(L±4×길이±6) 수, 저연료(<65%) WIN, 늘 켜짐/끔 WIN.
import sys, numpy as np, sim11 as S
from scipy.ndimage import binary_erosion
def wins(lay, Lstep=4, nstep=2, maxf=720, **kw):
    F = int(round(lay['fuel']*60)); pu = lay['pulsar'][0]; per = int(round((pu['on']+pu['off'])*60))
    Ls = np.arange(0, per, Lstep); lens = np.arange(0, F+1, nstep)
    W = np.zeros((len(Ls), len(lens)), bool); G = np.zeros_like(W)
    for i, L in enumerate(Ls):
        o = S.run(lay, np.full(len(lens), L), L+lens, L=int(L), maxf=int(L)+maxf, **kw)
        W[i] = o['res'] == 1; G[i] = o['got']
    return Ls, lens, W, G
def evaluate(lay):
    F = int(round(lay['fuel']*60)); pu = lay['pulsar'][0]
    Ls, lens, W, G = wins(lay)
    e = binary_erosion(W, np.ones((3, 7), bool), border_value=0)
    low = lens < 0.65*F
    on = dict(lay); on['pulsar'] = [dict(pu, on=pu['on']+pu['off'], off=0.0)]
    _, _, Won, _ = wins(on, Lstep=1000)
    _, _, Woff, _ = wins(lay, Lstep=1000, pulsar_on_flag=False)
    return dict(win=int(W.sum()), ero=int(e.sum()), low=int(W[:, low].sum()), on=int(Won.sum()), off=int(Woff.sum()), star=int((W & G).sum()))
if __name__ == '__main__':
    lay = eval(sys.argv[1])
    for g in eval(sys.argv[2]):
        l2 = dict(lay, G=g); print(g, evaluate(l2))

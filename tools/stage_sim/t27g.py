# T27 배치 하나 + Goal 후보 여러 개 정밀 평가: WIN 수, 침식(L±2×길이±3), 저연료(<70%) WIN, 늘 켜짐/끔/반사판 끔 WIN, 별.
# 사용: python t27g.py "<lay>" "[(gx,gy),...]"
import sys, numpy as np, sim11 as S
from scipy.ndimage import binary_erosion
def wins(lay, Lstep=2, nstep=1, maxf=800, Lmax=None, **kw):
    F = int(round(lay['fuel']*60)); pu = lay['pulsar'][0]; per = int(round((pu['on']+pu['off'])*60))
    Ls = np.arange(0, Lmax or per, Lstep); lens = np.arange(0, F+1, nstep)
    W = np.zeros((len(Ls), len(lens)), bool); G = np.zeros_like(W); MD = np.full(W.shape, 1e9)
    for i, L in enumerate(Ls):
        o = S.run(lay, np.full(len(lens), L), L+lens, L=int(L), maxf=int(L)+maxf, trace=True, **kw)
        W[i] = o['res'] == 1; G[i] = o['got']
        X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
        p = lay['pulsar'][0]['p']; MD[i] = np.hypot(X-p[0], Y-p[1]).min(0)
    return Ls, lens, W, G, MD
def evaluate(lay):
    F = int(round(lay['fuel']*60)); pu = lay['pulsar'][0]
    Ls, lens, W, G, MD = wins(lay)
    e = binary_erosion(W, np.ones((3, 7), bool), border_value=0)
    on = dict(lay); on['pulsar'] = [dict(pu, on=pu['on']+pu['off'], off=0.0)]
    Won = wins(on, Lmax=1)[2]; Woff = wins(lay, Lmax=1, pulsar_on_flag=False)[2]
    Wr = wins(lay, Lstep=3, refl_on=False)[2]
    return dict(win=int(W.sum()), ero=int(e.sum()), low=int(W[:, lens < 0.7*F].sum()), on=int(Won.sum()), off=int(Woff.sum()),
                refl_off=int(Wr.sum()), star=int((W & G).sum()), Lrows=int(W.any(1).sum()), mind=round(float(MD[W].min()), 1) if W.any() else None)
if __name__ == '__main__':
    lay = eval(sys.argv[1])
    for g in eval(sys.argv[2]):
        l2 = dict(lay, G=g); print(g, evaluate(l2), flush=True)

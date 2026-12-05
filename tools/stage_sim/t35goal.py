# T35 Goal 자리 정밀 지도: A × N 전부를 켬 / 얼음 끔 / 화염 끔 / 중력 끔. Goal 후보(12px)마다
#  W(70% 이상)·저연료·얼음 켬에서만 닿는 WIN(ion)·얼음 끔 닿음(ioff)·화염 끔에서만 닿음(fo)·과열 실패 중 닿기 전 지나감·끝까지 꾹 WIN·A 범위.
#  점수 = min(W, 2*ion) - 3*ioff - 2*low. 사용: python t35goal.py "<lay>" [Amax] [top]
import sys, numpy as np, sim12 as S, t33goal as G, t33r as Q
if __name__ == "__main__":
    lay = eval(sys.argv[1]); am = int(sys.argv[2]) if len(sys.argv) > 2 else 200; top = int(sys.argv[3]) if len(sys.argv) > 3 else 25
    F = int(round(lay['fuel']*60)); AA, NN = np.meshgrid(np.arange(0, am+1, 2), np.arange(0, F+1)); A = AA.ravel(); N = NN.ravel()
    Hn, o = G.reach(lay, A, N); Hi, _ = G.reach(Q.strip(lay, 'ice'), A, N); Hf, _ = G.reach(Q.strip(lay, 'fire'), A, N); Hg, _ = G.reach(lay, A, N, grav=False)
    ok70 = o['used'] >= 0.7; hold = N == F; out = []
    ys, xs = np.mgrid[0:Hn.shape[0], 0:Hn.shape[1]] * G.C
    for gy, gx in zip(*np.nonzero(Hn.any(2) & ~Hg.any(2))):
        x, y = xs[gy, gx], ys[gy, gx]
        if x < 50 or x > 1100 or y < 50 or y > 598 or (x < 380 and y < 140) or (x > 660 and y > 450): continue
        if any(np.hypot(x-p['p'][0], y-p['p'][1]) < S.PLANET[p['cls']][0] + 70 for p in lay['planets']): continue
        h = Hn[gy, gx]; W = h & ok70
        if W.sum() < 15: continue
        ion = int((W & ~Hi[gy, gx]).sum()); ioff = int(Hi[gy, gx].sum()); fo = int((Hf[gy, gx] & ~h).sum()); low = int((h & ~ok70).sum())
        aw = A[W]; sc = min(int(W.sum()), 2*ion) - 3*ioff - 2*low
        out.append((sc, int(W.sum()), low, ion, ioff, fo, int((W & hold).sum()), (int(aw.min()), int(aw.max())), int(x), int(y)))
    out.sort(reverse=True)
    print('score W low ion ioff fire_off_only holdall A_range x y')
    for r in out[:top]: print(r)

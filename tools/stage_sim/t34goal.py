# T34 배치 하나의 Goal 자리 정밀 지도(t33goal 일반화): A × N 전부를 켬 / 능력 끔 / 오브젝트 끔 / 중력 끔으로 돌리고
#  Goal 후보(12px)마다 WIN(70% 이상)·저연료·능력 끔에서만·능력 켬에서만·오브젝트 끔 WIN·끝까지 꾹 WIN을 센다.
# 사용: python t34goal.py "<lay>" [Amax] [top]
import sys, numpy as np, sim12 as S, t33goal as G, t34r as R
MODE = "both"
if __name__ == "__main__":
    MODE = sys.argv[4] if len(sys.argv) > 4 else "both"
    lay = eval(sys.argv[1]); am = int(sys.argv[2]) if len(sys.argv) > 2 else 200; top = int(sys.argv[3]) if len(sys.argv) > 3 else 25
    F = int(round(lay['fuel']*60)); AA, NN = np.meshgrid(np.arange(0, am+1, 2), np.arange(0, int(F*1.3)+1)); A = AA.ravel(); N = NN.ravel()
    Hn, o = G.reach(lay, A, N); Ha, _ = G.reach(lay, A, N, ability_on=False); Ho, _ = G.reach(lay, A, N, **R.obj_off(lay)); Hg, _ = G.reach(lay, A, N, grav=False)
    ok70 = o['used'] >= 0.7; hold = N >= F; out = []
    ys, xs = np.mgrid[0:Hn.shape[0], 0:Hn.shape[1]] * G.C
    for gy, gx in zip(*np.nonzero(Hn.any(2) & ~Hg.any(2))):
        x, y = xs[gy, gx], ys[gy, gx]
        if x < 50 or x > 1100 or y < 50 or y > 598 or (x < 380 and y < 140) or (x > 660 and y > 450): continue
        if any(np.hypot(x-p['p'][0], y-p['p'][1]) < S.PLANET[p['cls']][0] + 70 for p in lay['planets']): continue
        h = Hn[gy, gx]; W = h & ok70
        if W.sum() < 20: continue
        abo = int((Ha[gy, gx] & ~h).sum()); abn = int((W & ~Ha[gy, gx]).sum()); oo = int(Ho[gy, gx].sum())
        aw = A[W]
        sc = min(int(W.sum()), abo+abn) - 3*oo if MODE != "brake" else min(int(W.sum()), 2*abn) - 2*int((h & ~ok70).sum()) - 3*oo
        out.append((sc, int(W.sum()), int((h & ~ok70).sum()), abo, abn, oo, int((W & hold).sum()), (int(aw.min()), int(aw.max())), int(x), int(y)))
    out.sort(reverse=True)
    print('score W low ab_off_only ab_on_only obj_off_W holdall_W A_range x y')
    for r in out[:top]: print(r)

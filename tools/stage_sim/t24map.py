# T24 Stage 11(펄서 입문) Goal 지도. 출발 L(펄서 한 주기) × 출발 직후 추진 길이.
# 조건: 정상(N) / 펄서 늘 켜짐(ON) / 펄서 끔(OFF, 중력 끔과 같음: 중력원이 펄서 하나).
# 좋은 칸 '#' = N으로 K개 이상 닿고, ON·OFF로는 어떤 길이로도 못 닿고, N에서 연료 65% 미만으로 못 닿는다.
# 사용: python t24map.py "<lay dict>" [K]
import sys, numpy as np, sim11 as S
CELL = 24
def cells(lay, Ls, lens, maxf=900, **kw):
    LL, NN = np.meshgrid(Ls, lens); L = LL.ravel(); N = NN.ravel()
    H = np.zeros((648//CELL+1, 1152//CELL+1, len(L)), bool)
    # 출발 L이 다르면 run을 따로(L 인자는 스칼라)
    for li in np.unique(L):
        idx = np.where(L == li)[0]
        o = S.run(lay, np.full(len(idx), li), li + N[idx], L=int(li), maxf=maxf, trace=True, **kw)
        X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
        alive = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr']-1, len(X))[None, :]
        gx = np.round(X/CELL).astype(int); gy = np.round(Y/CELL).astype(int)
        m = alive & (gx >= 0) & (gx < H.shape[1]) & (gy >= 0) & (gy < H.shape[0])
        fi, si = np.nonzero(m)
        H[gy[fi, si], gx[fi, si], idx[si]] = True
    return H, L, N
def goodmap(lay, K=8, Lstep=6, nstep=3):
    F = int(round(lay['fuel']*60)); pu = lay['pulsar'][0]
    per = int(round((pu['on']+pu['off'])*60))
    Ls = np.arange(0, per, Lstep); lens = np.arange(0, F+1, nstep)
    Hn, L, N = cells(lay, Ls, lens)
    on = dict(lay); on['pulsar'] = [dict(pu, on=pu['on']+pu['off'], off=0.0)]
    Hon, _, _ = cells(on, Ls[:1], lens)
    Hoff, _, _ = cells(lay, Ls[:1], lens, pulsar_on_flag=False)
    low = N < 0.65*F
    good = (Hn[:, :, ~low].sum(2) >= K) & ~Hn[:, :, low].any(2) & ~Hon.any(2) & ~Hoff.any(2)
    return good, Hn, L, N, Hon, Hoff
if __name__ == '__main__':
    lay = eval(sys.argv[1]); K = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    good, Hn, L, N, Hon, Hoff = goodmap(lay, K)
    marks = {(round(lay['ship'][1]/CELL), round(lay['ship'][0]/CELL)): 'S'}
    for p in lay['pulsar']: marks[(round(p['p'][1]/CELL), round(p['p'][0]/CELL))] = 'P'
    cnt = Hn.sum(2)
    for r in range(good.shape[0]):
        row = ''
        for c in range(good.shape[1]):
            row += marks.get((r, c), '#' if good[r, c] else ('o' if (Hon[r, c].any() or Hoff[r, c].any()) else ('+' if cnt[r, c] else '.')))
        print('%4d ' % (r*CELL) + row)
    print('good cells', int(good.sum()))

# T18: 웜홀 없이 단일 추진 전체(A, 길이)로 닿는 곳 ASCII 지도(40px 칸). '#'=닿음, '.'=못 닿음, P/B/S 표시.
import sys, numpy as np, sim10 as S
def reach(lay, amax=300, astep=3, maxf=900, cell=40):
    F = int(round(lay['fuel']*60))
    AA, LL = np.meshgrid(np.arange(0, amax, astep), np.arange(0, F+1, 2)); A = AA.ravel(); B = A+LL.ravel()
    o = S.run(lay, A, B, maxf=maxf, trace=True)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    alive = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr']-1, len(X))[None, :]
    H = np.zeros((648//cell+1, 1152//cell+1), int)
    gx = np.round(X/cell).astype(int); gy = np.round(Y/cell).astype(int)
    m = alive & (gx >= 0) & (gx < H.shape[1]) & (gy >= 0) & (gy < H.shape[0])
    np.add.at(H, (gy[m], gx[m]), 1)
    return H
if __name__ == '__main__':
    lay = eval(sys.argv[1]); H = reach(lay); cell = 40
    marks = {}
    for p in lay.get('planets', []): marks[(round(p['p'][1]/cell), round(p['p'][0]/cell))] = 'P'
    for b in lay.get('bh', []): marks[(round(b[1]/cell), round(b[0]/cell))] = 'B'
    marks[(round(lay['ship'][1]/cell), round(lay['ship'][0]/cell))] = 'S'
    for r in range(H.shape[0]):
        print('%4d ' % (r*cell) + ''.join(marks.get((r, c), '#' if H[r, c] else '.') for c in range(H.shape[1])))

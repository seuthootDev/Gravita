# T132s Stage 74 여유 폭(기본 N0 4f · 별 L 4f · 별 N0 4f) 넓히기 — sim33, 배치 = t119d_c.json k3 (= Stage74.tscn).
#  python t132s74.py cube L0 L1 [gx,gy] [sx,sy]  → L마다 (A-L 0..AM × N 0..31) 표를 쌓아 _t74cube.npz 저장 (env AM=60)
#  python t132s74.py best                         → 저장된 cube에서 기본/별 칸마다 min(L폭, A폭, N폭) 상위
#  N 위쪽이 탱크(31f)를 넘으면 = 빈 탱크 = 통과. 폭은 한쪽 8f까지(robust.py와 같음, 다음 밀기 없음).
import sys, os, json, numpy as np
import sim33 as S
LAY = json.load(open(os.path.join(os.path.dirname(__file__), 't119d_c.json'), encoding='utf-8'))['k3']
NF = 31; AM = int(os.environ.get('AM', 60))
AR = np.arange(0, AM + 1); NR = np.arange(0, NF + 1)
def P(s): return [float(v) for v in s.split(',')]
def runL(L, lay):
    a, n = (x.ravel() for x in np.meshgrid(AR, NR, indexing='ij'))
    o = S.run(lay, a + L, a + L + n, L=int(L), maxf=int(L) + 1500)
    W = (o['res'] == 1).reshape(len(AR), len(NR)); G = W & o['got'].reshape(W.shape)
    U = (1 - o['fuel'] / lay['fuel']).reshape(W.shape)
    return W, G, U
def wid(f, cap=8):
    n = 1
    for sg in (1, -1):
        for s in range(1, cap + 1):
            if f(sg * s): n += 1
            else: break
    return n
def best(C, Ls, U, top=15, nlo=3):
    out = []
    for l, i, k in zip(*np.where(C)):
        if NR[k] < nlo: continue
        at = lambda a, b, c: 0 <= a < C.shape[0] and 0 <= b < C.shape[1] and 0 <= c < C.shape[2] and C[a, b, c]
        lw = wid(lambda s: at(l + s, i, k)); aw = wid(lambda s: at(l, i + s, k))
        nw = wid(lambda s: at(l, i, k + s) or (k + s > NF - 1 and at(l, i, NF)))
        out.append((min(lw, aw, nw), (lw, aw, nw), int(Ls[l]), int(Ls[l] + AR[i]), int(NR[k]), round(float(U[l, i, k]), 2)))
    out.sort(key=lambda r: (-r[0], -sum(r[1])))
    return out[:top]
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'cube':
        L0, L1 = int(sys.argv[2]), int(sys.argv[3])
        lay = dict(LAY)
        if len(sys.argv) > 4 and sys.argv[4] != '-': lay['G'] = P(sys.argv[4])
        if len(sys.argv) > 5: lay['star'] = P(sys.argv[5])
        Ls = np.arange(L0, L1 + 1)
        R = [runL(L, lay) for L in Ls]
        np.savez(os.environ.get('OUT', '_t74cube.npz'), Ls=Ls, W=np.array([r[0] for r in R]), G=np.array([r[1] for r in R]), U=np.array([r[2] for r in R]))
        print('saved', len(Ls), 'wins', int(sum(r[0].sum() for r in R)), 'stars', int(sum(r[1].sum() for r in R)))
    if cmd == 'best':
        d = np.load(os.environ.get('OUT', '_t74cube.npz'))
        print('base', *best(d['W'], d['Ls'], d['U']), sep='\n ')
        print('star', *best(d['G'], d['Ls'], d['U']), sep='\n ')
    if cmd == 'pt':
        L, A, N = (int(v) for v in sys.argv[2:5])
        o = S.run(LAY, np.array([A]), np.array([A + N]), L=L, maxf=L + 1500)
        print({k: (o[k][0] if hasattr(o[k], '__len__') else o[k]) for k in ('res', 'fr', 'got', 'fuel')})

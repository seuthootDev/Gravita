# T132s Stage 92 여유 폭 표: L=104 고정, d0=A0-L, N0, N1, A1
import sys, os, time, numpy as np, sim33, t132b_lay as T
L = int(os.environ.get('L', 104))
STAR0 = (1004.0, 162.0)
def lay(G=T.G, star=STAR0, **kw):
    l = T.lay(G=G, **kw); l['star'] = star; return l
def chk(l):
    for s in ([114,128,284,310],[114,124,284,310],[104,104,104,104]):
        r = sim33.run(l, [s[0]], [s[1]], A2=[s[2]], B2=[s[3]], L=L, maxf=1300)
        print(s, int(r['res'][0]), int(r['fr'][0]), bool(r['got'][0]), round(float(r['used'][0]),2))
def cube(l, D0, N0s, N1s, A1):
    D, N, M = (x.ravel() for x in np.meshgrid(D0, N0s, N1s, indexing='ij'))
    A = L + D; B = A + N
    r = sim33.run(l, A, B, A2=np.full(A.size, A1), B2=A1 + M, L=L, maxf=1300)
    return r, (len(D0), len(N0s), len(N1s))
D0 = np.arange(0, 41); N0s = np.arange(1, 31); N1s = np.arange(5, 60)
if __name__ == '__main__':
    st = tuple(map(float, os.environ['ST'].split(','))) if 'ST' in os.environ else STAR0
    l = lay(star=st)
    if sys.argv[1] == 'chk': chk(l)
    if sys.argv[1] == 'all':
        A1s = np.arange(int(sys.argv[2]), int(sys.argv[3]))
        t = time.time(); Ws=[]; Ss=[]; Us=[]
        for a in A1s:
            r, sh = cube(l, D0, N0s, N1s, L - 104 + int(a))
            w = (r['res'] == 1).reshape(sh); Ws.append(w); Ss.append(w & r['got'].reshape(sh)); Us.append(r['used'].reshape(sh))
        np.savez(os.environ.get('OUT', '_t92all.npz'), W=np.array(Ws), S=np.array(Ss), U=np.array(Us), A1s=A1s)
        print('time', round(time.time()-t,1), np.array(Ws).sum(), np.array(Ss).sum())

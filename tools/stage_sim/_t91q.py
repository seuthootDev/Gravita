# T132s Stage 91 여유 폭 표: L=115 고정, d0=A0-L, N0, N1 (A1 = 고정 461 또는 탑승+30)
import sys, time, numpy as np, sim33, t132a_lay as T
L = 115
def lay(G=T.G, star=T.STAR, **kw):
    l = T.lay(G=G, **kw); l['star'] = star; return l
def chk(l):
    for s in ([145,152,461,498],[145,152,461,503],[115,115,115,115]):
        r = sim33.run(l, [s[0]], [s[1]], A2=[s[2]], B2=[s[3]], L=L, maxf=1700)
        print(s, int(r['res'][0]), int(r['fr'][0]), bool(r['got'][0]), round(float(r['used'][0]),2))
def cube(l, D0, N0s, N1s, A1=461, trace=False):
    D, N, M = (x.ravel() for x in np.meshgrid(D0, N0s, N1s, indexing='ij'))
    A = L + D; B = A + N
    r = sim33.run(l, A, B, A2=np.full(A.size, A1), B2=A1 + M, L=L, maxf=1700, trace=trace)
    sh = (len(D0), len(N0s), len(N1s))
    return r, sh
if __name__ == '__main__':
    l = lay()
    if sys.argv[1] == 'chk': chk(l)
    if sys.argv[1] == 'cube':
        t = time.time(); D0 = np.arange(0, 61); N0s = np.arange(1, 17); N1s = np.arange(0, 60)
        r, sh = cube(l, D0, N0s, N1s)
        W = (r['res'] == 1).reshape(sh); S = W & r['got'].reshape(sh)
        np.savez('_t91cube.npz', W=W, S=S, D0=D0, N0s=N0s, N1s=N1s, used=r['used'].reshape(sh), fr=r['fr'].reshape(sh), res=r['res'].reshape(sh))
        print('time', round(time.time()-t,1), 'wins', W.sum(), 'stars', S.sum())

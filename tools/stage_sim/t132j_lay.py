# T132j 공용: 97 앞 틀 + 레이저(봉인탄 자리) — 1920×756
import json, copy, numpy as np, sim33
from scipy.ndimage import binary_erosion, distance_transform_edt
W_, H_ = 1920, 756
def U(r, a, b): return float(r.uniform(a, b))
def dv(deg): a = np.radians(deg); return np.array([np.cos(a), np.sin(a)])
def inside(p, m=50): return m < p[0] < W_ - m and m < p[1] < H_ - m
def front(lphase=0.0, lper=240, reach=412.1):
    l = copy.deepcopy(json.load(open('t132g_final.json'))[0][1])
    l['wb'] = (0, 0, W_, H_); l['clouds'] = []; l.pop('star', None)
    l['turret'][1] = dict(kind='laser', p=(650.0, 220.0), aim=180.0, reach=reach, period=lper, phase=lphase)
    return l
def grid(l, Lst=4, Ast=4, Nst=2, A=(60, 480), Lmax=480, **kw):
    nmax = int(np.ceil(l['fuel']*60)); LS = np.arange(0, Lmax, Lst); AS = np.arange(A[0], A[1], Ast); NS = np.arange(0, nmax + 1, Nst)
    a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel(); out = {}
    R = np.zeros((len(LS), len(AS), len(NS)), np.int8); Q = []
    for i, L in enumerate(LS):
        q = sim33.run(l, L + a, L + a + n, L=int(L), maxf=int(L) + 1800, **kw)
        R[i] = q['res'].reshape(len(AS), len(NS)); Q.append(q)
    return LS, AS, NS, R, Q
def depth(W, s=(4, 4, 2)):
    if not W.any(): return 0.0
    return float(distance_transform_edt(W, sampling=s).max())

# INBOX 93 (다)+(라): 조작별 연속 이기는 띠 — 기준 (L n0 a n1 c n2)에서 한 변수만 ±R 흔듦. c = 출구 도착 뒤 둘째 밀기까지 프레임
import sys, json, numpy as np, sim33, t93fix2_lay as Y, t132c_lay as T, t132c_loc as Lc
REF = {'refl': [{'p': [879, 512], 'ang': 2.618, 'len': 360}]}
def setup(extra=REF, star=None):  # 기본 = 반사판 하나(우회 막음)
    Y.setup(None, extra)
def warp_f(n0, a, n1):
    lb = T.lay(fuel=Lc.F, sun=dict(T.SUN, period=0), tanker=None, seal=None, G=T.G, pm=T.PM)
    r = sim33.run(lb, 0*n0, n0, A2=a, B2=a+n1, maxf=900, trace=True); tr = r['tr']
    X = np.array([t[0] for t in tr]); Yy = np.array([t[1] for t in tr]); h = np.hypot(X-T.X[0], Yy-T.X[1]) < 3
    return np.where(h.any(0), h.argmax(0), 5000)
def play(L, n0, a, n1, c, n2, star=None, key='res'):
    L, n0, a, n1, c, n2 = (np.atleast_1d(np.asarray(v, int)) for v in (L, n0, a, n1, c, n2))
    L, n0, a, n1, c, n2 = np.broadcast_arrays(L, n0, a, n1, c, n2); w = warp_f(n0.ravel(), a.ravel(), n1.ravel())
    l = T.lay(fuel=Lc.F, G=T.G, pm=T.PM, star=star); out = {}
    res = np.zeros(L.size, int); wp = np.zeros(L.size, int); got = np.zeros(L.size, int); fl = np.zeros(L.size, float); fr = np.zeros(L.size, int)
    Lr = L.ravel()
    for Lv in np.unique(Lr):
        m = Lr == Lv
        r = sim33.run(l, Lv+0*n0.ravel()[m], Lv+n0.ravel()[m], A2=Lv+a.ravel()[m], B2=Lv+a.ravel()[m]+n1.ravel()[m],
                      A3=Lv+w[m]+c.ravel()[m], B3=Lv+w[m]+c.ravel()[m]+n2.ravel()[m], L=int(Lv), maxf=int(Lv)+1600)
        res[m] = r['res']; wp[m] = r['warped']; fr[m] = r['fr']; fl[m] = 1-r['used'] if 'used' in r else 0
        if star is not None: got[m] = r['got']
    return dict(res=res, warped=wp, got=got, fr=fr, left=fl)
def band(base, var, R=40, star=None):
    vals = np.arange(base[var]-R, base[var]+R+1); args = dict(base); args[var] = vals
    o = play(**args, star=star); w = (o['res'] == 1) & (o['warped'] == 1)
    if star is not None: w &= o['got'] > 0
    i0 = R
    if not w[i0]: return (0, None, None)
    lo = i0; hi = i0
    while lo > 0 and w[lo-1]: lo -= 1
    while hi < len(w)-1 and w[hi+1]: hi += 1
    return (hi-lo+1, int(vals[lo]), int(vals[hi]))
if __name__ == '__main__':
    setup(); base = json.loads(sys.argv[1]); star = json.loads(sys.argv[2]) if len(sys.argv) > 2 else None
    o = play(**base, star=star); print('base', {k: v[0] for k, v in o.items()})
    for v in ('L', 'n0', 'a', 'n1', 'c', 'n2'): print(v, band(base, v, star=star), flush=True)

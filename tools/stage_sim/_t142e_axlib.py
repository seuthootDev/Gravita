import numpy as np
def _run(W, ax):
    Wm = np.moveaxis(W, ax, -1); out = np.zeros(Wm.shape)
    for idx in np.ndindex(Wm.shape[:-1]):
        r = Wm[idx]
        if not r.any(): continue
        c = 0; Lc = np.zeros(len(r))
        for k in range(len(r)): c = c + 1 if r[k] else 0; Lc[k] = c
        c = 0; Rc = np.zeros(len(r))
        for k in range(len(r) - 1, -1, -1): c = c + 1 if r[k] else 0; Rc[k] = c
        out[idx] = np.minimum(Lc, Rc)
    return np.moveaxis(out, -1, ax)
def margins(W, st):
    if not W.any(): return dict(an=0, l=0, at=None)
    a1 = _run(W, 1)*st[1]; a2 = _run(W, 2)*st[2]; a0 = _run(W, 0)*st[0]; mm = np.minimum(a1, a2)
    i, j, k = np.unravel_index(np.argmax(mm + 0.01*a0), mm.shape)
    return dict(an=float(mm[i, j, k]), l=float(a0[i, j, k]), at=(int(i), int(j), int(k)))

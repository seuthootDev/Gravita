import numpy as np
def runs(r_):
    d = np.diff(np.concatenate([[0], r_.astype(int), [0]])).nonzero()[0].reshape(-1, 2); return int((d[:, 1]-d[:, 0]).max()) if len(d) else 0
def bands(W):  # W (A,N) bool → (최대 N 띠, 최대 A 띠 칸)
    return max(runs(r) for r in W), max(runs(r) for r in W.T)

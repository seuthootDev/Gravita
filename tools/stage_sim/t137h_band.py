# T137h 축 띠(robust 식): 칸마다 L 축·A 축(길이 고정 이동)·N 축으로 이어진 이긴 폭(프레임). 가장 작은 폭이 가장 큰 칸을 고른다.
import numpy as np
def runlen(M, ax):
    M = np.moveaxis(M, ax, -1).astype(np.int32); f = np.zeros_like(M); b = np.zeros_like(M)
    for i in range(M.shape[-1]):
        f[..., i] = (f[..., i - 1] + 1)*M[..., i] if i else M[..., i]
    for i in range(M.shape[-1] - 1, -1, -1):
        b[..., i] = (b[..., i + 1] + 1)*M[..., i] if i < M.shape[-1] - 1 else M[..., i]
    return np.moveaxis(f + b - 1, -1, ax)
def pick(M, sa=2, cap=20, wrapL=True):
    if wrapL: M3 = np.concatenate([M, M, M], 0); bl = runlen(M3, 0)[M.shape[0]:2*M.shape[0]]
    else: bl = runlen(M, 0)
    ba = runlen(M, 1)*sa; bn = runlen(M, 2)
    m = np.minimum(np.minimum(np.minimum(bl, cap), np.minimum(ba, cap)), np.minimum(bn, cap)) * M
    k = np.unravel_index(np.argmax(m + 0.01*(bl + ba + bn)*M), M.shape)
    return k, int(bl[k]), int(ba[k]), int(bn[k])

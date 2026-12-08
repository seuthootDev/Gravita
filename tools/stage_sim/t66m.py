# T66 Stage 36 측정(sim16, 1프레임 N × L 격자). 소행성 흐름 = lane(y, 속도 u, 간격 D, 개수 k, 시작 x0) → ast 목록.
# good L = WIN 길이 연속 30 또는 꾹(4차 타이밍 기준). python t66m.py "<lay>" L0 L1 [step]
import sys, numpy as np, sim16 as S
from t40 import runs, longest, good_row
def lane(y, u, D, k, x0=-80.0, dy=0.0, pair=0.0, ph=0.0):
    P = k*D/abs(u)  # 한 바퀴(초): k개(또는 k쌍)가 D 간격, 양 끝 화면 밖. pair = 쌍의 둘째가 뒤따르는 거리(px)
    out = [dict(p=(x0, y), v=(u, dy), period=P, phase=(ph + i*D/abs(u)) % P) for i in range(k)]
    offs = pair if isinstance(pair, (list, tuple)) else ([pair] if pair else [])
    for g in offs: out += [dict(p=(x0, y), v=(u, dy), period=P, phase=(ph + i*D/abs(u) - g/abs(u)) % P) for i in range(k)]
    return out
def measure(lay, L0, L1, step=1, maxf=900, **kw):
    F = int(round(lay['fuel']*60)); lens = np.arange(0, F+1); Ls = np.arange(L0, L1, step)
    W = np.zeros((len(Ls), F+1), bool); G = np.zeros_like(W); R = np.zeros_like(W, dtype=int); fr = np.zeros_like(R)
    for i, L in enumerate(Ls):
        o = S.run(lay, np.full(F+1, L), L+lens, L=int(L), maxf=int(L)+maxf, **kw)
        W[i] = o['res'] == 1; G[i] = o['got']; R[i] = o['res']; fr[i] = o['fr']
    gl = np.array([good_row(W[i]) for i in range(len(Ls))])
    gs = np.array([good_row(W[i] & G[i]) for i in range(len(Ls))]); gb = np.array([good_row(W[i] & ~G[i]) for i in range(len(Ls))])
    return dict(Ls=Ls, lens=lens, W=W, G=G, R=R, fr=fr, gl=gl, gs=gs, gb=gb, F=F)
def summary(m):
    Ls, W = m['Ls'], m['W']
    print('anyWIN L', runs(Ls, W.any(1))[:12])
    print('good L', runs(Ls, m['gl'])[:12], 'longest', longest(Ls, m['gl']))
    print('hold WIN L', runs(Ls, W[:, -1])[:12], '| idle WIN', int(W[:, 0].sum()))
    codes = {}
    for i in range(len(Ls)):
        for c in m['R'][i][~W[i]]: codes[int(c)] = codes.get(int(c), 0)+1
    print('fail codes', codes)
if __name__ == '__main__':
    lay = eval(sys.argv[1]); step = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    summary(measure(lay, int(sys.argv[2]), int(sys.argv[3]), step))

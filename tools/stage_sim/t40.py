# T40 Stage 11 완화 측정(4차 타이밍 기준, 같은 L 기준): 1프레임 격자 L × 길이 0..F.
# good L = WIN 길이 연속 30 이상 또는 끝까지 꾹(F) WIN. 같은 L 필수성 = 펄서 끔(pulsar_on_flag False)에서 그 L WIN 0.
# python t40.py "<lay dict>" L0 L1
import sys, json, time, numpy as np, sim11 as S
LAY = dict(ship=(175, 363), v0=(46, -7), fuel=1.5, G=(940, 180), star=(748, 284),
           pulsar=[dict(p=(588, 228), on=2.0, off=2.0, phase=0.0)])
def runs(Ls, v):
    out = []; s = None; p = None
    for L, x in zip(Ls, v):
        if x and s is None: s = L
        if not x and s is not None: out.append((int(s), int(p))); s = None
        p = L
    if s is not None: out.append((int(s), int(p)))
    return out
def longest(Ls, v):
    r = runs(Ls, v); return max(r, key=lambda t: t[1]-t[0]) if r else None
def good_row(w):
    if w[-1]: return True
    c = 0
    for x in w:
        c = c+1 if x else 0
        if c >= 30: return True
    return False
def measure(lay, L0, L1, maxf=1500):
    F = int(round(lay['fuel']*60)); lens = np.arange(0, F+1); Ls = np.arange(L0, L1)
    W = np.zeros((len(Ls), F+1), bool); G = np.zeros_like(W); off = np.zeros(len(Ls), bool); idle = np.zeros(len(Ls), bool)
    fr = np.zeros((len(Ls), F+1), int)
    for i, L in enumerate(Ls):
        o = S.run(lay, np.full(F+1, L), L+lens, L=int(L), maxf=int(L)+maxf)
        W[i] = o['res'] == 1; G[i] = o['got']; fr[i] = o['fr']; idle[i] = W[i, 0]
        o2 = S.run(lay, np.full(F+1, L), L+lens, L=int(L), maxf=int(L)+maxf, pulsar_on_flag=False)
        off[i] = (o2['res'] == 1).any()
    gl = np.array([good_row(W[i]) for i in range(len(Ls))])
    gs = np.array([good_row(W[i] & G[i]) for i in range(len(Ls))])
    gb = np.array([good_row(W[i] & ~G[i]) for i in range(len(Ls))])
    return dict(Ls=Ls, lens=lens, W=W, G=G, fr=fr, gl=gl, gs=gs, gb=gb, off=off, ok=gl & ~off, oks=gs & ~off, F=F)
def report(lay, L0, L1):
    t = time.time(); m = measure(lay, L0, L1); Ls = m['Ls']; W = m['W']
    print('anyWIN', runs(Ls, W.any(1)))
    print('good', runs(Ls, m['gl'])); print('hold', runs(Ls, W[:, -1])); print('off-wins', runs(Ls, m['off']))
    print('ok(same-L)', runs(Ls, m['ok']), 'longest', longest(Ls, m['ok']))
    print('star good', runs(Ls, m['oks']), 'longest', longest(Ls, m['oks']))
    print('base(no star) good', runs(Ls, m['gb'] & ~m['off']))
    print('idle wins', runs(Ls, W[:, 0]), 'sec', round(time.time()-t, 1))
    return m
if __name__ == '__main__':
    lay = eval(sys.argv[1]) if sys.argv[1] != '-' else LAY
    report(lay, int(sys.argv[2]), int(sys.argv[3]))

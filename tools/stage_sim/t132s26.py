# T132s Stage 26 조작 여유 폭 넓히기(sim23, 두 번 밀기: 첫 밀기 끝까지 꾹 → 정거장 → 둘째 밀기).
#  python t132s26.py chk                 저장 해법 두 개 sim 결과(엔진: 기본 WIN 506, 별 WIN 501)
#  python t132s26.py map [json 변경]      A0(출발 뒤) × A1(절대) × N1 표 → 로버스트 흉내(A0 폭 = A1 ±8 다시 맞춤)
import sys, json, numpy as np, sim23 as S
LF = 30; F = 72
LAY = dict(ship=(335, 179), v0=(42, 58), fuel=1.2, wb=(0, 0, 1728, 756), G=(1374, 444), star=(1476, 360),
           planets=[dict(p=(779, 544), cls=1), dict(p=(1354, 174), cls=1, ab='mag', spin=1)], charger=[(1062, 288)])
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT'}
def lay_of(ch):
    lay = dict(LAY)
    for k, v in ch.items(): lay[k] = tuple(v) if isinstance(v, list) else v
    return lay
def one(T, lay=LAY):
    o = S.run(lay, [T[0]], [T[1]], A2=np.array([T[2]]), B2=np.array([T[3]]), L=LF, maxf=LF + 3000)
    return CODE.get(int(o['res'][0]), int(o['res'][0])), int(o['fr'][0]), bool(o['got'][0]), int(o['charge_f'][0])
if __name__ == '__main__' and sys.argv[1] == 'chk':
    for T in ([70, 142, 343, 360], [70, 142, 376, 398], [0, 0, 0, 0]): print(T, one(T))
if __name__ == '__main__' and sys.argv[1] == 'cf':
    As = np.arange(0, 241); o = S.run(LAY, LF + As, LF + As + F, L=LF, maxf=LF + 900); cf = o['charge_f']
    for a, c in zip(As[::10], cf[::10]): print(a, c, c - (LF + a) if c >= 0 else None)
AR = np.arange(0, 236); DR = np.arange(-5, 95); NR = np.arange(6, 24)
def table(lay):
    o = S.run(lay, LF + AR, LF + AR + F, L=LF, maxf=LF + 900); cf = o['charge_f']
    AA, DD, NN = np.meshgrid(AR, DR, NR, indexing='ij')
    A0 = LF + AA.ravel(); A1 = cf[AA.ravel()] + DD.ravel(); B1 = A1 + NN.ravel()
    W = np.zeros(A0.size, bool); G = np.zeros(A0.size, bool); FR = np.zeros(A0.size, int)
    for s in range(0, A0.size, 60000):
        r = S.run(lay, A0[s:s+60000], A0[s:s+60000] + F, A2=A1[s:s+60000], B2=B1[s:s+60000], L=LF, maxf=LF + 1800)
        W[s:s+60000] = r['res'] == 1; G[s:s+60000] = r['got']; FR[s:s+60000] = r['fr']
    sh = AA.shape
    return cf, W.reshape(sh), (W & G).reshape(sh), FR.reshape(sh)
if __name__ == '__main__' and sys.argv[1] == 'tab':
    ch = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    cf, W, St, FR = table(lay_of(ch)); np.savez('../../_tmp/t132s26_tab.npz', cf=cf, W=W, St=St, FR=FR)
    print('wins', int(W.sum()), 'stars', int(St.sum()))
def run_(f, cap=8):
    n = 1
    for sg in (1, -1):
        for s in range(1, cap + 1):
            if f(sg * s): n += 1
            else: break
    return n
def widths(M, cf, i, A1, k, full=22):
    def at(i2, a1, k2):
        if not (0 <= i2 < len(AR)) or cf[i2] < 0: return False
        j = a1 - cf[i2] - DR[0]
        return 0 <= j < len(DR) and 0 <= k2 < len(NR) and M[i2, j, k2]
    if not at(i, A1, k): return (0, 0, 0)
    wa0 = run_(lambda s: any(at(i + s, A1 + s + t, k) for t in range(-8, 9)))
    wa1 = run_(lambda s: at(i, A1 + s, k))
    def nf(s):
        if NR[k] + s >= full: return True
        return at(i, A1, k + s)
    wn1 = run_(nf)
    return wa0, wa1, wn1
if __name__ == '__main__' and sys.argv[1] in ('best', 'one'):
    z = np.load('../../_tmp/t132s26_tab.npz'); cf, W, St = z['cf'], z['W'], z['St']
    if sys.argv[1] == 'one':
        a0, A1, n1 = (int(v) for v in sys.argv[2].split(','))
        i = a0 - LF; k = n1 - NR[0]
        print('base', widths(W, cf, i, A1, k), 'star', widths(St, cf, i, A1, k)); sys.exit()
    which = sys.argv[2]; M = St if which == 'star' else (W & ~St if which == 'nostar' else W)
    res = []
    for i, j, k in zip(*np.where(M)):
        A1 = int(cf[i] + DR[j]); w = widths(M, cf, i, A1, k)
        res.append((min(w), w, int(AR[i]) + LF, A1, int(NR[k]), int(DR[j])))
    res.sort(key=lambda r: (-r[0], r[2]))
    print(len(res), 'cells; >=6:', sum(r[0] >= 6 for r in res))
    for r in res[:30]: print(r)
if __name__ == '__main__' and sys.argv[1] == 'show':
    z = np.load('../../_tmp/t132s26_tab.npz'); cf, W, St = z['cf'], z['W'], z['St']
    i = int(sys.argv[2]) - LF; print('a0', sys.argv[2], 'cf', cf[i], 'rows d, cols N1', NR[0], '..', NR[-1])
    for j, d in enumerate(DR):
        if W[i, j].any(): print(f'{d:3d} {cf[i]+d:4d}', ''.join('S' if St[i, j, k] else ('w' if W[i, j, k] else '.') for k in range(len(NR))))

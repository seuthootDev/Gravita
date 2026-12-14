# T132s Stage 30 별 해법 여유 폭 넓히기(두 번 밀기: 첫 밀기 A0·N0(상한까지) → 웜홀 → 충전 → 둘째 밀기 d 뒤).
#  퍼즐 Goal = 피날레 입구(옛 Goal (1092,108)) — 피날레는 입력 없이 ~96% Goal이라 엔진 robust로 마지막 확인.
#  python t132s30.py chk                 저장 해법 sim 결과(엔진: 기본 WIN 670, 별 WIN 993 star, 피날레 포함)
#  python t132s30.py tab [m] [json]      A0(출발 뒤) × N0 × d(충전 뒤) 표, 둘째 길이 m(기본 148 = 끝까지 꾹) → _tmp/t132s30_tab_<m>.npz
#  python t132s30.py best star|base [m]  로버스트 흉내(A0·N0 = A1 ±8 다시 맞춤) 폭 큰 칸
#  python t132s30.py one a0,n0,A1 [m]    한 칸 폭
import sys, json, os, numpy as np
import t96m as K
S = K.S; LF = 30; F = 74
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 5: 'BH', 8: 'HEAT'}
def lay_of(ch):
    lay = K.old_lay()
    for k, v in ch.items(): lay[k] = tuple(v) if isinstance(v, list) else v
    return lay
def one(T, lay):
    o = S.run(lay, [T[0]], [T[1]], A2=np.array([T[2]]), B2=np.array([T[3]]), L=LF, maxf=LF + 2400)
    return CODE.get(int(o['res'][0]), int(o['res'][0])), int(o['fr'][0]), bool(o['got'][0]), int(o['charge_f'][0])
AR = np.arange(0, 151); NR = np.arange(50, 75); DR = np.arange(0, 220)
def table(lay, m):
    AA, NN = np.meshgrid(AR, NR, indexing='ij')
    o = S.run(lay, LF + AA.ravel(), LF + AA.ravel() + NN.ravel(), L=LF, maxf=LF + 1500); bf = o['charge_f'].reshape(AA.shape) + 1
    bf[o['charge_f'].reshape(AA.shape) < 0] = -1
    A, N, D = (x.ravel() for x in np.meshgrid(AR, NR, DR, indexing='ij'))
    b = bf[A - AR[0], N - NR[0]]
    A0 = LF + A; B0 = A0 + N; A1 = b + D; B1 = A1 + m
    W = np.zeros(A0.size, bool); G = np.zeros(A0.size, bool); U = np.zeros(A0.size)
    for s in range(0, A0.size, 100000):
        sl = slice(s, s + 100000)
        r = S.run(lay, A0[sl], B0[sl], A2=A1[sl], B2=B1[sl], L=LF, maxf=LF + 2400)
        W[sl] = (r['res'] == 1) & (b[sl] >= 0); G[sl] = r['got']; U[sl] = r['used']
    sh = (len(AR), len(NR), len(DR))
    return bf, W.reshape(sh), (W & G).reshape(sh), U.reshape(sh)
def run_(f, cap=8):
    n = 1
    for sg in (1, -1):
        for s in range(1, cap + 1):
            if f(sg * s): n += 1
            else: break
    return n
def widths(M, bf, i, k, A1):
    def at(i2, k2, a1):
        if not (0 <= i2 < len(AR) and 0 <= k2 < len(NR)) or bf[i2, k2] < 0: return False
        j = a1 - bf[i2, k2] - DR[0]
        return 0 <= j < len(DR) and M[i2, k2, j]
    if not at(i, k, A1): return (0, 0, 0)
    wa0 = run_(lambda s: any(at(i + s, k, A1 + s + t) for t in range(-8, 9)))
    wn0 = run_(lambda s: any(at(i, k + s, A1 + s + t) for t in range(-8, 9)))
    wa1 = run_(lambda s: at(i, k, A1 + s))
    return wa0, wn0, wa1
if __name__ == '__main__':
    cmd = sys.argv[1]; m = int(sys.argv[3]) if cmd in ('tab', 'best', 'one') and len(sys.argv) > 3 else 148
    fn = '../../_tmp/t132s30_tab_%d.npz' % m
    if cmd == 'chk':
        lay = lay_of(json.loads(sys.argv[2]) if len(sys.argv) > 2 else {})
        for T in ([90, 160, 485, 505], [60, 130, 523, 671], [59, 129, 522, 670], [61, 131, 524, 672], [0, 0, 0, 0]): print(T, one(T, lay))
    if cmd == 'tab':
        import time; t0 = time.time()
        ch = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
        bf, W, St, U = table(lay_of(ch), m); np.savez(fn, bf=bf, W=W, St=St, U=U)
        print('wins', int(W.sum()), 'stars', int(St.sum()), 'time', round(time.time() - t0, 1))
    if cmd in ('best', 'one'):
        z = np.load(fn); bf, W, St, U = z['bf'], z['W'], z['St'], z['U']
        if cmd == 'one':
            a0, n0, A1 = (int(v) for v in sys.argv[2].split(','))
            i = a0 - LF - AR[0]; k = n0 - NR[0]
            print('base', widths(W, bf, i, k, A1), 'star', widths(St, bf, i, k, A1)); sys.exit()
        M = St if sys.argv[2] == 'star' else W
        res = []
        for i, k, j in zip(*np.where(M)):
            A1 = int(bf[i, k] + DR[j]); w = widths(M, bf, i, k, A1)
            res.append((min(w), w, int(AR[i]) + LF, int(NR[k]), A1, int(DR[j]), round(float(U[i, k, j]), 2)))
        res.sort(key=lambda r: (-r[0], r[2]))
        print(len(res), 'cells; >=6:', sum(r[0] >= 6 for r in res))
        for r in res[:25]: print(r)

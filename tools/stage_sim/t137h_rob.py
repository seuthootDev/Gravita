# T137h robust 흉내(Robust.gd adapt): 테서랙트 해법 (L, A1, N1, 방 시작 RS 절대, N2)에서 조작마다 ±20 흔들고 다음 밀기 시작을 ±8 다시 맞춰 POINT 2 띠.
import numpy as np, sim35, t137h_lay as Y
E8 = np.arange(-8, 9)
def win(L, p1, p2):  # p = (start, end) 절대 배열
    o = sim35.run(Y.main1(), p1[0], p1[1], A2=p2[0], B2=p2[1], L=int(L), maxf=int(L) + 1700)
    return (o['res'] == 16) & (o['pt'] == 2)
def band(ok):
    c = 20; w = 1; i = c + 1
    while i < len(ok) and ok[i]: w += 1; i += 1
    i = c - 1
    while i >= 0 and ok[i]: w += 1; i -= 1
    return w if ok[c] else 0
def rob(L, A1, N1, RS, N2):
    a1 = L + A1; r = {}
    okL = []; okA = []; okN = []; okA2 = []; okN2 = []
    for d in range(-20, 21):
        e = E8
        okL.append(win(L + d, (a1 + d + e, a1 + d + e + N1), (RS + d + e, RS + d + e + N2)).any())
        okA.append(win(L, (a1 + d + 0*e, a1 + d + N1 + 0*e), (RS + d + e, RS + d + e + N2)).any())
        okN.append(N1 + d > 0 and win(L, (a1 + 0*e, a1 + N1 + d + 0*e), (RS + d + e, RS + d + e + N2)).any())
        okA2.append(win(L, ([a1], [a1 + N1]), ([RS + d], [RS + d + N2])).any())
        okN2.append(N2 + d > 0 and win(L, ([a1], [a1 + N1]), ([RS], [RS + N2 + d])).any())
    return dict(L=band(okL), A0=band(okA), N0=band(okN), A1=band(okA2), N1=band(okN2))
if __name__ == '__main__':
    import sys
    print(rob(*[int(x) for x in sys.argv[1:6]]))

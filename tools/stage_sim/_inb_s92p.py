# 흐름 위상 이동(프레임) 훑기: 표 WIN·꾹·기본/별 해법
import sys, numpy as np, sim33, t132b_lay as T, t132b_tab as TB, _inb_s92 as M
def shifted(sf, n=14):
    A = M.stream(n=n)
    return [dict(a, phase=round((a['phase'] + sf/60.0) % a['period'], 4)) for a in A]
def score(ast):
    l = T.lay(G=T.G, ast=ast, star=(1004.0, 162.0))
    P, res, used, got = TB.grid(l, range(0, 3120, 26), N2s=range(0, 75, 2)); W = res == 1
    sol = []
    for th in ([114,128,284,310], [131,141,281,310]):
        q = sim33.run(l, [th[0]], [th[1]], A2=[th[2]], B2=[th[3]], L=104, maxf=1404); sol.append(int(q['res'][0]))
    return int(W.sum()), int((W & (used > 0.995)).sum()), int((W & got).sum()), sol
if __name__ == '__main__':
    if sys.argv[1] == 'old': print('old', score(None)); sys.exit()
    for sf in range(int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])):
        print(sf, score(shifted(sf)), flush=True)

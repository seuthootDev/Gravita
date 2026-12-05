# T33 후보 표: Goal을 넣고 A(출발 뒤 미는 시작) × N(길이) 결과 글자 지도. 둘 다 켬 / 얼음 끔 / 화염 끔 / 중력 끔 요약.
# 사용: python t33tab.py "<lay, G 포함>" [A간격] [Amax] [quiet]
import sys, numpy as np, t31g as T, t33r as R
CODE = {0: 'T', 1: 'W', 2: 'P', 4: 'O', 8: 'H'}
def summary(lay, st=4, am=240):
    As, lens, o = T.table(lay, st, Amax=am); W = o['res'] == 1
    _, _, oi = T.table(R.strip(lay, 'ice'), st, Amax=am); Wi = oi['res'] == 1
    _, _, of = T.table(R.strip(lay, 'fire'), st, Amax=am); Wf = of['res'] == 1
    _, _, og = T.table(lay, st, Amax=am, grav=False)
    s = dict(win=int(W.sum()), low=int((W & (o['used'] < 0.7)).sum()), ice_off_only=int((Wi & ~W).sum()), fire_off_only=int((Wf & ~W).sum()),
             ice_on_only=int((W & ~Wi).sum()), fire_on_only=int((W & ~Wf).sum()), chain=int((Wi & ~W & (o['res'] == 8)).sum()),
             grav_off=int((og['res'] == 1).sum()), idle=CODE[int(o['res'][0][0])])
    return s, As, lens, o, Wi, Wf
if __name__ == '__main__':
    lay = eval(sys.argv[1]); st = int(sys.argv[2]) if len(sys.argv) > 2 else 4; am = int(sys.argv[3]) if len(sys.argv) > 3 else 240
    s, As, lens, o, Wi, Wf = summary(lay, st, am); print(s)
    if len(sys.argv) > 4: sys.exit()
    W = o['res'] == 1
    for i, a in enumerate(As):
        print('A=%3d' % a, ''.join(CODE[int(c)] for c in o['res'][i]), '| i', ''.join('w' if v else '.' for v in Wi[i]), '| f', ''.join('w' if v else '.' for v in Wf[i]),
              round(float(o['peak_heat'][i][W[i]].max()), 2) if W[i].any() else '')

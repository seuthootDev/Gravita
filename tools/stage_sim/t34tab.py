# T34 후보 표: Goal을 넣고 A(출발 뒤 미는 시작) × N(길이) 결과 글자 지도. 켬 / 능력 끔(a) / 오브젝트 끔(o) / 중력 끔 요약.
# 사용: python t34tab.py "<lay, G 포함>" [A간격] [Amax] [quiet]
import sys, numpy as np, sim12 as S, t34r as R
CODE = {0: 'T', 1: 'W', 2: 'P', 4: 'O', 7: 'U', 8: 'H'}
def table(lay, st=4, Amax=240, **kw):
    F = int(round(lay['fuel']*60)); As = np.arange(0, Amax+1, st); lens = np.arange(0, int(F*1.3)+1)
    AA, NN = np.meshgrid(As, lens, indexing='ij'); o = S.run(lay, AA.ravel(), AA.ravel()+NN.ravel(), L=0, maxf=1500, **kw)
    return As, lens, {k: (v.reshape(AA.shape) if hasattr(v, 'reshape') and np.size(v) == AA.size else v) for k, v in o.items()}
def summary(lay, st=4, am=240):
    As, lens, o = table(lay, st, am); W = o['res'] == 1
    _, _, oa = table(lay, st, am, ability_on=False); Wa = oa['res'] == 1
    _, _, oo = table(lay, st, am, **R.obj_off(lay)); Wo = oo['res'] == 1
    _, _, og = table(lay, st, am, grav=False)
    s = dict(win=int(W.sum()), low=int((W & (o['used'] < 0.7)).sum()), ab_off_only=int((Wa & ~W).sum()), ab_on_only=int((W & ~Wa).sum()),
             obj_off_win=int(Wo.sum()), grav_off=int((og['res'] == 1).sum()), idle=CODE[int(o['res'][0][0])], star=int((W & o['got']).sum()))
    return s, As, lens, o, Wa, Wo
if __name__ == '__main__':
    lay = eval(sys.argv[1]); st = int(sys.argv[2]) if len(sys.argv) > 2 else 4; am = int(sys.argv[3]) if len(sys.argv) > 3 else 240
    s, As, lens, o, Wa, Wo = summary(lay, st, am); print(s)
    if len(sys.argv) > 4: sys.exit()
    W = o['res'] == 1
    for i, a in enumerate(As):
        print('A=%3d' % a, ''.join(('w' if o['got'][i][j] else 'W') if c == 1 else CODE[int(c)] for j, c in enumerate(o['res'][i])), '| a', ''.join('w' if v else '.' for v in Wa[i]), '| o', ''.join('w' if v else '.' for v in Wo[i]))

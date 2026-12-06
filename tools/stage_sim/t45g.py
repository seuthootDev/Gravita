# T45 배치 하나 정밀 평가(Goal 넣음, 1프레임 격자 A × N, 출발 L=0).
# 출력: WIN 수, 결정이 구름 안(D)인 WIN / 아닌 WIN, 시작이 구름 안 / 끝이 구름 안, 저연료(<70%), 중력 끔 WIN, 방치,
#  방치 궤적의 구름 들어감·나옴 프레임, A마다 WIN 길이(N) 범위. 사용: python t45g.py "<lay>" [A 간격]
import sys, numpy as np, sim12 as S
from t45r import clouded
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT'}


def evaluate(lay, step=1, amax=None, maxf=1200):
    F = int(round(lay['fuel']*60)); amax = amax or lay.get('amax', 300)
    As = np.arange(0, amax, step); lens = np.arange(0, F+1)
    AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel(); N = NN.ravel()
    o = S.run(lay, A, A+N, L=0, maxf=maxf, trace=True)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); nf = len(X)
    C = clouded(lay, X, Y); i = np.arange(len(A))
    s_in = C[np.clip(A-1, 0, nf-1), i] & (N > 0); e_in = C[np.clip(A+N-1, 0, nf-1), i] & (N > 0) & (N < F)
    W = o['res'] == 1; D = s_in | e_in
    g = S.run(lay, A, A+N, L=0, maxf=maxf, grav=False)
    return dict(As=As, lens=lens, A=A, N=N, W=W, D=D, s_in=s_in, e_in=e_in, used=o['used'], got=o['got'], res=o['res'], fr=o['fr'],
                gw=g['res'] == 1, F=F, cloud_f=o['cloud_f'])


if __name__ == '__main__':
    lay = eval(sys.argv[1]); step = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    e = evaluate(lay, step)
    W, D = e['W'], e['D']
    print('wins', int(W.sum()), 'D', int((W & D).sum()), 'noD', int((W & ~D).sum()), 'start-in', int((W & e['s_in']).sum()),
          'end-in', int((W & e['e_in'] & ~e['s_in']).sum()), 'low', int((W & (e['used'] < 0.7)).sum()), 'gravoff wins', int(e['gw'].sum()),
          'star', int((W & e['got']).sum()))
    o = S.run(lay, [0], [0], maxf=1200, trace=True)
    X = np.array([t[0][0] for t in o['tr']]); Y = np.array([t[1][0] for t in o['tr']]); C = clouded(lay, X, Y)
    fin = np.nonzero(C)[0]
    print('idle', CODE[int(o['res'][0])], int(o['fr'][0]), 'cloud frames', (int(fin[0]), int(fin[-1])) if len(fin) else '-')
    nA = len(e['As']); Wm = W.reshape(nA, -1); Dm = D.reshape(nA, -1)
    for k in range(0, nA, max(1, nA//25)):
        w = e['lens'][Wm[k]]
        print('A=%3d win N %s (%d)%s' % (e['As'][k], '%d..%d' % (w.min(), w.max()) if len(w) else '-', len(w),
                                          '  noD!' if (Wm[k] & ~Dm[k]).any() else ''))

# T114 Stage 64 해법·별 고르기(sim28, t113s 틀). 사용: python t114s.py <what> [인자]
#  env KEY(후보)·ITEM=포대 무효·PITEM="<행성 번호>:<아이템>"(행성 아이템)
#  hold  : L마다 "A부터 연료 끝까지 꾹"(B = A + 600, 잠김 뒤에도 계속 누름 = 사람 조작) WIN A 범위 → 나쁜 L이 사람 조작에도 나쁜지
#  row L : 그 L의 A마다 WIN N 범위(1프레임)
#  star x y : 별 (x,y)를 둔 표 — L 창 안 WIN 중 별 먹음 비율, 별 출발 창, 기본 해법 별 여부
import os, sys, numpy as np
import sim28 as S
from t112g import at_L, with_item
from t111g import circ, bands
from t114c import CANDS
KEY = os.environ.get('KEY', 'b'); lay0, G = CANDS[KEY]; LAY = dict(lay0, G=list(G), star=None)
nf = int(round(LAY['fuel']*60)); MAXF = 1200; PER = 240


def run_L(lay, L, A, B, **kw):
    if os.environ.get('PITEM'):
        k, it = os.environ['PITEM'].split(':'); lay = with_item(lay, 'planets', int(k), it)
    return S.run(at_L(lay, int(L)), A, B, L=0, maxf=MAXF, shift=int(L), **kw)


if __name__ == '__main__':
    w = sys.argv[1]
    if w == 'hold':
        As = np.arange(0, 150); out = []
        for L in range(0, PER, 5):
            o = run_L(LAY, L, As, As + 600); ok = As[o['res'] == 1]; out.append(len(ok) > 0)
            print('L', L, 'hold WIN A', bands(ok, 1))
        print('hold 창', circ(np.array(out))*5)
    elif w == 'row':
        L = int(sys.argv[2]); As = np.arange(0, 121); Ns = np.arange(0, nf + 1)
        AA, NN = np.meshgrid(As, Ns, indexing='ij'); o = run_L(with_item(LAY, 'turret', int(os.environ['ITEM']), 'ability_off') if os.environ.get('ITEM') else LAY, L, AA.ravel(), (AA + NN).ravel())
        W = (o['res'] == 1).reshape(len(As), len(Ns)); U = o['used'].reshape(len(As), len(Ns))
        for i, a in enumerate(As):
            if W[i].any(): print('A', a, 'N', bands(Ns[W[i]], 1), 'used% at min', round(100*U[i][W[i]].min()))
    elif w == 'star':
        sx, sy = float(sys.argv[2]), float(sys.argv[3]); lay = dict(LAY, star=[sx, sy])
        As = np.arange(0, 121, 2); Ns = np.arange(0, nf + 1); AA, NN = np.meshgrid(As, Ns, indexing='ij')
        win = got = 0; sl = []
        for L in range(0, PER, 5):
            o = run_L(lay, L, AA.ravel(), (AA + NN).ravel()); wv = o['res'] == 1; g = wv & o['got']
            win += wv.sum(); got += g.sum(); sl.append(g.any())
        print('별/WIN', round(got/max(win, 1), 3), 'WIN', int(win), '별 출발 창', circ(np.array(sl))*5)
    elif w == 'sol':
        L, A, N = (int(x) for x in sys.argv[2:5]); lay = dict(LAY, star=[float(sys.argv[5]), float(sys.argv[6])]) if len(sys.argv) > 6 else LAY
        o = run_L(lay, L, [A], [A + N], trace=True)
        if os.environ.get('ITEM'): o = run_L(with_item(lay, 'turret', int(os.environ['ITEM']), 'ability_off'), L, [A], [A + N], trace=True)
        print('res', int(o['res'][0]), 'fr', int(o['fr'][0]), 'used', round(float(o['used'][0]), 3), 'got', bool(o['got'][0]),
              'seal', int(o['seal_n'][0]), 'lock_f', int(o['lock_f'][0]))
        if os.environ.get('PTS'):
            for t in range(0, len(o['tr']), 10): print(t, int(o['tr'][t][0][0]), int(o['tr'][t][1][0]))

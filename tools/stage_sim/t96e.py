# T96e Stage 50 피날레 다시(새 기준, sim22): 피날레 블루 제트 4개(FinJet1~4)를 처음부터 평소 기믹으로 둔다.
#  최소 변경 = 피날레 무대(길 끝 세 조절점·제트·Goal)를 오른쪽으로 DX만큼 평행 이동, 맵 폭 2100+DX.
#  t86c는 sim19를 import하므로 sim19 이름을 sim22로 바꿔 끼운다. 퍼즐 표(문 = WIN) = 제트 없음 표와 같은지 본다.
#  사용: python t96e.py [cmp DX | fin DX | sol DX]   (cmp = 퍼즐 표 대조, fin = 진입 상태 → 피날레 Goal, sol = 저장 해법)
import os, sys, json, numpy as np
import sim22
sys.modules['sim19'] = sim22
BASE = dict(fuel=1.6, ship=[100, 357], v0=[260, 0], wb=[0, 0, 1600, 900], vmax=410.0,
            planets=[dict(p=[694, 406], cls=2, ab='giant', dir=-101.3, phase=3.0), dict(p=[376, 280], cls=0, ab='blue', dir=105.5),
                     dict(p=[1102, 420], cls=2, ab='tgf', phase=1.76)],
            wind=[dict(p=[1279, 532], size=[300, 160], ang=-162.6)], G=[1200, 216], GR=72.0, star=[504, 252])
os.environ.setdefault('T86', json.dumps(BASE))
import t86c
from sim22 import run
from t86g import with_L


def jets(dx):
    J = [(0, [1419, 166], 24.9), (1, [1592, 315], -58.9), (1, [1723, 284], -56.7), (1, [1853, 67], 24.9)]
    return [dict(cls=c, p=[p[0] + dx, p[1]], ab='blue', dir=d) for c, p, d in J]


def rail(dx):
    # 원래 (1168,210)(1215,245)(1280,274)(1360,260). 끝 접선·내리는 점은 끝 세 점이 정한다(Catmull-Rom) → 끝 세 점을 DX 이동.
    if dx == 0: return [[1168, 210], [1215, 245], [1280, 274], [1360, 260]]
    return [[1168, 210], [1215, 245], [1280, 274], [1215 + dx, 245], [1280 + dx, 274], [1360 + dx, 260]]


def full(dx):
    return dict(BASE, planets=BASE['planets'] + jets(dx), wb=[0, 0, 2100 + dx, 900])


def finlay(dx):
    lay = full(dx); lay.pop('G'); lay.pop('GR')
    lay['planets'] = BASE['planets']
    lay['rail'] = [dict(pts=rail(dx))]
    lay['fin'] = dict(p=[1200, 216], r=72.0, G=[1870 + dx, 290], vmax=900, maxf=600, boosters=jets(dx))
    return lay


SOL = [('기본', 150, 80, -1, None), ('별', 150, 0, 95, None), ('아이템', 20, 80, -1, 'giant')]


def one(lay, L, n1, a2, it, **kw):
    if it: lay = dict(lay, planets=[dict(p, item='ability_off') if p.get('ab') == it else p for p in lay['planets']])
    A2 = np.array([a2 if a2 >= 0 else 5000]); return run(with_L(lay, L), [0], [n1], A2=A2, B2=A2 + 900, L=0, maxf=1600, **kw)


if __name__ == '__main__':
    arg = sys.argv[1]; dx = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    Ls = np.arange(0, 240, int(os.environ.get('LS', 4)))
    if arg == 'cmp':
        W0, S0, R0, *_ = t86c.table(BASE, Ls)
        W1, S1, R1, *_ = t86c.table(full(dx), Ls)
        print(f'DX {dx}: 제트 없음 WIN {int(W0.sum())} 별 {int(S0.sum())} | 제트 WIN {int(W1.sum())} 별 {int(S1.sum())} | '
              f'WIN 다름 {int((W0 != W1).sum())} 별 다름 {int((S0 != S1).sum())} 결과 코드 다름 {int((R0 != R1).sum())}', flush=True)
        for nm, (W, S, R) in (('없음', (W0, S0, R0)), ('제트', (W1, S1, R1))):
            print(' ', nm, '방치', {int(k): int(v) for k, v in zip(*np.unique(R[:, 0], return_counts=True))})
        d = np.argwhere(R0 != R1)[:8]
        for i, j in d: print('   L', Ls[i], 'plan', j, R0[i, j], '->', R1[i, j])
    elif arg == 'sol':
        for nm, L, n1, a2, it in SOL + [('방치', 150, 0, -1, None)]:
            for tag, lay in (('없음', BASE), ('제트', full(dx))):
                o = one(lay, L, n1, a2, it); print(nm, tag, 'res', int(o['res'][0]), 'fr+L', int(o['fr'][0]) + L, 'star', bool(o['got'][0]))
    elif arg == 'fin':
        S = SOL + [(nm, L, n, -1, None) for nm in ('L',) for L in (60, 100, 150, 200) for n in (40, 60, 96)] + [('별A2', 150, 0, a, None) for a in (88, 102)]
        lay = finlay(dx)
        for nm, L, n1, a2, it in S:
            o = one(lay, L, n1, a2, it, trace=True)
            print(nm, L, n1, a2, 'res', int(o['res'][0]), 'fr+L', int(o['fr'][0]) + L, 'fin_f+L', int(o['fin_f'][0]) + L, 'age', int(o['fin_age'][0]))

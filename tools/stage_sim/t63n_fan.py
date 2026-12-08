# T63(나) 35 = 34 배치 + 고정 폭풍 + 이전 단원 오브젝트. 34 길의 태양 스침 뒤 부채꼴(Goal 없이)을 본다.
import numpy as np, sim14 as S
BASE = dict(ship=(173, 403), v0=(-157, -90), fuel=0.52, vmax=600.0, wb=(0, 0, 1152, 648),
            planets=[dict(p=(258, 255), cls=2, ab='sprite', fan=90)], sun=[dict(p=(697, 317), period=0)])
def fan(lay, b1=24, a2s=range(110, 240, 2), maxf=900):
    LENS = list(range(1, 32)) + [999]
    A2 = np.array([a for a in a2s for _ in LENS]); Ln = np.array([n for _ in a2s for n in LENS]); n = len(A2)
    o = S.run(lay, np.zeros(n, int), np.full(n, b1), A2=A2, B2=A2+Ln, maxf=maxf, trace=True)
    return A2, Ln, o
if __name__ == '__main__':
    import json
    l = json.loads(json.dumps(BASE)); l['G'] = (840, 216)
    A2, Ln, o = fan(l); W = o['res'] == 1
    print('34 WIN', W.sum(), 'codes', dict(zip(*[x.tolist() for x in np.unique(o['res'], return_counts=True)])))
    l2 = json.loads(json.dumps(BASE))
    A2, Ln, o2 = fan(l2); tr = o2['tr']
    alive = o2['res'] == 0
    print('no-goal codes', dict(zip(*[x.tolist() for x in np.unique(o2['res'], return_counts=True)])), 'fr med of fails')
    # 34에서 WIN이던 입력이 Goal 없을 때 어디로 가나: 프레임별 위치
    idx = np.where(W)[0]
    for f in range(380, 900, 40):
        if f >= len(tr): break
        x, y = tr[f][0][idx], tr[f][1][idx]
        print(f, 'x', np.percentile(x, [5, 50, 95]).round(), 'y', np.percentile(y, [5, 50, 95]).round(), 'dead', int((o2['res'][idx] != 0).sum()))
    # 모든 입력: 죽는 코드 vs 길이
    for c in np.unique(o2['res']):
        m = o2['res'] == c; print('code', c, 'n', m.sum(), 'fr', np.percentile(o2['fr'][m], [10, 50, 90]).round() if c else '')

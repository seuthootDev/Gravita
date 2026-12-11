# T115 포대 위상 탐색: 배치(env T115) + 레이저(길·문 앞 둘 다 가로지름) + 봉인탄(정거장 뒤). 상대 위상마다 출발 창·끔 비교.
import os, sys, json, time, numpy as np
import sim28 as S
from t115x import LAY, tab
STL = int(os.environ.get('STL', 5)); NST = int(os.environ.get('NST', 3))
Ls = np.arange(0, 240, STL); nf = int(round(LAY['fuel']*60)); N1s = np.arange(0, nf + 1, NST); N2s = np.arange(0, nf + 1, NST)
D2s = np.array([int(v) for v in os.environ.get('D2S', '0,12,24,40').split(',')])


def circ(ok):
    ok = list(ok); n = len(ok)
    if all(ok): return n
    b = r = 0
    for i in range(2*n):
        r = r + 1 if ok[i % n] else 0
        b = max(b, min(r, n))
    return b


def summary(lay, nm=''):
    R, F, G, U, Cf = tab(lay, Ls, N1s, D2s, N2s, maxf=1500)
    W = R == 1; wl = circ(W.any((1, 2, 3)))*STL; sw = circ((W & G).any((1, 2, 3)))*STL
    idle = W[:, 0, :, 0].any(); hold = W[:, -1, 0, -1].any()
    print(f'{nm} WIN {int(W.sum())} 창 {wl} 별창 {sw} 별/WIN {(W & G).sum()/max(1, W.sum()):.3f} 방치 {int(W[:, 0, :, 0].sum())} 꾹 {int(W[:, -1, 0, -1].sum())} '
          f'res {dict((k, int(v)) for k, v in enumerate(np.bincount(R.ravel())) if v)} 70~95% {int((W & (U >= .7) & (U <= .95)).sum())}', flush=True)
    return W, R


def with_item(lay, key, i, it):
    l2 = json.loads(json.dumps(lay)); l2[key][i]['item'] = it; return l2


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'sum':
        W, R = summary(LAY, '기본')
        for i, t in enumerate(LAY.get('turret', [])): summary(with_item(LAY, 'turret', i, 'ability_off'), f"포대{i} {t['kind']} 무효")
        if len(sys.argv) > 2:
            for i, p in enumerate(LAY['planets']):
                for it in ('gravity_down', 'gravity_up', 'gravity_off'): summary(with_item(LAY, 'planets', i, it), f'행성{i} {it}')
        sys.exit()
    if mode == 'phase':  # 봉인탄 위상만 훑기(레이저 위상 고정)
        for ph in range(0, 240, int(sys.argv[2]) if len(sys.argv) > 2 else 20):
            l2 = json.loads(json.dumps(LAY)); l2['turret'][1]['phase'] = ph/60; summary(l2, f'shell ph {ph}')

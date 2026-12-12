# T119a 둘째 레이저 자리 탐색(sim30): KEY 배치의 기준 WIN 길(L A N) 위, 밀기 뒤 한 점을 가로지르는 레이저를 무작위로 두고
#  출발 창·WIN 비율을 잰다. 좋음 = 창 WLO~WHI, WIN ≥ KEEP × 기본.  사용: python t119al.py <seed> <초> L A N
import os, sys, json, time, numpy as np
import sim30 as S
from t111g import circ, seg_clear
D = json.load(open(os.path.join(os.path.dirname(__file__), 't119a_c.json'), encoding='utf-8'))
lay = dict(D[os.environ.get('KEY', 's5')], rescue=[])
nf = int(round(lay['fuel']*60)); PER = 240; Ls = np.arange(0, PER, 10)
As = np.arange(0, 121, 2); Ns = np.arange(0, nf + 1)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
WLO = int(os.environ.get('WLO', 120)); WHI = int(os.environ.get('WHI', 180)); KEEP = float(os.environ.get('KEEP', 0.45))


def table(l):
    W = np.zeros((len(Ls), len(AA)), bool)
    for i, L in enumerate(Ls):
        W[i] = S.run(l, AA + L, AA + NN + L, L=int(L), maxf=int(L) + 1200)['res'] == 1
    return W


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); L0, A0, N0 = (int(x) for x in sys.argv[3:6])
    W0 = table(lay); base = W0.sum(); print('base', int(base), 'window', circ(W0.any(1))*10, flush=True)
    o = S.run(lay, [L0 + A0], [L0 + A0 + N0], L=L0, maxf=L0 + 1500, trace=True)
    P = np.array(o['tr'])[:, :2, 0]; end = int(o['fr'][0]) - L0 - 1; print('ref', int(o['res'][0]), end, flush=True)
    t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        j = int(rng.integers(A0 + N0, end - 5)); q = P[j]; tv = P[j + 2] - P[j - 2]; tv = tv/(np.hypot(*tv) + 1e-9)
        ang = np.arctan2(tv[1], tv[0]) + rng.choice([-1, 1])*(np.pi/2 + rng.uniform(-0.6, 0.6)); bd = np.array([np.cos(ang), np.sin(ang)])
        d0 = float(rng.uniform(90, 240)); tp = q - bd*d0
        if not (40 < tp[0] < 1110 and 40 < tp[1] < 608): continue
        reach = d0 + float(rng.uniform(60, 200)); e = tp + bd*reach
        if not seg_clear(tp, e, lay['planets'], margin=12): continue
        if any(np.hypot(*(tp - np.asarray(p['p']))) < S.PLANET[p['cls']][0] + 40 for p in lay['planets']): continue
        if np.hypot(*(tp - np.asarray(lay['G']))) < 70 or np.hypot(*(tp - np.asarray(lay['ship']))) < 70: continue
        if np.hypot(*(tp - np.asarray(lay['turret'][0]['p']))) < 60: continue
        t2 = dict(p=[round(tp[0]), round(tp[1])], kind='laser', aim=round(float(np.degrees(ang)), 1), reach=round(reach), period=PER,
                  phase=round(float(rng.integers(0, PER))/60, 4))
        l2 = dict(lay, turret=lay['turret'] + [t2]); W = table(l2); k += 1
        wl = circ(W.any(1))*10; r = W.sum()/base
        if WLO <= wl <= WHI and r >= KEEP: print('OK', wl, round(float(r), 2), 'j', j, json.dumps(t2), flush=True)
    print('n', k)

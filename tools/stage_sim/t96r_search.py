# T96r 무작위 탐색: 곡면 범퍼(기본·별 호, x=1050에서 만남) + 초점 가까이 평판 2장(되튕김). python t96r_search.py <seed> <초>
import t96r as R, numpy as np, time, sys
t = time.time(); seed = int(sys.argv[1]); TL = float(sys.argv[2]); rng = np.random.default_rng(seed)
R.OFF[0] = 8; R.FL_EXT[0] = float(sys.argv[3]) if len(sys.argv) > 3 else 30; R.FL_OFF[0] = 10; n = 0; best = []
while time.time()-t < TL:
    F2 = (int(rng.integers(1450, 1700)), int(rng.integers(220, 480))); rb = float(rng.choice([440, 480, 520]))
    fl = ((('x', float(rng.integers(1330, 1480))), float(rng.uniform(-85, 85))), (float(rng.uniform(0.3, 0.7)), float(rng.uniform(-170, 170))))
    try: lay = R.build_x(F2, rb, 240, 7, 4, 1050, flats=fl)
    except Exception: continue
    G = lay['G']; P = np.array([b['p'] for b in lay['refl'][-2:]])
    if not (1300 < G[0] < 1900 and 60 < G[1] < 590) or P[:, 0].min() < 1300 or P[:, 1].min() < 40 or P[:, 1].max() > 610: continue
    if max(b['len'] for b in lay['refl'][-2:]) > 420: continue
    n += 1; q = R.quick(lay)
    mb = int(np.median(q[4]['bounces'][q[4]['res'] == 1])) if (q[4]['res'] == 1).any() else 0
    if q[0] > 0.6 and mb >= 4: print('%.3f %.3f %.3f' % q[:3], 'mb', mb, F2, rb, fl, 'G', G, flush=True)
print('n', n)

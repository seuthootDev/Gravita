# T96i: 반사판 통로 무작위 탐색. python t96i_search.py <seed> <초>. 거름 = 새 WIN 0·새 끝없음 0, 출력 = 입력 없이 Goal 비율.
import t96i as I, numpy as np, time, sys
t = time.time(); seed = int(sys.argv[1]); T = float(sys.argv[2]); rng = np.random.default_rng(seed); best = []
while time.time()-t < T:
    nt = int(rng.integers(3, 4)); nb = 7-nt if rng.random() < 0.7 else 6-nt
    kw = dict(M=(int(rng.integers(985, 1040)), int(rng.integers(170, 225))), phi=float(rng.uniform(5, 40)), h=float(rng.uniform(70, 110)),
              Lc=float(rng.uniform(380, 700)), nt=nt, nb=nb, st=float(rng.uniform(0, 80)), gx=float(rng.uniform(-40, -10)),
              sb=float(rng.uniform(-30, 10)))
    kw['tilt'] = [0.0]*nt + [float(rng.uniform(-30, 10))]
    lay = I.build(**kw)
    if lay['G'][1] > 560 or lay['wb'][2] > 2000: continue
    if any(b['p'][1] + abs(np.sin(b['ang']))*b['len']/2 > 600 for b in lay['refl'][1:]): continue
    e = I.evaluate(lay, quick=True)
    if e['new_win'] or e['new_endless'] or e['noinput_res'].get(0, 0) > 3: continue
    best.append((e['noinput'], kw))
    if e['noinput'] > 0.9: print('%.4f' % e['noinput'], e['noinput_res'], kw, flush=True)
print(len(best), 'evals', '%.0fs' % (time.time()-t))
best.sort(key=lambda r: -r[0])
for b in best[:5]: print('%.4f' % b[0], b[1])

# T128d 본 맵 2 다듬기 2: 반사판·출발 고정(씬 반올림 값), 행성 M·Goal·연료를 흔들어 약화 ×2 이상 + 톡·꾹 적음.
import sys, time, json, numpy as np, sim33, t128d, t128dref, t128d_lay as Y
rng = np.random.default_rng(int(sys.argv[1])); t0 = time.time()
while time.time() - t0 < float(sys.argv[2]):
    pm = (round(Y.PM['p'][0] + rng.uniform(-70, 70), 1), round(Y.PM['p'][1] + rng.uniform(-70, 70), 1))
    G = (round(Y.G[0] + rng.uniform(-90, 90)), round(Y.G[1] + rng.uniform(-90, 90)))
    if not (60 < G[0] < 1092 and 60 < G[1] < 588): continue
    lay = dict(Y.main2(-1), planets=[dict(p=pm, cls=1)], fuel=float(rng.choice([0.5, 0.55, 0.6])))
    if sim33.run(t128d.with_el(lay, Y.REFL), [0], [0], L=0, maxf=900)['res'][0] in (0, 1): continue
    r = t128dref.evq(lay, Y.REFL, G)
    if r and 'noel' in r and r['noel'] == 0 and r['pre'] <= 0.1*r['win'] and r['hold'] <= 0.05*r['win']:
        print('OK', json.dumps(r), json.dumps(dict(pm=pm, G=G, fuel=lay['fuel'])), flush=True)

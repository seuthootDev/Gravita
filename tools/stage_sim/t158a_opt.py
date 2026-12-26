# T158a Stage 146 다듬기: 앞선 후보를 흔들어 층 창(15~27%)으로 좁힘. 거름(방치·우회·층 1·2 Goal 0)은 score 벌점.
# python t158a_opt.py <seed> <secs> <in.json>[:i] ... -> t158a_o_<seed>.json
import sys, json, time, copy, math, numpy as np, t158a_g as g
seed, secs = int(sys.argv[1]), float(sys.argv[2]); r = np.random.default_rng(seed); U = r.uniform
def load(a):
    f, _, i = a.partition(':'); C = json.load(open(f)); return [C[int(i)]] if i else C
def jit(l, k=None):
    l = copy.deepcopy(l); k = int(r.integers(0, 15 if g.INV else 12)) if k is None else k; sc = U(.3, 1)
    mv = lambda p, d: g.rd((p[0] + U(-d, d)*sc, p[1] + U(-d, d)*sc))
    if k == 0: p = l['pulsar'][0]; p['phase'] = round(float((p['phase'] + U(-.3, .3)) % 1), 2); p['on'] = float(r.choice([.5, 1.])) if U() < .3 else p['on']
    elif k == 1: c = l['cs']; c['ph'] = round(float((c['ph'] + U(-.6, .6)) % 4), 2); c['x'] = round(c['x'] + U(-30, 30)*sc, 1); c['tilt'] = round(float(np.clip(c['tilt'] + U(-4, 4), -14, 14)), 1)
    elif k == 2: e = l['geo'][0]; e['phase'] = round(float((e['phase'] + U(-.6, .6)) % 4), 2); e['p'] = mv(e['p'], 40); e['r'] = round(float(np.clip(e['r'] + U(-8, 8), 60, 95)), 1)
    elif k == 3: l['pulsar'][0]['p'] = mv(l['pulsar'][0]['p'], 40)
    elif k == 4: l['HA'] = mv(l['HA'], 50)
    elif k == 5: l['HB'] = mv(l['HB'], 50)
    elif k == 6: l['G'] = mv(l['G'], 40)
    elif k == 7: i = int(r.integers(0, len(l['planets']))); l['planets'][i]['p'] = mv(l['planets'][i]['p'], 25)
    elif k == 8: l['v0'] = g.rd(np.array(l['v0'])*U(.95, 1.05)); l['fu'] = [round(float(np.clip(f*U(.85, 1.15), .3, .95)), 2) for f in l['fu']]
    elif k == 9: f = l['refl'][0]; f['p'] = mv(f['p'], 25); f['ang'] = round(f['ang'] + U(-.15, .15), 3)
    elif k == 10: l['pulsar'][0]['on'], l['pulsar'][0]['off'] = [(.5, .5), (1., 1.), (.5, 1.5), (1.5, .5), (1., 3.), (3., 1.), (2., 2.)][int(r.integers(0, 7))]  # 강화 /2 뒤 주기가 240 약수
    elif k == 11: l['cs']['up'] = -l['cs']['up']
    elif k in (12, 13):  # 캐링턴(층 2)·액체질소(층 3)를 이긴 길 곁으로 옮김
        m = 2 if k == 12 else 3; w, q = g.grid(l, m, nA=g.NAm[m])
        if w.any():
            i = int(r.choice(np.nonzero(w.ravel())[0])); ii, jj, kk = np.unravel_index(i, w.shape); T = g.xy(l, [ii*4, jj*6, 3 + kk*4], m)[1]
            f = int(r.integers(jj*6 + 10, max(jj*6 + 11, len(T) - 5)))
            if f < len(T):
                if k == 12: e = l['geo'][0]; e['p'] = g.rd(g.side(T, f, float(r.choice([-1, 1]))*U(e['r'] - 30, e['r'] + 20))[0])
                else:
                    pi = [n for n, p in enumerate(l['planets']) if p.get('ab') == 'ice'][0]; R2 = g.S42.PLANET[l['planets'][pi]['cls']][0]
                    l['planets'][pi]['p'] = g.rd(g.side(T, f, float(r.choice([-1, 1]))*U(R2 + 35, R2 + 90))[0])
    elif k == 14: b = l['WB_']; b['p'] = mv(b['p'], 30); b['ang'] = round(float(((b['ang'] + U(-15, 15)*sc + 180) % 360) - 180), 1); b['size'] = [int(np.clip(b['size'][0] + U(-20, 20), 110, 220)), int(np.clip(b['size'][1] + U(-12, 12), 70, 130))]
    return l
if __name__ == '__main__':
    t0 = time.time(); P = [x for a in sys.argv[3:] for x in load(a)]; out = []
    for o0, l0, S0 in P:
        o = g.score(l0); best = (o['s'], l0, o); print('start', o, flush=True)
        while time.time() - t0 < secs*(len(out) + 1)/len(P):
            l = jit(best[1]); o = g.score(l)
            if o['s'] > best[0]: best = (o['s'], l, o); print(round(time.time() - t0), o, flush=True)
        out.append((best[2], best[1], S0))
    out.sort(key=lambda x: -x[0]['s']); json.dump(out, open(f't158a_o_{seed}.json', 'w'), default=float); print('done', [x[0]['s'] for x in out])

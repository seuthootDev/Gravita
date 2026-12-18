# T137j 피날레 검사: 비율 · 거성 F 둘레 돈 각 · 띠 하나씩 빼기/원본 바람 · F 능력 무효. python t137j_fchk.py <fin.json> <ent.npy> [NS]
import sys, json, copy, numpy as np, sim35
d = json.load(open(sys.argv[1])); l = d['l']; E = np.load(sys.argv[2]); E = E[E[:, 8] > 0]
r = np.random.default_rng(7); E = E[r.choice(len(E), min(len(E), int(sys.argv[3]) if len(sys.argv) > 3 else 200), replace=False)]
Fc = np.array([s for s in l['sun'] if s.get('fin')][0]['p'])
def score(l, sweep=False):
    ok = 0; sw = []; rs = []
    for L in np.unique(E[:, 0]):
        e = E[E[:, 0] == L]; A = (L + e[:, 1]).astype(int); B = (L + e[:, 1] + e[:, 2]).astype(int)
        q = sim35.run(l, A, B, L=int(L), maxf=int(L) + 2600, trace=sweep)
        ok += int((q['res'] == 1).sum()); rs += list(q['res'])
        if sweep:
            X = np.array([t[0] for t in q['tr']]); Y = np.array([t[1] for t in q['tr']]); ff = np.array(q['fin_f'])
            for i in range(len(A)):
                if q['res'][i] != 1 or ff[i] < 0: continue
                k0 = ff[i] - int(L); k1 = q['fr'][i] - int(L)
                a = np.unwrap(np.arctan2(Y[k0:k1, i] - Fc[1], X[k0:k1, i] - Fc[0])); sw.append(np.degrees(a[-1] - a[0]))
                if len(sw) == 1: print('fin frames', k1 - k0, 'dmin', int(np.hypot(X[k0:k1, i] - Fc[0], Y[k0:k1, i] - Fc[1]).min()))
    out = ok/len(E)
    if sweep: print('sweep deg', np.percentile(sw, [0, 10, 50, 90, 100]).round(0))
    return out, np.bincount(np.array(rs, int), minlength=20)
s, bc = score(l, True); print('all', round(s, 3), {i: int(c) for i, c in enumerate(bc) if c})
fw = [i for i, w in enumerate(l['wind']) if w.get('fin')]
for i in fw:
    q = copy.deepcopy(l); del q['wind'][i]; print('drop band', i, l['wind'][i]['p'], round(score(q)[0], 3))
    q = copy.deepcopy(l); q['wind'][i]['item'] = 'ability_off'; print('  band orig', i, round(score(q)[0], 3))
q = copy.deepcopy(l); [s_.update(item='ability_off') for s_ in q['sun'] if s_.get('fin')]; print('F giant off', round(score(q)[0], 3))
q = copy.deepcopy(l); q['sun'] = [s_ for s_ in q['sun'] if not s_.get('fin')]; print('F none', round(score(q)[0], 3))

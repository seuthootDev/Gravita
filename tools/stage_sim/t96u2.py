# T96u2 Stage 30 피날레: 자기장 행성 6 → 4 (줄 1 쌍 하나 + 줄 2 쌍 하나). 웜홀·Goal 규약은 t96u.bend 그대로.
#  사용: python t96u2.py base | search <seed> | pick [k=v ...] | robust | harness <out.json> <n>   (sim26, NUMBA_NUM_THREADS=8)
import sys, time, numpy as np, t96m as K, t96m_lane as L, t96m_relay as Rl, t96u as U
FIN = U.FIN; PICK = U.PICK
a_ = np.radians(FIN['phi']); u = np.array([np.cos(a_), np.sin(a_)]); nr = np.array([-u[1], u[0]])
O1 = np.array(FIN['X'], float)                      # FinOut (줄 1 출구)
O2 = O1 + np.array(FIN['D'], float)                 # FinOut2 (줄 2 출구)

def pair(o, s, l, h, sgn):
    c = o + u*s + nr*l
    return [dict(p=tuple(np.round(c + nr*h, 1)), cls=0, ab='mag', spin=int(sgn)), dict(p=tuple(np.round(c - nr*h, 1)), cls=0, ab='mag', spin=int(-sgn))]

def lay4(s1, l1, h1, sg1, s2=PICK['s'], l2=PICK['l'], h2=PICK['h'], sg2=PICK['sgn'], g1=PICK['g1'], g2=PICK['g2'], e1=259.0, e2=0.0, keep=(0, 1, 2, 3), off=()):
    lay = U.drop((0, 1, 2, 3)); e = O1 + u*e1 + nr*e2; lay['worm'][4] = dict(lay['worm'][4], p=(float(round(e[0], 1)), float(round(e[1], 1))))  # FinIn2
    P = pair(O1, s1, l1, h1, sg1) + pair(O2, s2, l2, h2, sg2)
    P = [dict(p, item='ability_off') if i in off else p for i, p in enumerate(P)]
    lay['planets'] = lay['planets'] + [p for i, p in enumerate(P) if i in keep]
    g = O2 + u*g1 + nr*g2; lay['G'] = (float(round(g[0])), float(round(g[1]))); return lay

def goal(lay, C): return float((K.run(lay, C, maxf=K.LF+3000)['res'] == 1).mean())

def need(kw, C):  # 행성 하나씩 뺀 비율 4개 + 쌍 둘 + 넷 다
    out = [goal(lay4(**kw, keep=tuple(j for j in range(4) if j != i)), C) for i in range(4)]
    return out + [goal(lay4(**kw, keep=(2, 3)), C), goal(lay4(**kw, keep=(0, 1)), C), goal(lay4(**kw, keep=()), C)]

if __name__ == '__main__' and sys.argv[1] == 'base':  # 지금 줄 1 쌍 하나씩 남기기(T96m 자리 그대로)
    R, r0, w, C = L.entries(); t0 = time.time()
    for nm, kw in (('keep row1 first', dict(s1=77, l1=0, h1=109, sg1=-1)), ('keep row1 second', dict(s1=199, l1=0, h1=109, sg1=-1))):
        lay = lay4(**kw); print(nm, Rl.ok_geom(lay, FIN['W'], 756), round(goal(lay, C), 4), '%.0fs' % (time.time()-t0))

if __name__ == '__main__' and sys.argv[1] == 'search':  # 줄 1 쌍 자리 무작위(줄 2는 T96u 그대로 + 조금) → 87% 이상만 빼기 검사
    R, r0, w, C = L.entries(); rng = np.random.default_rng(int(sys.argv[2])); t0 = time.time(); out = []; n = 0
    lim = float(sys.argv[3]) if len(sys.argv) > 3 else 240
    while time.time() - t0 < lim:
        kw = dict(s1=int(rng.integers(40, 230)), l1=int(rng.integers(-60, 60)), h1=int(rng.integers(75, 126)), sg1=int(rng.choice([-1, 1])))
        if rng.random() < 0.5: kw.update(s2=int(PICK['s'] + rng.integers(-30, 30)), h2=int(PICK['h'] + rng.integers(-6, 10)))
        if rng.random() < 0.7: kw.update(e1=int(rng.integers(150, 300)), e2=int(rng.integers(-50, 50)))
        lay = lay4(**kw)
        if not Rl.ok_geom(lay, FIN['W'], 756): continue
        n += 1; a = goal(lay, C)
        if a < 0.87: continue
        nd = need(kw, C); out.append((a - max(nd), a, [round(x, 3) for x in nd], kw))
    out.sort(key=lambda t: -t[0]); print('tried', n, 'ok', len(out))
    for o in out[:10]: print('margin %.3f goal %.3f' % o[:2], o[2], o[3])

if __name__ == '__main__' and sys.argv[1] == 'refine':  # python t96u2.py refine <seed> '<kw json>' [sec] — 모든 값 흔들기, 점수 = goal - 가장 덜 떨어지는 하나 빼기
    import json
    R, r0, w, C = L.entries(); rng = np.random.default_rng(int(sys.argv[2])); c0 = json.loads(sys.argv[3]); t0 = time.time(); out = []; n = 0
    lim = float(sys.argv[4]) if len(sys.argv) > 4 else 240
    span = dict(s1=25, l1=15, h1=12, s2=30, l2=25, h2=12, g1=60, g2=40, e1=30, e2=25)
    base = dict(s2=PICK['s'], l2=PICK['l'], h2=PICK['h'], sg2=PICK['sgn'], g1=PICK['g1'], g2=PICK['g2'], e1=259, e2=0); base.update(c0)
    while time.time() - t0 < lim:
        kw = dict(base)
        for k in rng.choice(list(span), int(rng.integers(1, 5)), replace=False): kw[k] = int(round(base[k] + rng.uniform(-span[k], span[k])))
        kw['h1'] = min(kw['h1'], 125); kw['h2'] = min(kw['h2'], 125)
        lay = lay4(**kw)
        if not Rl.ok_geom(lay, FIN['W'], 756): continue
        n += 1; a = goal(lay, C)
        if a < 0.90: continue
        nd = need(kw, C); out.append((a - max(nd[:4]), a, [round(x, 3) for x in nd], kw))
    out.sort(key=lambda t: -t[0]); print('tried', n, 'ok', len(out))
    for o in out[:8]: print('margin %.3f goal %.3f' % o[:2], o[2], json.dumps(o[3]))

if __name__ == '__main__' and sys.argv[1] == 'pc':  # 후보들 퍼즐 그대로 검사: python t96u2.py pc '<kw json>' ...
    import json
    for a in sys.argv[2:]:
        kw = json.loads(a); print(kw, L.puzzle_check(lay4(**kw)))

if __name__ == '__main__' and sys.argv[1] == 'clean':  # python t96u2.py clean <seed> '<kw json>' [sec] — refine + 퍼즐 그대로(새 WIN 0·새 끝없음 0)만
    import json
    R, r0, w, C = L.entries(); rng = np.random.default_rng(int(sys.argv[2])); c0 = json.loads(sys.argv[3]); t0 = time.time(); out = []; n = 0
    lim = float(sys.argv[4]) if len(sys.argv) > 4 else 240
    span = dict(s1=10, l1=8, h1=6, s2=15, l2=15, h2=6, g1=40, g2=25, e1=12, e2=10)
    while time.time() - t0 < lim:
        kw = dict(c0)
        for k in rng.choice(list(span), int(rng.integers(1, 4)), replace=False): kw[k] = int(round(c0[k] + rng.uniform(-span[k], span[k])))
        kw['h1'] = min(kw['h1'], 125); kw['h2'] = min(kw['h2'], 125)
        lay = lay4(**kw)
        if not Rl.ok_geom(lay, FIN['W'], 756): continue
        n += 1; a = goal(lay, C)
        if a < 0.92: continue
        nd = need(kw, C)
        if a - max(nd[:4]) < 0.25: continue
        pc = L.puzzle_check(lay)
        if pc['new_win'] or pc['new_endless']: continue
        out.append((a - max(nd[:4]), a, [round(x, 3) for x in nd], kw)); print('found', out[-1], flush=True)
    out.sort(key=lambda t: -t[1]); print('tried', n, 'clean', len(out))
    for o in out[:8]: print('margin %.3f goal %.3f' % o[:2], o[2], json.dumps(o[3]))

PICK4 = dict(s1=153, l1=13, h1=97, sg1=-1, s2=156, l2=0, h2=108, sg2=-1, g1=295, g2=-21, e1=194, e2=20)
if __name__ == '__main__' and sys.argv[1] == 'pick':
    R, r0, w, C = L.entries(); star = r0['got'][w].astype(bool); kw = dict(PICK4)
    lay = lay4(**kw); print('G', lay['G'], 'FinIn2', lay['worm'][4]['p'], 'planets', [(tuple(float(x) for x in p['p']), p['spin']) for p in lay['planets'][2:]])
    print('new', U.measure(lay, R, r0, w, C, star))
    nd = need(kw, C); print('drop planet 0..3', [round(x, 3) for x in nd[:4]], 'drop row1 pair', round(nd[4], 3), 'drop row2 pair', round(nd[5], 3), 'drop all', round(nd[6], 3))
    print('ability off planet 0..3', [round(goal(lay4(**kw, off=(i,)), C), 3) for i in range(4)], 'all', round(goal(lay4(**kw, off=(0, 1, 2, 3)), C), 3))
    print('puzzle', L.puzzle_check(lay))
    for nm, T in (('base', (90, 160, 485, 505)), ('star', (60, 130, 523, 671)), ('idle', (0, 0, 0, 0))):
        q = K.run(lay, np.array([T]), maxf=4000); print(nm, K.NAMES[int(q['res'][0])], int(q['fr'][0]), bool(q['got'][0]), 'fuel %.2f' % q['fuel'][0])
    fr0 = r0['fr'][w]
    for dd in (0, 20, 40):
        q = K.run(lay, C, maxf=K.LF+3000, A3=fr0 + dd, B3=fr0 + dd + 200); print('burn at +%d' % dd, {K.NAMES[int(k)]: int(v) for k, v in zip(*np.unique(q['res'], return_counts=True))})
    for k, d in (('s1', 10), ('l1', 10), ('h1', 6), ('s2', 10), ('l2', 10), ('h2', 6), ('g1', 20), ('g2', 10), ('e1', 10), ('e2', 10)):
        print(' nb', k, '-%d %.3f +%d %.3f' % (d, goal(lay4(**dict(kw, **{k: kw[k]-d})), C), d, goal(lay4(**dict(kw, **{k: kw[k]+d})), C)))

if __name__ == '__main__' and sys.argv[1] == 'robust':
    for k, d in (('s1', 4), ('l1', 4), ('h1', 3), ('s2', 4), ('h2', 3), ('g1', 6), ('g2', 6), ('e1', 5), ('e2', 5)):
        for sg in (-1, 1): print(k, sg*d, L.puzzle_check(lay4(**dict(PICK4, **{k: PICK4[k]+sg*d}))), flush=True)

if __name__ == '__main__' and sys.argv[1] == 'harness':  # python t96u2.py harness <out.json> <n>
    import json
    R, r0, w, C = L.entries(); lay = lay4(**PICK4); q = K.run(lay, C, maxf=K.LF+3000)
    idx = np.random.default_rng(0).choice(len(C), int(sys.argv[3]), replace=False)
    fail = np.where(q['res'] != 1)[0][:4]; idx = np.unique(np.concatenate([idx, fail]))
    out = [dict(thrust=[int(v) for v in (C[i] if C[i][3] > 0 else C[i][:2])], res=K.NAMES[int(q['res'][i])], fr=int(q['fr'][i]), star=bool(q['got'][i])) for i in idx]
    json.dump(out, open(sys.argv[2], 'w')); print(len(out), {k: sum(1 for x in out if x['res'] == k) for k in ('WIN', 'PLANET', 'MAP_OUT')})

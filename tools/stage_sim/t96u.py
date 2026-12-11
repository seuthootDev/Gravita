# T96u Stage 30 피날레: 자기장 행성 쌍이 하는 일 재기 — 지금 vs 능력 끔(중력만) vs 행성 제거(웜홀 2쌍만).
#  사용: python t96u.py cmp   (sim26, NUMBA_NUM_THREADS=8)
import sys, time, numpy as np, t96m as K, t96m_lane as L, t96m_relay as Rl, t96m_nb2 as N
FIN = N.FIN

def variant(nm):
    lay = Rl.relay(**FIN); fin = lay['planets'][2:]
    if nm == 'abil_off': lay['planets'] = lay['planets'][:2] + [dict(p, item='ability_off') for p in fin]
    if nm == 'removed': lay['planets'] = lay['planets'][:2]
    return lay

def measure(lay, R, r0, w, C, star):
    q = K.run(lay, C, maxf=K.LF+3000); win = q['res'] == 1; fin = q['fr'] - r0['fr'][w]
    res = {K.NAMES[int(k)]: int(v) for k, v in zip(*np.unique(q['res'], return_counts=True))}
    return dict(goal=round(float(win.mean()), 4), star=f'{(win & star).sum()}/{star.sum()}', nostar=f'{(win & ~star).sum()}/{(~star).sum()}', res=res,
                fin=np.percentile(fin[win], [0, 50, 100]).round().tolist() if win.any() else None)

if __name__ == '__main__' and sys.argv[1] == 'cmp':
    R, r0, w, C = L.entries(); star = r0['got'][w].astype(bool); t0 = time.time()
    for nm in ('now', 'abil_off', 'removed'):
        print(nm, measure(variant(nm), R, r0, w, C, star), '%.0fs' % (time.time()-t0))

def drop(idx):  # 피날레 쌍 번호(0..3: 줄1 첫·둘째, 줄2 첫·둘째) 중 idx를 뺌. 쌍 k = 행성 2k, 2k+1
    lay = Rl.relay(**FIN); fin = lay['planets'][2:]
    lay['planets'] = lay['planets'][:2] + [p for i, p in enumerate(fin) if i // 2 not in idx]; return lay

if __name__ == '__main__' and sys.argv[1] == 'pairs':
    R, r0, w, C = L.entries(); star = r0['got'][w].astype(bool)
    for idx in ((0,), (1,), (2,), (3,), (0, 2), (1, 3), (0, 3), (1, 2), (0, 1), (2, 3)):
        print('drop', idx, measure(drop(idx), R, r0, w, C, star))

def three(d=0.0, dg=None, dh=0.0):  # 쌍 2를 빼고 줄 2 남은 쌍(3)을 축 방향으로 -d, Goal을 -dg 당김, 쌍 3 폭 h+dh
    lay = drop((2,)); a = np.radians(FIN['phi']); u = np.array([np.cos(a), np.sin(a)]); nr = np.array([-u[1], u[0]])
    dg = d if dg is None else dg
    for p in lay['planets'][-2:]:
        v = np.array(p['p']) - u*d; s = np.sign(np.dot(v - np.array(FIN['X']) - np.array(FIN['D']), nr))
        p['p'] = tuple(np.round(v + nr*s*dh, 1))
    g = np.array(lay['G']) - u*dg; lay['G'] = (float(round(g[0])), float(round(g[1]))); return lay

if __name__ == '__main__' and sys.argv[1] == 'three':
    R, r0, w, C = L.entries(); star = r0['got'][w].astype(bool); out = []
    for d in (0, 30, 60, 90, 122):
        for dg in (d - 30, d, d + 30):
            for dh in (-10, 0, 10):
                lay = three(d, dg, dh)
                if not Rl.ok_geom(lay, FIN['W'], 756): continue
                q = K.run(lay, C, maxf=K.LF+3000); out.append((float((q['res'] == 1).mean()), d, dg, dh))
    out.sort(reverse=True); [print(o) for o in out[:10]]

NEW = dict(d=122.0, dg=122.0, dh=0.0)
if __name__ == '__main__' and sys.argv[1] == 'final':
    R, r0, w, C = L.entries(); star = r0['got'][w].astype(bool); lay = three(**NEW)
    print('G', lay['G'], 'fin planets', [(p['p'], p['spin']) for p in lay['planets'][2:]])
    print('new', measure(lay, R, r0, w, C, star))
    base = lay['planets']
    for k in range(3):  # 남은 쌍 하나씩 빼기 / 능력만 끄기
        l2 = dict(lay); l2['planets'] = base[:2] + [p for i, p in enumerate(base[2:]) if i // 2 != k]; print(' drop pair', k, measure(l2, R, r0, w, C, star))
        l3 = dict(lay); l3['planets'] = base[:2] + [dict(p, item='ability_off') if i // 2 == k else p for i, p in enumerate(base[2:])]; print(' off pair', k, measure(l3, R, r0, w, C, star))
    l4 = dict(lay); l4['planets'] = base[:2]; print(' removed all', measure(l4, R, r0, w, C, star))
    print('puzzle', L.puzzle_check(lay))
    for nm, T in (('base', (90, 160, 485, 505)), ('star', (60, 130, 523, 671)), ('idle', (0, 0, 0, 0))):
        q = K.run(lay, np.array([T]), maxf=4000); print(nm, K.NAMES[int(q['res'][0])], int(q['fr'][0]), bool(q['got'][0]), 'fuel %.2f' % q['fuel'][0])
    fr0 = r0['fr'][w]
    for dd in (0, 20, 40):
        q = K.run(lay, C, maxf=K.LF+3000, A3=fr0 + dd, B3=fr0 + dd + 200); print('burn at +%d' % dd, {K.NAMES[int(k)]: int(v) for k, v in zip(*np.unique(q['res'], return_counts=True))})

def bend(s, l, h, sgn, g1, g2, pair=True):  # 줄 1 = 지금 쌍 2개, 줄 2 = FinOut2에서 축 s·옆 l 자리 쌍 1개(폭 ±h) → Goal = FinOut2 + u·g1 + nr·g2
    lay = drop((2, 3)); a = np.radians(FIN['phi']); u = np.array([np.cos(a), np.sin(a)]); nr = np.array([-u[1], u[0]])
    o = np.array(FIN['X']) + np.array(FIN['D']); c = o + u*s + nr*l
    if pair: lay['planets'] = lay['planets'] + [dict(p=tuple(np.round(c + nr*h, 1)), cls=0, ab='mag', spin=int(sgn)), dict(p=tuple(np.round(c - nr*h, 1)), cls=0, ab='mag', spin=int(-sgn))]
    g = o + u*g1 + nr*g2; lay['G'] = (float(round(g[0])), float(round(g[1]))); return lay

if __name__ == '__main__' and sys.argv[1] == 'bend':
    R, r0, w, C = L.entries(); rng = np.random.default_rng(int(sys.argv[2])); t0 = time.time(); out = []
    while time.time() - t0 < 230:
        kw = dict(s=rng.uniform(50, 220), l=rng.uniform(-130, 130), h=rng.uniform(70, 125), sgn=int(rng.choice([-1, 1])), g1=rng.uniform(80, 450), g2=rng.uniform(-280, 280))
        lay = bend(**kw)
        if not Rl.ok_geom(lay, FIN['W'], 756): continue
        a = float((K.run(lay, C, maxf=K.LF+3000)['res'] == 1).mean())
        if a < 0.9: continue
        b = float((K.run(bend(**kw, pair=False), C, maxf=K.LF+3000)['res'] == 1).mean()); out.append((a - b, b, a, kw))
    out.sort(key=lambda t: -t[0]); print('ok>=0.9', len(out))
    for o in out[:8]: print('gain %.3f without %.3f with %.3f' % o[:3], {k: round(v, 1) for k, v in o[3].items()})

if __name__ == '__main__' and sys.argv[1] == 'refine':
    R, r0, w, C = L.entries(); rng = np.random.default_rng(int(sys.argv[2])); t0 = time.time(); out = []
    c0 = dict(s=138.0, l=10.0, h=122.0, sgn=-1, g1=245.0, g2=-2.0)
    while time.time() - t0 < 230:
        kw = dict(c0, s=c0['s']+rng.uniform(-30, 40), l=c0['l']+rng.uniform(-15, 15), h=min(125, c0['h']+rng.uniform(-15, 3)), g1=c0['g1']+rng.uniform(-30, 70), g2=c0['g2']+rng.uniform(-20, 20))
        kw = {k: (round(v) if isinstance(v, float) else v) for k, v in kw.items()}
        lay = bend(**kw)
        if not Rl.ok_geom(lay, FIN['W'], 756): continue
        a = float((K.run(lay, C, maxf=K.LF+3000)['res'] == 1).mean())
        if a < 0.95: continue
        b = float((K.run(bend(**kw, pair=False), C, maxf=K.LF+3000)['res'] == 1).mean()); out.append((a - b, b, a, kw))
    out.sort(key=lambda t: -t[0]); print('ok>=0.95', len(out))
    for o in out[:10]: print('gain %.3f without %.3f with %.3f' % o[:3], o[3], bend(**o[3])['G'])

PICK = dict(s=156, l=0, h=106, sgn=-1, g1=314, g2=-8)
if __name__ == '__main__' and sys.argv[1] == 'pick':
    R, r0, w, C = L.entries(); star = r0['got'][w].astype(bool); kw = dict(PICK)
    for a in sys.argv[2:]: k, v = a.split('='); kw[k] = int(v)
    lay = bend(**kw); print('kw', kw, 'G', lay['G'], 'fin planets', [(tuple(float(x) for x in p['p']), p['spin']) for p in lay['planets'][2:]])
    print('new', measure(lay, R, r0, w, C, star)); base = lay['planets']
    for k in range(3):
        l2 = dict(lay); l2['planets'] = base[:2] + [p for i, p in enumerate(base[2:]) if i // 2 != k]; print(' drop pair', k, measure(l2, R, r0, w, C, star)['goal'])
        l3 = dict(lay); l3['planets'] = base[:2] + [dict(p, item='ability_off') if i // 2 == k else p for i, p in enumerate(base[2:])]; print(' off pair', k, measure(l3, R, r0, w, C, star)['goal'])
    l4 = dict(lay); l4['planets'] = base[:2]; print(' removed all', measure(l4, R, r0, w, C, star)['goal'])
    l5 = dict(lay); l5['planets'] = base[:2] + [dict(p, item='ability_off') for p in base[2:]]; print(' ability off all', measure(l5, R, r0, w, C, star)['goal'])
    print('puzzle', L.puzzle_check(lay))
    for nm, T in (('base', (90, 160, 485, 505)), ('star', (60, 130, 523, 671)), ('idle', (0, 0, 0, 0))):
        q = K.run(lay, np.array([T]), maxf=4000); print(nm, K.NAMES[int(q['res'][0])], int(q['fr'][0]), bool(q['got'][0]), 'fuel %.2f' % q['fuel'][0])
    fr0 = r0['fr'][w]
    for dd in (0, 20, 40):
        q = K.run(lay, C, maxf=K.LF+3000, A3=fr0 + dd, B3=fr0 + dd + 200); print('burn at +%d' % dd, {K.NAMES[int(k)]: int(v) for k, v in zip(*np.unique(q['res'], return_counts=True))})
    for nm, d in (('s-15', dict(s=kw['s']-15)), ('s+15', dict(s=kw['s']+15)), ('h-10', dict(h=kw['h']-10)), ('h+10', dict(h=kw['h']+10)), ('l-10', dict(l=-10)), ('l+10', dict(l=10)), ('g1-20', dict(g1=kw['g1']-20)), ('g1+20', dict(g1=kw['g1']+20)), ('g2-15', dict(g2=-15)), ('g2+15', dict(g2=15))):
        print(' nb', nm, round(float((K.run(bend(**dict(kw, **d)), C, maxf=K.LF+3000)['res'] == 1).mean()), 3))

if __name__ == '__main__' and sys.argv[1] == 'nw':
    R, old = K.old_sets(); t0 = time.time()
    n = K.run(bend(**PICK), R, maxf=K.LF+4000); idx = np.where((n['res'] == 1) & (old['res'] != 1))[0]
    print('new win rows', [(R[i].tolist(), K.NAMES[int(old['res'][i])], int(old['fr'][i]), int(n['fr'][i])) for i in idx], '%.1fs' % (time.time()-t0))
    q = K.run(bend(**PICK), R[idx], maxf=K.LF+4000, trace=True)
    for k, t in enumerate(q['tr']):
        tr = np.stack(t); print(' path', [(int(tr[f, 0]), int(tr[f, 1])) for f in range(0, tr.shape[0], 60)])
    out = []
    for d in [dict(g2=g2, g1=g1, s=s) for g2 in (-15, 0, 15) for g1 in (290, 310, 330) for s in (110, 120, 135)]:
        kw = dict(PICK, **d); lay = bend(**kw); pc = L.puzzle_check(lay)
        if pc['new_win'] == 0 and pc['new_endless'] == 0: out.append((1 - pc['lost_win'] / 2483, d))
        if time.time() - t0 > 250: break
    out.sort(key=lambda t: -t[0]); print('clean', len(out)); [print(o) for o in out[:8]]

if __name__ == '__main__' and sys.argv[1] == 'clean':
    R, r0, w, C = L.entries(); t0 = time.time(); out = []; rng = np.random.default_rng(int(sys.argv[2]))
    while time.time() - t0 < 250:
        kw = dict(PICK, s=int(rng.integers(100, 200)), g1=int(rng.integers(300, 430)), g2=int(rng.integers(-50, 50)), h=int(rng.integers(104, 116)))
        lay = bend(**kw)
        if not Rl.ok_geom(lay, FIN['W'], 756): continue
        a = float((K.run(lay, C, maxf=K.LF+3000)['res'] == 1).mean())
        if a < 0.93: continue
        pc = L.puzzle_check(lay)
        if pc['new_win'] or pc['new_endless']: continue
        b = float((K.run(bend(**kw, pair=False), C, maxf=K.LF+3000)['res'] == 1).mean()); out.append((a - b, b, a, kw, lay['G']))
    out.sort(key=lambda t: -t[0]); print('clean', len(out))
    for o in out[:10]: print('gain %.3f without %.3f with %.3f' % o[:3], o[3], o[4])

if __name__ == '__main__' and sys.argv[1] == 'robust':
    for d in [dict(s=PICK['s']+ds) for ds in (-6, -3, 3, 6)] + [dict(g1=PICK['g1']+dg) for dg in (-6, 6)] + [dict(g2=PICK['g2']+dg) for dg in (-6, 6)] + [dict(h=PICK['h']+dh) for dh in (-3, 3)]:
        print(d, L.puzzle_check(bend(**dict(PICK, **d))))

if __name__ == '__main__' and sys.argv[1] == 'harness':  # python t96u.py harness <out.json> <n>
    import json
    R, r0, w, C = L.entries(); lay = bend(**PICK); q = K.run(lay, C, maxf=K.LF+3000)
    idx = np.random.default_rng(0).choice(len(C), int(sys.argv[3]), replace=False)
    fail = np.where(q['res'] != 1)[0][:4]; idx = np.unique(np.concatenate([idx, fail]))  # 실패 몇 개도 같이 대조
    out = [dict(thrust=[int(v) for v in (C[i] if C[i][3] > 0 else C[i][:2])], res=K.NAMES[int(q['res'][i])], fr=int(q['fr'][i]), star=bool(q['got'][i])) for i in idx]
    json.dump(out, open(sys.argv[2], 'w')); print(len(out), {k: sum(1 for x in out if x['res'] == k) for k in ('WIN', 'PLANET', 'MAP_OUT')})

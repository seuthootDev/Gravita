# T96i: 반사판 통로 탐색 2. 필수 = 새 WIN 0·새 끝없음 0·해법/별/꾹 WIN, 점수 = 입력 없이 Goal + 0.01 × 피날레 튕김 중앙값. python t96i_search2.py <seed> <초> [phi_lo phi_hi]
import t96i as I, numpy as np, sim24 as S, time, sys
t = time.time(); rng = np.random.default_rng(int(sys.argv[1])); T = float(sys.argv[2])
plo, phi_ = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (0, 35)
SOL = [(30, 138, False), (30, 133, True), (30, 2000, False)]
def check(kw, soft=False):
    lay = I.build(**kw)
    if lay['G'][1] > 560 or lay['wb'][2] > 2000: return None
    if any(b['p'][1] + abs(np.sin(b['ang']))*b['len']/2 > 600 for b in lay['refl'][1:]): return None
    r = S.run(lay, [s[0] for s in SOL], [s[1] for s in SOL], L=I.LF, maxf=3000)
    if not (r['res'] == 1).all() or not r['got'][1] or r['got'][0]: return None
    o = I.old_sets(); w = np.where(o['r0']['res'] == 1)[0]; Bc = np.minimum(o['B'][w], o['r0']['fr'][w])
    cn = S.run(lay, o['A'][w], Bc, L=I.LF, maxf=I.LF+3000); ok = cn['res'] == 1; ni = float(ok.mean())
    gs = o['r0']['got'][w]; ns = float(ok[gs].mean())
    if ni < 0.9 or ns < float(__import__("os").environ.get("NS_MIN", "0.8")): return None
    e = I.evaluate(lay, quick=True)
    if e['new_win'] or (e['new_endless'] and not soft): return None
    bm = float(np.median(cn['bounces'][ok])) - 1
    return min(ni, ns) + 0.01*min(bm, 7) - 0.001*e['noinput_res'].get(0, 0) - 0.01*e['new_endless'], ni, bm, e['noinput_res'], int(r['fr'][0]), ns
best = []
while time.time()-t < T:
    nt = int(rng.integers(3, 5)); nb = 7-nt
    kw = dict(M=(int(rng.integers(985, 1040)), int(rng.integers(170, 225))), phi=float(rng.uniform(plo, phi_)), h=float(rng.uniform(65, 110)),
              Lc=float(rng.uniform(400, 800)), nt=nt, nb=nb, st=float(rng.uniform(0, 80)), gx=float(rng.uniform(-40, -10)), sb=float(rng.uniform(-20, 10)))
    c = check(kw)
    if c: best.append((c, kw)); print('%.4f ni %.4f bounce %.1f' % c[:3], 'star %.3f' % c[5], c[3], 'solf', c[4], kw, flush=True)
print('done %.0fs' % (time.time()-t))

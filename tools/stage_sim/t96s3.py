# T96s3 Stage 20 피날레 줄이기(INBOX 2026-12-11): T96s2 판 5장 중 실제로 튕기는 판만 남김(가림 판 3장 빼기), Goal·판 옮겨 새 WIN 0.
#  사용: python t96s3.py base | drop [json] | search <seed> <초> [json] | check  (sim26, NUMBA_NUM_THREADS=8)
import sys, os, json, time, numpy as np, sim26 as S, t96s2 as B, t96k as K, t96k_chute as C
FIN_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), 't96s3_best.json')

def ev(P, nm=''):
    lay = B.build(P); d = B.ni(); r = B.right_set()
    q = S.run(lay, d['A'], d['Bc'], L=B.LF, maxf=B.LF+3000); w = q['res'] == 1
    rr = S.run(lay, r['A'], r['B'], L=B.LF, maxf=B.LF+4000)
    print('%-12s win %.3f base %.3f late %.3f star %.3f steam10 %.3f bounces_med %.1f newWIN %d endless %d pen %.3f' % (nm, w.mean(), w[d['base']].mean(), w[~d['base']].mean(), w[d['got']].mean(),
          (w & (q['steam_f'] >= 10)).mean(), np.median(q['bounces'][w]) if w.any() else -1, (rr['res'] == 1).sum(), (rr['res'] == 0).sum(), B.penalty(lay)), flush=True)
    return w.mean(), int((rr['res'] == 1).sum())

def drop(P):
    ev(P, 'all')
    for i in range(len(P['boards'])):
        Q = json.loads(json.dumps(P)); Q['boards'].pop(i); ev(Q, 'no board%d' % (i+1))
    for i in range(len(P['pairs'])):
        lay = B.build(P); fin = lay['planets'][2:]
        for nm, pl in (('pair abil_off', lay['planets'][:2] + [dict(p, ab=None) for p in fin]), ('pair removed', lay['planets'][:2])):
            lay2 = dict(lay); lay2['planets'] = pl; d = B.ni(); q = S.run(lay2, d['A'], d['Bc'], L=B.LF, maxf=B.LF+3000)
            print('%-12s win %.3f' % (nm, (q['res'] == 1).mean()))

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'base':
        P = json.load(open(B.FIN_JSON)); ev(P, 'T96s2')
        Q = json.loads(json.dumps(P)); Q['boards'] = Q['boards'][:2]; ev(Q, 'only 1,2')
    elif cmd == 'drop':
        drop(json.load(open(sys.argv[2] if len(sys.argv) > 2 else FIN_JSON)))

def need(P, q0=None):
    """판마다 빼면 입력 없이 결과(res, fr)가 바뀌는 비율 — '실제로 튕기는 판' 척도."""
    d = B.ni()
    if q0 is None: q0 = S.run(B.build(P), d['A'], d['Bc'], L=B.LF, maxf=B.LF+1500)
    out = []
    for i in range(len(P['boards'])):
        Q = dict(P, boards=[b for j, b in enumerate(P['boards']) if j != i])
        q = S.run(B.build(Q), d['A'], d['Bc'], L=B.LF, maxf=B.LF+1500)
        out.append(float(((q['res'] != q0['res']) | (q['fr'] != q0['fr'])).mean()))
    return out

NEED = [float(os.environ.get('NEED', 0.15))]
def score2(P):
    s, inf, lay, q = B.score(P)
    nd = need(P); inf['need'] = [round(x, 2) for x in nd]
    s -= sum(max(0.0, NEED[0] - x) for x in nd)
    return s, inf, lay, q

def perturb2(P, rng, s):
    while True:
        Q = B.perturb(P, rng, s)
        if len(Q['boards']) == len(P['boards']): return Q

if __name__ == '__main__' and sys.argv[1] == 'search':
    # 담금질(B.anneal과 같음) — 판 수 고정(시작 json의 판 수), 전역 최고는 penalty 0·새 WIN 0·puzzle_ok만
    seed, TL = int(sys.argv[2]), float(sys.argv[3]); rng = np.random.default_rng(seed); t0 = time.time()
    start = json.load(open(sys.argv[4])); nb = int(os.environ.get('NB', 2))
    if len(start['boards']) > nb: start['boards'] = start['boards'][:nb]
    T0 = float(os.environ.get('T0', 0.03)); CH = float(os.environ.get('CH', 90)); B.NWW[0] = float(os.environ.get('NWW', 0.02))
    gb = (-9, None, None); n = 0; P0 = start
    while time.time() - t0 < TL:
        P = json.loads(json.dumps(P0)); cur = score2(P)[0]; tc = time.time()
        while time.time() - tc < CH and time.time() - t0 < TL:
            n += 1; Q = perturb2(P, rng, rng.choice([0.3, 1.0, 2.5])); s_, inf, ly, _ = score2(Q)
            Tt = T0*max(0.0, 1 - (time.time()-tc)/CH) + 1e-6
            if s_ > cur or rng.random() < np.exp((s_ - cur)/Tt): P, cur = Q, s_
            if s_ > gb[0] and B.penalty(ly) == 0 and inf['nw'] == 0 and min(inf['need']) >= NEED[0]:
                ok, e = B.puzzle_ok(ly)
                if ok: gb = (s_, inf, Q); print('%.4f' % s_, inf, '%.0fs' % (time.time()-t0), flush=True)
        if gb[2] is not None: P0 = gb[2]
    if gb[2] is not None: json.dump(gb[2], open('_s3_best%d.json' % seed, 'w'))
    print('best', gb[0], gb[1], 'evals', n)

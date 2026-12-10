# T96o 새 WIN·새 끝없음 줄 진단: 레일 입구 닿음 순서, 끝 자리·속도.
import sys, numpy as np, t96o as K, t96o_b as B, t96o_chk as Ch
cfg = Ch.CFG; l = B.lay(cfg); p, r = Ch.puzzle_check(l); print(p)
R, r0 = K.old_sets()
for nm, m in (('new_win', (r['res'] == 1) & (r0['res'] != 1)), ('endless', (r['res'] == 0) & (r0['res'] != 0))):
    ix = np.where(m)[0]
    if not len(ix): continue
    q = K.run(l, R[ix], trace=True, maxf=4000); tr = np.array([np.stack(t) for t in q['tr']])
    gates = [K.OLDG, cfg['X1']] + [rr[0] for rr in cfg['rails']]
    from collections import Counter
    seqc = Counter()
    for k in range(len(ix)):
        x = tr[:, 0, k]; y = tr[:, 1, k]; seq = []
        for f in range(0, len(x)):
            for gi, g in enumerate(gates):
                if np.hypot(x[f]-g[0], y[f]-g[1]) < 40 and (not seq or seq[-1] != gi): seq.append(gi)
        e = int(q['fr'][k]) if q['res'][k] else len(x)-1
        seqc[(tuple(seq), int(np.hypot(*tr[min(e, len(x)-1), 2:4, k])) // 20 * 20)] += 1
    print(nm, len(ix))
    for s, c in seqc.most_common(12): print('  ', c, 'gates', s[0], 'speed~', s[1])

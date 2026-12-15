import sys, json, numpy as np, sim33 as S, t132d_lay as Y, t132d as T
SP = float(np.hypot(*Y.V0))
def apply(d):
    Y.SHIP = tuple(d['ship']); Y.V0 = (SP*np.cos(d['ang']), SP*np.sin(d['ang'])); Y.FRB = dict(p=tuple(d['frb']), cls=d['cls'], phase=0.0)
if __name__ == '__main__':
    for line in open(sys.argv[1], encoding='utf-8'):
        if not line.startswith('HIT'): continue
        d = json.loads(line[line.index('{'):]); apply(d)
        l1 = Y.main1(room=False)
        ok = [L for L in range(180) if S.run(l1, [L], [L], L=L, maxf=700)['res'][0] == 17]
        cf = int(S.run(l1, [ok[len(ok)//2]], [ok[len(ok)//2]], L=ok[len(ok)//2], maxf=700)['core_f'][0])
        print('==', d, 'L', ok[0], '-', ok[-1], 'core_f-L', cf - ok[len(ok)//2])
        for L in (ok[0], ok[len(ok)//2], ok[-1]):
            w, As, Ns, r = T.tab2(Y.main2(Y.ANSWER), L=L, As=range(0, 451, 4))
            rows = [(a, Ns[w[i]].min(), Ns[w[i]].max(), w[i].sum()) for i, a in enumerate(As) if w[i].any()]
            print('  L', L, 'WIN', w.sum(), 'hold', w[:, -1].sum(), 'A', rows[0][0] if rows else '-', '-', rows[-1][0] if rows else '-', [r_ for r_ in rows[::4]])

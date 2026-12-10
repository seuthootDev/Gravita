# T96o 최종 배치(정수 좌표, 씬과 같음). 사용: python t96o_fin.py check | sol | esc | harness <out.json> <n>
import sys, json, numpy as np, t96o as K, t96o_b as B, t96o_chk as Ch, t96o_c2 as C2, t96o_rs as RS
FIN = dict(X1=(1751, 687), rails=[[(1751, 687), (1751, 617), (1786, 572), (1841, 557), (1901, 557)],
                                  [(1981, 557), (2041, 557), (2076, 517), (2076, 457), (2041, 417), (1981, 407), (1931, 407)],
                                  [(1851, 407), (1801, 407), (1766, 367), (1771, 307), (1811, 277), (1871, 277)],
                                  [(1951, 277), (2011, 277), (2051, 247), (2101, 246), (2151, 247)]],
           ch=[(1941, 557), (1891, 407), (1911, 277)], pl=[((2129, 355), 0)], G=(2183, 508), vmax=170.0)  # = t96o_rs.cfg(111,-3,110,-10,180,1,0) 반올림
HIDE = (2340, 550)
def L(): return B.lay(FIN)
if __name__ == '__main__':
    m = sys.argv[1]; l = L()
    if m == 'check':
        g, sw, sn, cn, q, C, r0, w = Ch.goal_rate(l); win = q['res'] == 1; fr = q['fr'][win] - r0['fr'][w][win]
        print('goal %.4f (%d/%d) star %d/%d' % (g, win.sum(), len(win), sw, sn), cn, 'finale frames', np.percentile(fr, [0, 50, 100]))
        print('puzzle', Ch.puzzle_check(l)[0], 'drift', C2.drift_eval(FIN))
        inv = lambda x: dict(x, planets=[dict(x['planets'][0], item='gravity_invert')] + x['planets'][1:])
        R = K.rows(); o0 = K.run(inv(K.old_lay()), R, maxf=4000); o1 = K.run(inv(l), R, maxf=4000)
        print('item table: new WIN', int(((o1['res'] == 1) & (o0['res'] != 1)).sum()), 'new endless', int(((o1['res'] == 0) & (o0['res'] != 0)).sum()))
        w = o0['res'] == 1; qi = K.run(inv(l), K.clip(R[w], o0['fr'][w]), maxf=4000); print('item entries goal', K.cnt(qi))
    if m == 'sol':
        for nm, T in K.SOL:
            o = K.run(l, np.array([T]), maxf=4000); print(nm, K.NAMES.get(int(o['res'][0])), int(o['fr'][0]), bool(o['got'][0]), 'fuel %.2f' % o['fuel'][0], 'exit_f', int(o['exit_f'][0]))
    if m == 'esc':
        R, r0, w, Cn = K.entries(); row = Cn[RS._REP(Cn)]; ef = int(K.run(l, row[None], maxf=4000)['exit_f'][0])
        AS = np.arange(-40, 81, 4); NS = np.array([3, 6, 9, 12, 18, 24, 30]); A = np.repeat(ef + AS, len(NS)); Bn = A + np.tile(NS, len(AS)); n = len(A)
        o = K.S.run(l, np.full(n, row[1]), np.full(n, row[2]), A3=A, B3=Bn, shift=np.full(n, row[0]), maxf=4000, trace=True)
        tr = np.array([np.stack(t) for t in o['tr']])
        hid = np.array([np.hypot(tr[:, 0, k] - HIDE[0], tr[:, 1, k] - HIDE[1]).min() < 40 for k in range(n)])
        print('R4 exit', ef, 'N', NS, '(H = 숨은 장소 반경 40 지남, G = Goal, o = 그 밖 맵 밖, P = 충돌)')
        for i, a in enumerate(AS):
            sl = slice(i*len(NS), (i+1)*len(NS))
            print('%4d %s' % (a, ''.join('H' if h else {1: 'G', 4: 'o', 2: 'P', 0: 'e'}.get(int(v), '?') for v, h in zip(o['res'][sl], hid[sl]))))
        # 모든 진입에서: 내림 뒤 0..30프레임 시작 12프레임 밀기
        g, sw, sn, cn, q, C, r0, w = Ch.goal_rate(l); ex = K.run(l, C, maxf=4000)['exit_f']
        for a in (0, 12, 24):
            o2 = K.S.run(l, C[:, 1], C[:, 2], A3=ex + a, B3=ex + a + 12, shift=C[:, 0], maxf=4000); print('all entries push +%d N12' % a, K.cnt(o2))
    if m == 'harness':
        g, sw, sn, cn, q, C, r0, w = Ch.goal_rate(l)
        idx = np.random.default_rng(0).choice(len(C), int(sys.argv[3]), replace=False)
        out = [dict(L=int(C[i][0]), thrust=[int(C[i][0] + C[i][1]), int(C[i][0] + C[i][2])], res=K.NAMES.get(int(q['res'][i])), fr=int(q['fr'][i]), star=bool(q['got'][i])) for i in sorted(idx)]
        ex = K.run(l, C, maxf=4000)['exit_f']
        for i, (a, n) in zip(idx[:8], ((0, 12), (12, 12), (24, 18), (-8, 30), (40, 30), (60, 6), (100, 30), (16, 3))):
            o = K.S.run(l, C[i:i+1, 1], C[i:i+1, 2], A3=ex[i:i+1] + a, B3=ex[i:i+1] + a + n, shift=C[i:i+1, 0], maxf=4000)
            out.append(dict(L=int(C[i][0]), thrust=[int(C[i][0] + C[i][1]), int(C[i][0] + C[i][2]), int(C[i][0] + ex[i] + a), int(C[i][0] + ex[i] + a + n)],
                            res=K.NAMES.get(int(o['res'][0])), fr=int(o['fr'][0]), star=bool(o['got'][0]), esc=[a, n]))
        json.dump(out, open(sys.argv[2], 'w')); print(len(out), {k: sum(1 for x in out if x['res'] == k) for k in ('WIN', 'PLANET', 'MAP_OUT')})

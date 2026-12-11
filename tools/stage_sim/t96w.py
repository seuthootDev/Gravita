# T96w Stage 40 피날레: 정거장을 은하수 길 위에 겹쳐 6개(sim27 = 길 위에서도 급유). 사용: python t96w.py eq | check | sol | esc | drop | fuel
import sys, copy, numpy as np, sim27
sys.modules['sim26'] = sim27
import t96o as K, t96o_b as B, t96o_chk as Ch, t96o_c2 as C2, t96o_fin as F
CH6 = [(1811, 565), (2076, 487), (2011, 412), (1768, 337), (2031, 262), (2101, 246)]
FIN = dict(F.FIN, ch=CH6)
def L(c=FIN): return B.lay(c)
def goal(l):
    g, sw, sn, cn, q, C, r0, w = Ch.goal_rate(l); return g, sw, sn, cn, q, C
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'eq':  # 옛 배치(정거장 틈 3개): 길 위 궤적에 정거장이 안 닿으면 sim26 = sim27
        import importlib.util as U
        sp = U.spec_from_file_location('sim26_real', 'sim26.py'); sim26 = U.module_from_spec(sp); sp.loader.exec_module(sim26)
        R, r0, w, C = K.entries(); l = B.lay(F.FIN)
        a = sim26.run(l, C[:, 1], C[:, 2], shift=C[:, 0], maxf=4000); b = sim27.run(l, C[:, 1], C[:, 2], shift=C[:, 0], maxf=4000)
        print('entries', len(C), {k: int((a[k] != b[k]).sum()) for k in ('res', 'fr', 'fuel', 'charge_f')})
    if m == 'check':
        g, sw, sn, cn, q, C = goal(L()); print('goal %.4f star %d/%d' % (g, sw, sn), cn)
        print('puzzle', Ch.puzzle_check(L())[0], 'drift', C2.drift_eval(FIN))
        inv = lambda x: dict(x, planets=[dict(x['planets'][0], item='gravity_invert')] + x['planets'][1:])
        R = K.rows(); o0 = K.run(inv(K.old_lay()), R, maxf=4000); o1 = K.run(inv(L()), R, maxf=4000)
        print('item table: new WIN', int(((o1['res'] == 1) & (o0['res'] != 1)).sum()), 'new endless', int(((o1['res'] == 0) & (o0['res'] != 0)).sum()))
    if m == 'fuel':  # 입력 없는 진입: 정거장 몇 개를 먹는지, Goal 연료
        R, r0, w, C = K.entries(); C = C[np.random.default_rng(0).choice(len(C), 300, replace=False)]
        o = K.run(L(), C, maxf=4000, trace=True); tr = np.stack(o['tr'])  # (F, 5, n)
        hits = np.array([np.hypot(tr[:, 0, :] - x, tr[:, 1, :] - y).min(0) < 38 for (x, y) in CH6])
        print('station hit rate (300 entries)', hits.mean(1).round(3), K.cnt(o), 'fuel at end pct', np.percentile(o['fuel'], [0, 50, 100]))
    if m == 'drop':
        base = L(); print('base', '%.4f' % goal(base)[0])
        for i in range(4):
            c = dict(FIN, rails=[r for k, r in enumerate(FIN['rails']) if k != i]); print('drop rail', i + 1, '%.4f' % goal(L(c))[0])
        c = dict(FIN, pl=[]); print('drop bend planet', '%.4f' % goal(L(c))[0])
        R, r0, w, C = K.entries()
        for nm, c in (('ch6', FIN), ('no ch', dict(FIN, ch=[])), ('old ch3', F.FIN)):
            l = L(c); ex = K.run(l, C, maxf=4000)['exit_f']; f0 = K.run(l, C, maxf=4000)
            o = K.S.run(l, C[:, 1], C[:, 2], A3=ex, B3=ex + 12, shift=C[:, 0], maxf=4000)
            print(nm, 'escape push exit+0 N12 (MAP_OUT = escaped)', K.cnt(o))
    if m == 'sol':
        for nm, T in K.SOL:
            o = K.run(L(), np.array([T]), maxf=4000); print(nm, K.NAMES.get(int(o['res'][0])), int(o['fr'][0]), bool(o['got'][0]), 'fuel %.2f' % o['fuel'][0], 'charge_f', int(o['charge_f'][0]))
    if m == 'harness':  # 엔진 하네스 JSON: 입력 없는 진입 n줄 + 굽이에서 밀기 8줄(연료는 길 위 정거장이 채움)
        import json
        l = L(); g, sw, sn, cn, q, C = goal(l)
        idx = np.random.default_rng(0).choice(len(C), int(sys.argv[3]), replace=False)
        out = [dict(L=int(C[i][0]), thrust=[int(C[i][0] + C[i][1]), int(C[i][0] + C[i][2])], res=K.NAMES.get(int(q['res'][i])), fr=int(q['fr'][i]), star=bool(q['got'][i])) for i in sorted(idx)]
        ex = K.run(l, C, maxf=4000)['exit_f']
        for i, (a, n) in zip(idx[:8], ((0, 12), (12, 12), (24, 18), (-8, 30), (40, 30), (60, 6), (100, 30), (16, 3))):
            o = K.S.run(l, C[i:i+1, 1], C[i:i+1, 2], A3=ex[i:i+1] + a, B3=ex[i:i+1] + a + n, shift=C[i:i+1, 0], maxf=4000)
            out.append(dict(L=int(C[i][0]), thrust=[int(C[i][0] + C[i][1]), int(C[i][0] + C[i][2]), int(C[i][0] + ex[i] + a), int(C[i][0] + ex[i] + a + n)],
                            res=K.NAMES.get(int(o['res'][0])), fr=int(o['fr'][0]), star=bool(o['got'][0]), esc=[a, n]))
        json.dump(out, open(sys.argv[2], 'w')); print(len(out), {k: sum(1 for x in out if x['res'] == k) for k in ('WIN', 'PLANET', 'MAP_OUT')})

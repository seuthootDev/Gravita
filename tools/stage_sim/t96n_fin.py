# T96n 최종 배치 FIN: 이웃·해법·탈출·하네스. 사용: python t96n_fin.py nb | sol | harness <out.json> <n>
import sys, numpy as np, t96n as K, t96n_r2 as R2, t96n_chk as Ch
FIN = dict(E=(1803, 252), P=(1917, 166), fan=214.0, Sn=(1531, 496), X2=(1600, 100), c2=(1875, 315), arr=168.0)
def L(**kw):
    f = dict(FIN, **kw); return R2.build(f['E'], f['P'], f['fan'], f['Sn'], f['X2'], f['c2'], f['arr'])
def drift_bad(l):
    q = K.run(l, K.drift_rows(), maxf=4000); return int(((q['res'] == 1) | (q['res'] == 0)).sum())
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'nb':
        for nm, kw in (('fin', {}), ('E x-10', dict(E=(1783, 252))), ('E x+10', dict(E=(1803, 252))), ('E y-10', dict(E=(1793, 242))), ('E y+10', dict(E=(1793, 262))),
                       ('P y+10', dict(P=(1917, 176))), ('P x-10', dict(P=(1907, 166))), ('fan-5', dict(fan=209.0)), ('fan+5', dict(fan=219.0)),
                       ('Sun x+10', dict(Sn=(1541, 496))), ('Sun y-10', dict(Sn=(1531, 486))), ('c2 y-10', dict(c2=(1875, 305))), ('c2 x-10', dict(c2=(1865, 315)))):
            l = L(**kw); g, sw, sn, c, *_ = Ch.goal_rate(l); print(nm, 'goal %.4f star %d/%d' % (g, sw, sn), 'driftbad', drift_bad(l), flush=True)
    if m == 'sol':
        l = L(); print('G', l['G'])
        for nm, T in (('base', (0, 24, 154, 176)), ('star', (0, 24, 138, 162)), ('idle', (0, 0, 0, 0))):
            o = K.run(l, np.array([T]), maxf=4000); print(nm, K.NAMES.get(int(o['res'][0])), int(o['fr'][0]), bool(o['got'][0]), 'fuel %.2f' % o['fuel'][0])
        g, sw, sn, c, q, C, r0, w = Ch.goal_rate(l); win = q['res'] == 1; fr0 = r0['fr'][w]
        print('finale frames', np.percentile(q['fr'][win] - fr0[win], [0, 50, 100]), 'sprite frames', np.percentile(q['sprite_f'][win], [0, 50, 100]))
        for d in (0, 30, 60, 90, 120):
            o = K.run(l, C, maxf=4000, A3=fr0 + d, B3=fr0 + d + 200); print('burn at +%d' % d, Ch.cnt(o))
    if m == 'harness':
        import json
        l = L(); g, sw, sn, c, q, C, r0, w = Ch.goal_rate(l)
        idx = np.random.default_rng(0).choice(len(C), int(sys.argv[3]), replace=False)
        out = [dict(thrust=[int(v) for v in (C[i] if C[i][3] > 0 else C[i][:2])], res=K.NAMES.get(int(q['res'][i])), fr=int(q['fr'][i]), star=bool(q['got'][i])) for i in sorted(idx)]
        json.dump(out, open(sys.argv[2], 'w')); print(len(out), {k: sum(1 for x in out if x['res'] == k) for k in ('WIN', 'PLANET', 'MAP_OUT', 'HEAT', 'CORONA')})

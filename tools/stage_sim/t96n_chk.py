# T96n 후보 평가: 입력 없이 Goal 비율(진입 전부) + 퍼즐 그대로(옛 표 새 WIN·새 끝없음) + 해법.
#  사용: python t96n_chk.py "Ex,Ey:Px,Py:fan:Sx,Sy:Gx,Gy[:W,H]" [puzzle|sol|harness out n]
import sys, numpy as np, t96n as K, t96n_s as T
def parse(s):
    p = s.split(':'); E = tuple(map(float, p[0].split(','))); P = tuple(map(float, p[1].split(','))); fan = float(p[2])
    Sn = tuple(map(float, p[3].split(','))); G = tuple(map(float, p[4].split(','))); W, H = (map(int, p[5].split(','))) if len(p) > 5 else (2000, 648)
    return T.lay(E, P, fan, Sn, G, W, H)
def cnt(r): return {K.NAMES.get(int(k), int(k)): int(v) for k, v in zip(*np.unique(r['res'], return_counts=True))}
def goal_rate(l):
    R, r0, w, C = K.entries(); q = K.run(l, C, maxf=4000); win = q['res'] == 1; star = r0['got'][w].astype(bool)
    return win.mean(), (win & star).sum(), star.sum(), cnt(q), q, C, r0, w
def puzzle_check(l):
    R, r0 = K.old_sets(); r = K.run(l, R, maxf=4000)
    nw = (r['res'] == 1) & (r0['res'] != 1); ne = (r['res'] == 0) & (r0['res'] != 0); lost = (r0['res'] == 1) & (r['res'] != 1)
    return dict(new_win=int(nw.sum()), new_endless=int(ne.sum()), old_win_not_goal=int(lost.sum()))
if __name__ == '__main__':
    l = parse(sys.argv[1]); mode = sys.argv[2] if len(sys.argv) > 2 else ''
    g, sw, sn, c, q, C, r0, w = goal_rate(l); win = q['res'] == 1
    print('goal %.4f (%d/%d) star %d/%d' % (g, win.sum(), len(win), sw, sn), c, 'finale frames', np.percentile(q['fr'][win] - r0['fr'][w][win], [0, 50, 100]) if win.any() else '-')
    if mode in ('puzzle', 'all'): print('puzzle', puzzle_check(l))
    if mode in ('sol', 'all'):
        for nm, Tt in (('base', (0, 24, 154, 176)), ('star', (0, 24, 138, 162)), ('idle', (0, 0, 0, 0))):
            o = K.run(l, np.array([Tt]), maxf=4000); print(nm, K.NAMES.get(int(o['res'][0])), int(o['fr'][0]), bool(o['got'][0]), 'fuel %.2f' % o['fuel'][0])
        fr0 = r0['fr'][w]
        for d in (0, 20, 40, 60, 90):
            o = K.run(l, C, maxf=4000, A3=fr0 + d, B3=fr0 + d + 200); print('burn at +%d' % d, cnt(o))
    if mode == 'harness':
        import json
        idx = np.random.default_rng(0).choice(len(C), int(sys.argv[4]), replace=False)
        out = [dict(thrust=[int(v) for v in (C[i] if C[i][3] > 0 else C[i][:2])], res=K.NAMES.get(int(q['res'][i])), fr=int(q['fr'][i]), star=bool(q['got'][i])) for i in sorted(idx)]
        json.dump(out, open(sys.argv[3], 'w')); print(len(out), {k: sum(1 for x in out if x['res'] == k) for k in ('WIN', 'PLANET', 'MAP_OUT', 'HEAT')})

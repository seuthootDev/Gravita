# T96o 후보 평가: 입력 없이 Goal 비율 + 퍼즐 그대로(옛 표 새 WIN·새 끝없음) + 굽이 탈출 창.
#  사용: python t96o_chk.py [goal|puzzle|esc|all]
import sys, numpy as np, t96o as K, t96o_b as B
R1 = [(1230,690),(1240,610),(1300,560),(1380,580),(1440,620),(1500,620)]
R2 = [(1620,620),(1690,620),(1740,570),(1740,490),(1690,440),(1620,420),(1560,420)]
R3 = [(1420,420),(1350,420),(1300,370),(1310,290),(1370,250),(1450,250)]
R4 = [(1590,250),(1660,250),(1710,215),(1760,215),(1800,230),(1840,230)]
R5 = [(1880,492),(1960,560),(2060,600),(2150,600)]
CFG = dict(X1=(1230,690), rails=[R1,R2,R3,R4], ch=[(1560,620),(1490,420),(1520,250)], pl=[((1840,320),0)], G=(1880,492), vmax=200.0)
def goal_rate(l):
    R, r0, w, C = K.entries(); q = K.run(l, C, maxf=4000); win = q['res'] == 1; star = r0['got'][w].astype(bool)
    return win.mean(), int((win & star).sum()), int(star.sum()), K.cnt(q), q, C, r0, w
def puzzle_check(l):
    R, r0 = K.old_sets(); r = K.run(l, R, maxf=4000)
    nw = (r['res'] == 1) & (r0['res'] != 1); ne = (r['res'] == 0) & (r0['res'] != 0)
    return dict(new_win=int(nw.sum()), new_endless=int(ne.sum())), r
if __name__ == '__main__':
    m = sys.argv[1] if len(sys.argv) > 1 else 'all'; l = B.lay(CFG)
    if m in ('goal', 'all'):
        g, sw, sn, c, q, C, r0, w = goal_rate(l); fr = q['fr'][q['res'] == 1] - r0['fr'][w][q['res'] == 1]
        print('goal %.4f star %d/%d' % (g, sw, sn), c, 'finale frames', np.percentile(fr, [0, 50, 100]) if len(fr) else '-')
    if m in ('puzzle', 'all'):
        p, r = puzzle_check(l); print('puzzle', p)
    if m in ('esc', 'all'):
        R, r0, w, C = K.entries(); q = K.run(l, C[:3], maxf=4000, trace=True)
        print([ (K.NAMES[int(a)], int(b)) for a, b in zip(q['res'], q['fr'])], 'R4 exit', q['exit_f'][:3])

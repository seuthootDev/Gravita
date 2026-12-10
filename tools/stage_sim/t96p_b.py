# T96p 피날레 배치 + 평가. 맵 아래로 넓힘(1400×H) → 아래 띠에 일직선: 웜홀 출구 → 짧은 은하수 길(방향·자리 모음) → 바람 띠 3개(동쪽) + 정거장 → Goal.
#  사용: python t96p_b.py check [json cfg]   (cfg 키: H, X1, rail, belts[(cx,cy,len,wid)], ch[(x,y)], G, vmax)
import sys, json, numpy as np, t96p as K
CFG = dict(H=972, X1=(150, 790), rail=[(150, 790), (170, 840), (220, 868), (290, 870), (360, 870)],
           belts=[(510, 870, 260, 100), (810, 870, 260, 100), (1140, 870, 260, 100)], ch=[(975, 870)], G=(1320, 870), vmax=900.0)
def lay(c, L, item=False):
    l = K.old_lay(L, item='gravity_down' if item else None); l['wb'] = (0, 0, 1400, c['H']); l['G'] = tuple(c['G'])
    l['worm'] = [dict(p=K.OLDG, partner=1, off=(0, 0), r=26.0), dict(p=tuple(c['X1']), partner=0, off=(0, 0))]
    l['rail'] = l['rail'] + [dict(pts=[tuple(p) for p in c['rail']])]
    l['wind'] = l['wind'] + [dict(p=(b[0], b[1]), size=(b[2], b[3]), ang=b[4] if len(b) > 4 else 0.0) for b in c['belts']]
    l['charger'] = l['charger'] + [tuple(p) for p in c['ch']]
    l['fin'] = dict(p=K.OLDG, r=44.0, vmax=c.get('vmax', 900.0))
    return l
def goal_rate(c):
    E = K.entries(); o = K.run_rows(lambda L, it: lay(c, L, it), E)
    return E, o
def rows_of(T, it):
    """옛 표 줄을 같은 입력 프레임(옛 배치에서 잰 A2)으로: run_rows 행"""
    return np.array([(T['L'][i], int(it), T['P'][i][0], T['P'][i][1], T['A2'][i], T['A2'][i] + T['P'][i][2], 0, 0) for i in range(len(T['L']))], np.int64)
def same_input(c, T, it, maxf=4000):
    return K.run_rows(lambda L, it2: lay(c, L, it2), rows_of(T, it), maxf=maxf)
def puzzle(c):
    """옛 표(기본·약화 지름길)를 새 배치로 → 새 WIN·새 끝없음"""
    out = {}
    for key, it in (('old', False), ('item', True)):
        T = K.table(K.item_lay if it else K.old_lay, key); N = same_input(c, T, it)
        out[key] = dict(new_win=int(((N['res'] == 1) & (T['res'] != 1)).sum()), new_endless=int(((N['res'] == 0) & (T['res'] != 0)).sum()),
                        lost_win=int(((N['res'] != 1) & (T['res'] == 1)).sum()))
    return out
if __name__ == '__main__':
    c = json.loads(sys.argv[2]) if len(sys.argv) > 2 else CFG
    if sys.argv[1] == 'check':
        import time; t = time.time()
        E, o = goal_rate(c); win = o['res'] == 1
        for nm, m in (('base', E[:, 1] == 0), ('star', (E[:, 1] == 0) & (E[:, 7] == 1)), ('item', E[:, 1] == 1)):
            print(nm, 'goal %d/%d' % ((win & m).sum(), m.sum()), K.cnt(o['res'][m]))
        ff = (o['fr'] - E[:, 6])[win]; print('finale frames', np.percentile(ff, [0, 50, 100]) if len(ff) else '-', 'star kept', int((o['got'] & win & (E[:, 7] == 1)).sum()))
        print('puzzle', puzzle(c), '%.0fs' % (time.time() - t))
FIN = dict(H=972, X1=(150, 790), rail=[(150, 790), (220, 800), (600, 800), (900, 800), (975, 825), (1000, 865), (965, 898), (900, 900)],
           belts=[(770, 900, 240, 100, 180), (510, 900, 240, 100, 180), (255, 900, 190, 100, 180)], ch=[(365, 900)], G=(110, 900), vmax=900.0)
def sol(c):
    for nm, L, (a, b, a2, b2) in K.SOL:
        l = lay(c, L, nm == 'item'); o = K.S.run(l, [a], [b], A2=[a2], B2=[b2], maxf=4000)
        print(nm, K.NAMES.get(int(o['res'][0])), 'engine fr', int(o['fr'][0]) + L + 1, 'star', bool(o['got'][0]), 'fin_f', int(o['fin_f'][0]) + L, 'fuel %.2f' % o['fuel'][0])
if __name__ == '__main__' and sys.argv[1] == 'fin':
    E, o = goal_rate(FIN); win = o['res'] == 1; print('goal %d/%d' % (win.sum(), len(win)), 'star kept', int((o['got'] & (E[:, 7] == 1)).sum()), '/', int(E[:, 7].sum()))
    ff = (o['fr'] - E[:, 6]); print('finale frames', np.percentile(ff, [0, 50, 100]), 'entry fr', np.percentile(E[:, 6], [0, 50, 100]))
    print('puzzle', puzzle(FIN)); sol(FIN)

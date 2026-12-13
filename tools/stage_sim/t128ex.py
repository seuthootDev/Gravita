# T128e Stage 90 본 맵 2 전체 배치(피날레 포함) 표: python t128ex.py m2
import sys, numpy as np, sim33, t128e_lay as Y
from t128e import tab


def m2(**kw):
    F = int(round(Y.FUEL*60)); out = {}
    lay = Y.main2(0, **kw)
    t, idle, Ns = tab(lay, maxf=1500); out['win'] = int(t.sum()); out['idle'] = idle; out['hold'] = int(t[:, -1].sum()); out['tap'] = int(t[:, :F//3].sum())
    out['bh_down'] = int(tab(dict(lay, bh_item=['gravity_down']), maxf=1500)[0].sum())
    out['bh_up'] = int(tab(dict(lay, bh_item=['gravity_up']), maxf=1500)[0].sum())
    out['noel_boost'] = int(tab(Y.main2(-1, **kw), Nmax=int(F*1.5), maxf=1500, ship_items=('fuel_boost',))[0].sum())
    print(out)
    As = np.arange(0, 151, 3)
    for ai in range(0, len(As), 4):
        ns = Ns[t[ai]]
        if len(ns): print('  A', As[ai], 'N', ns.min(), '-', ns.max(), len(ns))
    o = sim33.run(lay, [0], [0], maxf=1500); print('idle res', o['res'][0], 'fr', o['fr'][0])
    return t


if __name__ == '__main__':
    if sys.argv[1] == 'm2': m2()


AS = np.arange(0, 151, 10); N1S = np.arange(4, 41, 4); NRS = np.arange(1, 57)


def run_m1(L, As=AS, N1s=N1S, Nrs=NRS):
    AA, NN = [g.ravel() for g in np.meshgrid(As, N1s, indexing='ij')]
    AA = np.r_[0, AA]; NN = np.r_[0, NN]   # 0 = 방치(밀기 없음)
    o = sim33.run(Y.main1(room_on=False), L + AA, L + AA + NN, L=L, maxf=L+900)
    ok = o['res'] == 17; cf = o['core_f'].astype(int); fu = np.round(o['fuel']*60).astype(int)
    T = np.full((len(AA), len(Nrs)), -2); idx = np.where(ok)[0]
    if len(idx):
        k = len(Nrs)
        o2 = sim33.run(Y.main1(), np.repeat(L + AA[idx], k), np.repeat(L + AA[idx] + NN[idx], k),
                       A2=np.repeat(cf[idx], k), B2=np.repeat(cf[idx], k) + np.tile(Nrs, len(idx)), L=L, maxf=int(cf[idx].max()) + 900)
        T[idx] = np.where(o2['res'] == 16, o2['pt'], -1).reshape(len(idx), k)
        T[idx] = np.where(np.tile(Nrs, (len(idx), 1)) <= fu[idx, None] + 1, T[idx], -3)   # 남은 연료보다 긴 밀기 = 같은 결과(꾹) — 표에서 뺌
    return T, cf, ok, AA, NN


def m1(step=6, L0=0, L1=240):
    tot = 0; nl = 0
    for L in range(L0, L1, step):
        T, cf, ok, AA, NN = run_m1(L)
        a = (T == 0).any(1); nl += a.any(); tot += int(a.sum())
        widths = [(T[i] == 0).sum() for i in np.where(a)[0]]
        print('L%3d idle %s core %3d/%3d ans(A,N1) %3d  N-band %s' % (L, 'core->%d' % T[0].max() if ok[0] else 'nocore', ok.sum(), len(ok), a.sum(),
              ('%d-%d' % (min(widths), max(widths))) if widths else '-'), flush=True)
    print('L with answer', nl, 'combos', tot)


if __name__ == '__main__' and sys.argv[1] == 'm1': m1(*map(int, sys.argv[2:]))


def sol(L):
    T, cf, ok, AA, NN = run_m1(L)
    for i in np.where((T == 0).any(1))[0]:
        ns = NRS[T[i] == 0]
        print('A %3d N1 %2d core %d (E%%240 %3d) Nr %d-%d (%d)  other pts %s' % (AA[i], NN[i], cf[i], cf[i] % 240, ns.min(), ns.max(), len(ns),
              sorted(set(T[i][T[i] >= 0].tolist()))))
    print('idle: core' if ok[0] else 'idle: no core')
    o = sim33.run(Y.main1(), [0], [0], L=L, maxf=L+1500); print('idle res', o['res'][0], 'fr', o['fr'][0])


if __name__ == '__main__' and sys.argv[1] == 'sol': sol(int(sys.argv[2]))


def check():
    o = sim33.run(Y.main1(room_on=False), [210], [222], L=90, maxf=1200); cf = int(o['core_f'][0])
    o2 = sim33.run(Y.main1(), [210], [222], A2=[cf], B2=[cf+25], L=90, maxf=cf+900)
    print('tess: core', cf, 'res', o2['res'][0], 'pt', o2['pt'][0], 'pt_f', o2['pt_f'][0], 'fuel@core', round(o['fuel'][0]*60, 1))
    o3 = sim33.run(Y.main1(), [0], [0], L=90, maxf=1500); print('tess idle res', o3['res'][0], o3['fr'][0])
    lay = dict(Y.main2(0), star=(860.0, 88.0))
    for nm, L, A, B, kw in (('base', 60, 120, 146, {}), ('star', 60, 120, 152, {}), ('idle', 60, 0, 0, {})):
        o = sim33.run(lay, [A], [B], L=L, maxf=L+1600, **kw); print(nm, 'res', o['res'][0], 'fr', o['fr'][0], 'star', o['got'][0], 'used %.2f' % o['used'][0], 'fin_f', o['fin_f'][0])
    li = dict(lay, turret=[dict(Y.LASER, item='ability_off')])
    o = sim33.run(li, [90], [116], L=30, maxf=1700); print('item res', o['res'][0], 'fr', o['fr'][0])
    o = sim33.run(lay, [90], [116], L=30, maxf=1700); print('item w/o laser off res', o['res'][0], 'fr', o['fr'][0])
    for k in (1, 2):
        lk = Y.main2k(k)
        o = sim33.run(lk, [120, 120], [146, 152], L=60, maxf=1700); print('WRONG', k, o['res'], o['fr'])


if __name__ == '__main__' and sys.argv[1] == 'check': check()


def fin(step=3):
    F = 36; As = np.arange(0, 151, 3); Ns = np.arange(1, F+1)
    AA, NN = [g.ravel() for g in np.meshgrid(As, Ns, indexing='ij')]
    tot = dict(ent=0, goal=0, goal_noent=0, win_all=0, Lwin=0, nojet=0, nobh=0, off=0)
    for L in range(0, 90, step):
        lay = Y.main2(0); o = sim33.run(lay, L+AA, L+AA+NN, L=L, maxf=L+1700)
        ent = o['fin_f'] > 0; g = o['res'] == 1
        tot['ent'] += int(ent.sum()); tot['goal'] += int((g & ent).sum()); tot['goal_noent'] += int((g & ~ent).sum()); tot['win_all'] += int(g.sum()); tot['Lwin'] += int(g.any())
        for k, ly in (('nojet', dict(lay, planets=[p for p in lay['planets'] if p.get('ab') != 'blue'])), ('nobh', dict(lay, bh=lay['bh'][:1]))):
            o2 = sim33.run(ly, L+AA[ent], L+AA[ent]+NN[ent], L=L, maxf=L+1700); tot[k] += int((o2['res'] == 1).sum())
        lo = dict(lay, turret=[dict(Y.LASER, item='ability_off')]); tot['off'] += int((sim33.run(lo, L+AA, L+AA+NN, L=L, maxf=L+1700)['res'] == 1).sum())
    print(tot, 'goal/entered %.3f' % (tot['goal']/tot['ent']), 'nojet %.3f nobh %.3f' % (tot['nojet']/tot['ent'], tot['nobh']/tot['ent']), 'laser off x%.2f' % (tot['off']/tot['win_all']), 'L', tot['Lwin'], '/', 90//step)


if __name__ == '__main__' and sys.argv[1] == 'fin': fin()


def fin2(step=3):
    F = 36; As = np.arange(0, 151, 3); Ns = np.arange(1, F+1)
    AA, NN = [g.ravel() for g in np.meshgrid(As, Ns, indexing='ij')]
    pw = 0; pg = 0; extra = 0
    for L in range(0, 90, step):
        o1 = sim33.run(Y.main2(0, G=Y.E), L+AA, L+AA+NN, L=L, maxf=L+1200); p = o1['res'] == 1
        o2 = sim33.run(Y.main2(0), L+AA, L+AA+NN, L=L, maxf=L+1700); g = o2['res'] == 1
        pw += int(p.sum()); pg += int((p & g).sum()); extra += int((g & ~p).sum())
    print('puzzle WIN (gate r44)', pw, 'of them Goal', pg, '%.3f' % (pg/pw), 'Goal without puzzle WIN', extra)


if __name__ == '__main__' and sys.argv[1] == 'fin2': fin2()

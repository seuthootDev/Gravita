# T79 Stage 45 정밀 표. 배치 = env T79(json, G·star 포함). 계획 = L(위상 트릭) × N1(탑승 프레임부터 길 위 밀기) × N2(충전 다음 프레임부터).
#  사용: python t79c.py [items|sol L N1 N2|row L]   env LS = L 간격(기본 2), N1S = N1 간격(기본 2)
import os, sys, json, numpy as np
from sim18 import run
from t79a import seg1

LAY = dict(seg1(fuel=float(os.environ.get('T79FUEL', 0.8))), planets=[dict(p=(1074, 135), cls=1, ab='frb', phase=0.0)], charger=[(900, 109)], G=(1164, 300))
LAY['rail'] = [dict(pts=[(513, 482), (603, 422), (631, 231), (729, 181)])]
LAY['planets'].append(dict(p=(760, 420), cls=1))  # 막이 행성: 길이 넘어가는 산(길 안 타면 충돌, t79b)
if os.environ.get('T79'): LAY = json.loads(os.environ['T79'])
BF = 111; KMIN = int(os.environ.get('KMIN', 3))


def lay_at(lay, L, item=None, witem=None, bitem=None):
    P = dict(lay['planets'][0], phase=lay['planets'][0].get('phase', 0.0) + L/60.0, **({'item': item} if item else {}))
    l2 = dict(lay, planets=[P] + [dict(q, **({'item': bitem} if bitem else {})) for q in lay['planets'][1:]])
    if witem: l2['wind'] = [dict(lay['wind'][0], item=witem)]
    return l2


def go(l2, n1, n2, maxf=1500, **kw):
    n1 = np.atleast_1d(n1); n2 = np.atleast_1d(n2); A = np.full(len(n1), BF)
    o1 = run(l2, A, BF + n1, L=0, maxf=maxf, **{k: v for k, v in kw.items() if k != 'charger_on'})  # 정거장 끔도 둘째 추진은 켠 판과 같은 프레임(엔진 리플레이와 같음)
    cf = o1['charge_f']; A2 = np.where(cf >= 0, cf + 1, 10**6)
    return run(l2, A, BF + n1, L=0, A2=A2, B2=A2 + n2, maxf=maxf, **kw)


def grid(lay):
    NF = int(round(lay['fuel']*60)); s = int(os.environ.get('N1S', 2))
    P = np.array([(a, b) for a in range(0, NF + 1, s) for b in range(0, int(os.environ.get("N2MAX", int(NF*0.3))) + 1)]); return P


def tab(lay, Ls, item=None, witem=None, bitem=None, **kw):
    P = grid(lay); W = np.zeros((len(Ls), len(P)), bool); S = W.copy(); U = np.zeros(W.shape); R = np.zeros(W.shape, int)
    for i, L in enumerate(Ls):
        o = go(lay_at(lay, L, item, witem, bitem), P[:, 0], P[:, 1], **kw)
        W[i] = o['res'] == 1; S[i] = W[i] & o['got']; U[i] = o['used']; R[i] = o['res']
    return W, S, P, U, R


def circ(ok, Ls, step):
    ok = list(ok); n = len(ok)
    if all(ok): return n*step, (Ls[0], Ls[-1])
    b = r = 0; bs = None
    for i in range(2*n):
        r = r + 1 if ok[i % n] else 0
        if r > b and r <= n: b = r; bs = (Ls[(i - r + 1) % n], Ls[i % n])
    return b*step, bs


def report(nm, W, S, P, Ls, step):
    idle = (P[:, 0] == 0) & (P[:, 1] == 0)
    g, gs = circ(W.sum(1) >= KMIN, Ls, step); sg, ss = circ(S.sum(1) >= 1, Ls, step)
    print(f'{nm}: WIN {int(W.sum())} L 창 {g} {gs} | 별 L 창 {sg} {ss} 별/WIN {S.sum()/max(1, W.sum()):.2f} | 방치 WIN {int(W[:, idle].sum())} | N2=0 WIN {int(W[:, P[:, 1] == 0].sum())}')
    return gs


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else ''
    if arg == 'sol':
        L, n1, n2 = map(int, sys.argv[2:5])
        for nm, l2, kw in (('켬', lay_at(LAY, L), {}), ('돌풍 끔', lay_at(LAY, L, 'ability_off'), {}), ('띠 끔', lay_at(LAY, L, witem='ability_off'), {}),
                           ('정거장 끔', lay_at(LAY, L), dict(charger_on=False)), ('길 끔', lay_at(LAY, L), dict(rail_on=False)),
                           ('약화', lay_at(LAY, L, 'gravity_down'), {}), ('역중력', lay_at(LAY, L, 'gravity_invert'), {}), ('중력 끔', lay_at(LAY, L), dict(grav=False))):
            o = go(l2, n1, n2, **kw)
            print(nm, 'res', int(o['res'][0]), 'fr(+L)', int(o['fr'][0]) + L, 'used', round(float(o['used'][0]), 3), 'star', bool(o['got'][0]),
                  'board', int(o['board_f'][0]) + L, 'exit', int(o['exit_f'][0]) + L, 'charge', int(o['charge_f'][0]) + L, 'frb_f', int(o['frb_f'][0]) + L, 'peak', round(float(o['peak'][0])))
        sys.exit()
    LS = int(os.environ.get('LS', 2)); Ls = np.arange(0, 180, LS)
    W, S, P, U, R = tab(LAY, Ls)
    if arg == 'row':
        i = list(Ls).index(int(sys.argv[2]))
        for b in range(P[:, 1].max() + 1):
            m = P[:, 1] == b; print(f'N2 {b:2d} ' + ''.join('S' if s else ('W' if w else '.') for w, s in zip(W[i, m], S[i, m])))
        sys.exit()
    gs = report('기본', W, S, P, Ls, LS)
    for i in range(0, len(Ls), max(1, len(Ls)//30)):
        w = np.where(W[i])[0]
        if len(w): print(f'  L {Ls[i]}: WIN {len(w)} N1 {P[w, 0].min()}~{P[w, 0].max()} N2 {P[w, 1].min()}~{P[w, 1].max()} 사용 {U[i, w].min():.2f}~{U[i, w].max():.2f} 별 {int(S[i].sum())}')
    print('방치 실패:', {int(k): int(v) for k, v in zip(*np.unique(R[:, 0], return_counts=True))})
    L2 = Ls[::3]
    for nm, a, kw in (('돌풍 끔', dict(item='ability_off'), {}), ('띠 끔', dict(witem='ability_off'), {}), ('정거장 끔', {}, dict(charger_on=False)),
                      ('길 끔', {}, dict(rail_on=False)), ('중력 끔', {}, dict(grav=False))):
        Wx, Sx, *_ = tab(LAY, L2, **a, **kw); report(nm, Wx, Sx, P, L2, LS*3)
    if arg == 'items':
        for nm, it, kw in [('강화', 'gravity_up', {}), ('약화', 'gravity_down', {}), ('제거', 'gravity_off', {}), ('역중력', 'gravity_invert', {}),
                           ('연료 1.5배', None, dict(ship_items=('fuel_boost',))), ('보호막', None, dict(ship_items=('shield',)))]:
            Wi, Si, *_ = tab(LAY, Ls, item=it, **kw); report('돌풍 행성 ' + nm, Wi, Si, P, Ls, LS)
            if it: Wi, Si, *_ = tab(LAY, Ls, bitem=it); report('막이 행성 ' + nm, Wi, Si, P, Ls, LS)
        from t79b import bypass
        for nm, a in (('없음', {}), ('막이 약화', dict(bitem='gravity_down')), ('막이 역중력', dict(bitem='gravity_invert')), ('막이 제거', dict(bitem='gravity_off'))):
            l2 = dict(LAY, planets=LAY['planets'][:1] + [dict(LAY['planets'][1], item=a['bitem'])]) if a else LAY
            print('우회(길 안 탐) WIN', nm, bypass(l2))

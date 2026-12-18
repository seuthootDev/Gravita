# INBOX 2026-12-17 13:45 조사(보고만): 테서랙트 칸에서 본 맵 1 준비 단계 아이템이 새 WIN을 만드는가. sim35.
# 아이템 7종(중력 강화·약화·제거·역중력·능력 무효 + 연료 증가·보호막) × 본 맵 1 대상(방 천체 제외, 주황 블랙홀 포함) 하나씩.
#  ① 건너뛰기 = 본 맵 1 격자(Goal 판정 켬, 방 없음)에서 코어 없이 Goal(WIN)
#  ② 틀린 포인트 WIN = 같은 아이템이 남은 채 본 맵 2(틀린 k) 격자 WIN (주황 블랙홀은 본 맵 2에 없음 → 효과 없음)
#  ③ 그 밖 = 본 맵 1 방치(밀기 없음)로 코어에 닿는 출발 L 수(아이템 없을 때보다 늘면 새 길)
# 사용: STEP=6 python tess_items.py 81 82 ...   → 표 줄 출력 + _tmp/tess_items_<N>.json
import sys, json, time, os, importlib, numpy as np
import sim35 as S

ST = {81: 't127a_lay', 82: 't127b_lay', 83: 't127c_lay', 84: 't127d_lay', 85: 't127e_lay', 86: 't128a_lay', 87: 't128b_lay',
      88: 't128c_lay', 89: 't128d_lay', 90: 't128e_lay', 94: 't132d_lay', 98: 't132h_lay', 104: 't137d_lay', 108: 't137h_lay', 114: 't142d_lay'}
ANS = {89: 0, 90: 0}
GRAV = ['gravity_up', 'gravity_down', 'gravity_off', 'gravity_invert']


def mod(n): return importlib.import_module(ST[n])


def m1(n, Y):
    try: l = Y.main1(room=False)
    except TypeError: l = Y.main1(room_on=False)
    l['G'] = Y.G; l['tess'] = dict(l['tess'], goal_on=True); return l


def m2(n, Y, k):
    if n == 85: return Y.main2w(k)
    if n == 90: return Y.main2k(k)
    return Y.main2(k)


def answer(n, Y): return ANS.get(n, getattr(Y, 'ANSWER', None))


def inside(l, p):
    x0, y0, x1, y1 = l['wb']; return x0 <= p[0] <= x1 and y0 <= p[1] <= y1


def targets(l):
    """본 맵 1 대상: (이름, 종류, 자리, [아이템])."""
    T = []
    for i, p in enumerate(l.get('planets', [])):
        if inside(l, p['p']): T.append(('planet%d%s' % (i, '/' + p['ab'] if p.get('ab') else ''), 'planets', p['p'], GRAV + (['ability_off'] if p.get('ab') else [])))
    for i, h in enumerate(l.get('bh', [])):
        if inside(l, h): T.append(('bh%d' % i, 'bh', h, GRAV))
    for h in l['tess']['hole']: T.append(('orange_hole', 'hole', h, GRAV))
    for key, nm, its in (('sun', 'sun', GRAV + ['ability_off']), ('pulsar', 'pulsar', GRAV + ['ability_off'])):
        for i, o in enumerate(l.get(key, [])):
            if inside(l, o['p']): T.append(('%s%d' % (nm, i), key, o['p'], its))
    for i, t in enumerate(l.get('turret', [])):
        if t.get('kind') != 'tanker' and inside(l, t['p']): T.append(('turret%d/%s' % (i, t.get('kind')), 'turret', t['p'], ['ability_off']))
    for key in ('clouds', 'wind', 'geo', 'storm'):
        for i, o in enumerate(l.get(key, [])):
            if 'p' in o and inside(l, o['p']): T.append(('%s%d' % (key, i), key, o['p'], ['ability_off']))
    return T


def armed(l, kind, pos, item):
    """lay 사본에 아이템을 건다. 대상이 없으면 None(주황 블랙홀이 본 맵 2에 없을 때 등)."""
    l = dict(l)
    if kind == 'hole':
        if not l.get('tess'): return None
        l['tess'] = dict(l['tess'], hole_item=item); return l
    if kind == 'bh':
        bh = list(l.get('bh', [])); its = list(l.get('bh_item', [])) + [None]*len(bh)
        hit = [i for i, h in enumerate(bh) if tuple(h) == tuple(pos)]
        if not hit: return None
        its[hit[0]] = item; l['bh_item'] = its[:len(bh)]; return l
    L = [dict(o) for o in l.get(kind, [])]
    hit = [i for i, o in enumerate(L) if o.get('p') is not None and tuple(o['p']) == tuple(pos)]
    if not hit: return None
    L[hit[0]]['item'] = item; l[kind] = L; return l


def grid1(l, step, ship=()):
    TF = int(round(l['fuel']*60*(1.5 if 'fuel_boost' in ship else 1.0)))
    Ls = np.arange(0, 300, step); As = np.arange(0, 151, step); Ns = np.arange(0, TF+1, 3)
    AA, NN = [g.ravel() for g in np.meshgrid(As, Ns, indexing='ij')]
    win = 0; idle = 0; rep = None
    for L in Ls:
        o = S.run(l, L+AA, L+AA+NN, L=int(L), maxf=int(L)+1300, ship_items=ship)
        r = o['res']; w = np.flatnonzero(r == 1); win += len(w)
        if rep is None and len(w): rep = [int(L), int(AA[w[0]]), int(NN[w[0]])]
        idle += int(r[0] == 17)  # AA[0]=0, NN[0]=0 → 방치
    return win, idle, rep, len(Ls)*len(AA)


def grid2(l, step, ship=()):
    F = int(round(l['fuel']*60*(1.5 if 'fuel_boost' in ship else 1.0)))
    Ls = np.arange(0, 300, step); As = np.arange(0, 151, step); Ns = np.arange(0, F+1, 2)
    AA, NN = [g.ravel() for g in np.meshgrid(As, Ns, indexing='ij')]
    win = 0; rep = None
    for L in Ls:
        o = S.run(l, L+AA, L+AA+NN, L=int(L), maxf=int(L)+1600, ship_items=ship)
        w = np.flatnonzero(o['res'] == 1); win += len(w)
        if rep is None and len(w): rep = [int(L), int(AA[w[0]]), int(NN[w[0]])]
    return win, rep


def main(n, step=6):
    Y = mod(n); l1 = m1(n, Y); ans = answer(n, Y); t0 = time.time()
    wrong = [k for k in range(3) if k != ans]; L2 = {k: m2(n, Y, k) for k in wrong}
    rows = []
    b1 = grid1(l1, step); b2 = {k: grid2(L2[k], step) for k in wrong}
    rows.append(dict(item='(없음)', target='-', skip=b1[0], skip_rep=b1[2], idle=b1[1], wrong={k: b2[k][0] for k in wrong},
                     wrong_rep={k: b2[k][1] for k in wrong}, n1=b1[3]))
    print('%d base skip %d idle %d/%d wrong %s  %.0fs' % (n, b1[0], b1[1], 300//step, {k: b2[k][0] for k in wrong}, time.time()-t0), flush=True)
    cfg = [(nm, kd, pos, it, ()) for nm, kd, pos, its in targets(l1) for it in its] + [('ship', None, None, s, (s,)) for s in ('fuel_boost', 'shield')]
    for nm, kd, pos, it, ship in cfg:
        la = l1 if kd is None else armed(l1, kd, pos, it)
        g1 = grid1(la, step, ship); wr = {}; wrep = {}
        for k in wrong:
            l2 = L2[k] if kd is None else armed(L2[k], kd, pos, it)
            if l2 is None: wr[k] = None; continue
            wr[k], wrep[k] = grid2(l2, step, ship)
        rows.append(dict(item=it, target=nm, skip=g1[0], skip_rep=g1[2], idle=g1[1], wrong=wr, wrong_rep=wrep, n1=g1[3]))
        print('%d %-14s %-22s skip %5d idle %2d wrong %s  %.0fs' % (n, it, nm, g1[0], g1[1], wr, time.time()-t0), flush=True)
    os.makedirs('../../_tmp', exist_ok=True)
    json.dump(dict(stage=n, answer=ans, step=step, rows=rows), open('../../_tmp/tess_items_%d.json' % n, 'w'), indent=1, default=str)


if __name__ == '__main__':
    st = int(os.environ.get('STEP', 6))
    for a in sys.argv[1:]: main(int(a), st)

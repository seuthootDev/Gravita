# T158a 넷째 바퀴: lead4[0] 본 맵(층 탱크 0.75/1.05/0.87) + 방 A·B(t158b_room_461 [0]·[9], F=16) -> sim43 D.
# 층 1·2 = 본 맵 밀기 하나 + 방 밀기 하나(같은 탱크, A2/B2). 확인: 이중 리플레이, 9조합(층 3 격자), 틀린 a로 층 2 문 B 0.
# python t158a_dbl.py [save] -> t158a_D.json (씬 생성기 입력)
import sys, json, copy, numpy as np, sim42, sim43, t158a_g as g, t158b_room as R
o, l, _ = json.load(open('t158a_lead5.json'))[0]; l = copy.deepcopy(l)  # 2026-12-31 lead5 = 세 층 출발 창을 함께 넓힘(펄서·혜성·블랙홀·Goal 자리, 층 1 연료 0.85)
RM = json.load(open('t158b_room_461.json')); rA, rB = RM[0], RM[9]; FR = 16; OA = (4000., 0.); OB = (4000., 2000.)
SOL = [(40, 20, 28), (42, 101, 34), (48, 110, 35)]  # 층별 기본 해법 (L, A, N) — A는 출발 뒤 프레임(_t158a_chk·_t158a_bands)
wi, wo = l['WA']; pb = l['WB_']['p']
EA = [dict(worm=[dict(p=tuple(wi), partner=1, off=(0., 0.)), dict(p=tuple(wo), partner=-1, exit=True, off=(0., 0.))]),
      dict(refl=[dict(p=(wi[0], wi[1] - 70.), ang=0.0, len=110.0)]),  # 틀린 자리 = _t158a_wrong.py 훑기(층 2 문 B 0 · 층 3 Goal 0)
      dict(planets=[dict(p=tuple(wi), cls=1, ab='mag', spin=-1)])]
EB = [dict(wind=[dict(l['WB_'])]),
      dict(worm=[dict(p=tuple(pb), partner=1, off=(0., 0.)), dict(p=(1450., 800.), partner=-1, exit=True, off=(0., 0.))]),
      dict(planets=[dict(p=tuple(pb), cls=1, ab='mag', spin=-1)])]
def gl(o_, p): return (o_[0] + p[0], o_[1] + p[1])
def room(o_, r): return dict(p=o_, size=(1152, 648), entry=tuple(r['cfg']['entry']), vel=tuple(r['cfg']['vel']))
base = g.full(l, 1); base.pop('tess', None); base.pop('fuel', None)
base['planets'] = base['planets'] + [dict(p=gl(OA, rA['cfg']['pc']), cls=rA['cfg']['pcls']), dict(p=gl(OB, rB['cfg']['pc']), cls=rB['cfg']['pcls'])]
D = dict(base=base, holeA=tuple(l['HA']), roomA=room(OA, rA), pointsA=[gl(OA, p) for p in rA['P']], elemsA=EA,
         holeB=tuple(l['HB']), roomB=room(OB, rB), pointsB=[gl(OB, p) for p in rB['P']], elemsB=EB, fuel1=l['fu'][0], fuel2=l['fu'][1], fuel3=l['fu'][2])
def center(r):  # 방 답 칸 중 경계에서 가장 먼 (d, A, N)
    As, Ns, xs, ys, al = R.runs(r['cfg'], FR, base['vmax']); k = R.judge(r['cfg'], As, Ns, xs, ys, al, r['P'])[1:].reshape(len(As), len(Ns)); m = k == 0
    best = None
    for i, j in zip(*np.where(m)):
        d = 0
        while all(0 <= i+di < m.shape[0] and 0 <= j+dj < m.shape[1] and m[i+di, j+dj] for di in range(-d-1, d+2) for dj in range(-d-1, d+2)): d += 1
        if best is None or d > best[0] or (d == best[0] and Ns[j] < best[2]): best = (d, int(As[i]), int(Ns[j]))
    return best
def lay_sol(L, A, N): return L, [L + A], [L + A + N]
def layer(lay, L, A, N, rc=None, maxf=3000):  # 본 맵 밀기 + (방 밀기: 방 들어간 프레임을 먼저 재고 그 뒤 A2)
    _, a, b = lay_sol(L, A, N); q = sim42.run(lay, a, b, L=L, maxf=maxf); cf = int(q['core_f'][0])
    if rc is None or cf < 0: return q, cf
    q = sim42.run(lay, a, b, L=L, A2=[cf + rc[1]], B2=[cf + rc[1] + rc[2]], maxf=maxf); return q, cf
if __name__ == '__main__':
    cA, cB = center(rA), center(rB); print('room A center', cA, 'room B center', cB)
    m1 = sim43.main1(D); q1, cf1 = layer(m1, *SOL[0], cA); print('L1', SOL[0], 'res', int(q1['res'][0]), 'pt', int(q1['pt'][0]), 'core_f', cf1, 'fuel left', round(float(q1['fuel'][0]), 3), '/', D['fuel1'])
    m2 = sim43.main2(D, 0); q2, cf2 = layer(m2, *SOL[1], cB); print('L2', SOL[1], 'res', int(q2['res'][0]), 'pt', int(q2['pt'][0]), 'core_f', cf2, 'fuel left', round(float(q2['fuel'][0]), 3), '/', D['fuel2'])
    m3 = sim43.main3(D, 0, 0); L, A, N = SOL[2]; q3 = sim42.run(m3, [L + A], [L + A + N], L=L, maxf=3000); print('L3', SOL[2], 'res', int(q3['res'][0]), 'fr', int(q3['fr'][0]), 'fuel left', round(float(q3['fuel'][0]), 3), '/', D['fuel3'])
    # 9조합: 층 3 격자(L 0..236 x A x N) 이긴 수
    Ls, As, Ns = np.arange(0, 240, 4), np.arange(0, 216, 6), np.arange(3, int(D['fuel3']*60) + 1, 4); LL, AA, NN = [x.ravel() for x in np.meshgrid(Ls, As, Ns, indexing='ij')]
    import t158a_fast as F
    for a in range(3):
        print('combo a%d' % a, [int((F.run(sim43.main3(D, a, b), LL, AA, NN, maxf=900)['res'] == 1).sum()) for b in range(3)], flush=True)
    # 틀린 a: 층 2가 문 B(블랙홀 B, 코드 17)에 닿는가 — 방 없이 본 맵만
    for a in (1, 2):
        lay = g.full(dict(l), 2, elA=EA[a]); print('layer2 wrong a%d HB hits' % a, int((F.run(lay, LL, AA, NN, maxf=900)['res'] == 17).sum()))
    if 'save' in sys.argv:
        json.dump(dict(D=D, sol=SOL, cA=cA, cB=cB, cf=[cf1, cf2]), open('t158a_D.json', 'w'), default=float); print('saved')

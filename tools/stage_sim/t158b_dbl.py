# T158b 넷째 바퀴: lead3[0] 본 맵 + 방 A·B(t158b_room) -> sim43 D, 층 1·2 출발 L 고르기, 방 밀기, 이중 리플레이 확인, 9조합.
# python t158b_dbl.py [save]  -> t158b_D.json (씬 생성기 입력)
import sys, json, copy, numpy as np, sim42, sim43, t158b_g as g, t158b_room as R
o, l, _ = json.load(open('t158b_lead3.json'))[0]
RA_ = json.load(open('t158b_room_2.json')); rA, rB = RA_[0], RA_[3]
F12 = 18; OA = (4000., 0.); OB = (4000., 2000.)
pa = l['EA']['planets'][0]['p']; pw = l['EB']['worm'][0]['p']
EA = [l['EA'], dict(refl=[dict(p=pa, ang=0.785398, len=110.0)]), dict(wind=[dict(p=pa, size=(150, 90), ang=90.0)])]
EB = [l['EB'], dict(refl=[dict(p=pw, ang=1.571, len=80.0)]), dict(wind=[dict(p=pw, size=(150, 90), ang=270.0)])]
def gl(o_, p): return (o_[0] + p[0], o_[1] + p[1])
def room(o_, r): return dict(p=o_, size=(1152, 648), entry=tuple(r['cfg']['entry']), vel=tuple(r['cfg']['vel']))
base = g.full(dict(l, fu=[0, 0, l['fu'][2]]), 1); base.pop('tess', None); base.pop('fuel', None)
base['planets'] = base['planets'] + [dict(p=gl(OA, rA['cfg']['pc']), cls=rA['cfg']['pcls']), dict(p=gl(OB, rB['cfg']['pc']), cls=rB['cfg']['pcls'])]
base['G'] = l['G']
D = dict(base=base, holeA=tuple(l['HA']), roomA=room(OA, rA), pointsA=[gl(OA, p) for p in rA['P']], elemsA=EA,
         holeB=tuple(l['HB']), roomB=room(OB, rB), pointsB=[gl(OB, p) for p in rB['P']], elemsB=EB, fuel1=F12/60, fuel2=F12/60, fuel3=l['fu'][2])
def center(r):  # 방 답 칸 중 경계에서 가장 먼 (A, N)
    As, Ns, xs, ys, al = R.runs(r['cfg'], F12, base['vmax']); k = R.judge(r['cfg'], As, Ns, xs, ys, al, r['P'])[1:].reshape(len(As), len(Ns)); m = k == 0
    best = None
    for i, j in zip(*np.where(m)):
        d = 0
        while all(0 <= i+di < m.shape[0] and 0 <= j+dj < m.shape[1] and m[i+di, j+dj] for di in range(-d-1, d+2) for dj in range(-d-1, d+2)): d += 1
        if best is None or d > best[0]: best = (d, int(As[i]), int(Ns[j]))
    return best
def Lband(lay, tgt_pt, Ls=np.arange(0, 361)):  # 층 출발 L 훑기(방에서 밀기 없이 코어까지) -> 가장 넓은 연속 띠 가운데
    q = sim42.run(lay, np.zeros(len(Ls), int), np.zeros(len(Ls), int), L=0, maxf=1400, shift=None) if False else None
    w = np.array([int(sim42.run(lay, [0], [0], L=int(L), maxf=int(L) + 1400)['core_f'][0]) >= 0 for L in Ls])
    runs_ = []; s = None
    for i, x in enumerate(np.r_[w, False]):
        if x and s is None: s = i
        if not x and s is not None: runs_.append((i - s, s, i - 1)); s = None
    return w, sorted(runs_)[::-1]
if __name__ == '__main__':
    cA, cB = center(rA), center(rB); print('room A center', cA, 'room B center', cB)
    m1 = sim43.main1(D); w1, b1 = Lband(m1, 0); print('layer1 L wins', w1.mean().round(3), 'bands', b1[:3])
    L1 = (b1[0][1] + b1[0][2])//2
    q = sim42.run(m1, [0], [0], L=L1, maxf=L1 + 1400); cf1 = int(q['core_f'][0]); print('L1', L1, 'res', int(q['res'][0]), 'core_f', cf1, 'fr', int(q['fr'][0]))
    m2 = sim43.main2(D, 0); w2, b2 = Lband(m2, 0); print('layer2 L wins', w2.mean().round(3), 'bands', b2[:3], 'overlap', (w1 & w2).sum())
    L2 = (b2[0][1] + b2[0][2])//2
    q = sim42.run(m2, [0], [0], L=L2, maxf=L2 + 1400); cf2 = int(q['core_f'][0]); print('L2', L2, 'core_f', cf2)
    L1 = 219; q = sim42.run(m1, [0], [0], L=L1, maxf=L1 + 1400); cf1 = int(q['core_f'][0])
    s1 = (L1, [cf1 + cA[1]], [cf1 + cA[1] + cA[2]]); s2 = (L2, [cf2 + cB[1]], [cf2 + cB[1] + cB[2]]); s3 = (172, [232], [256])
    print('L1', L1, 'cf1', cf1, 'double', sim43.run_double(D, s1, s2, s3, maxf=3000))
    for a in range(3):
        print('combo a%d' % a, [int(sim42.run(sim43.main3(D, a, b), [232], [256], L=172, maxf=1400)['res'][0]) for b in range(3)])
    q = sim42.run(sim43.main3(D, 0, 0), [232], [256], L=172, maxf=1400); print('main3 res', int(q['res'][0]), 'fr', int(q['fr'][0]), 'fuel left', float(q['fuel'][0]))
    if 'save' in sys.argv: json.dump(dict(D=D, s1=s1, s2=s2, s3=s3, cA=cA, cB=cB), open('t158b_D.json', 'w')); print('saved')

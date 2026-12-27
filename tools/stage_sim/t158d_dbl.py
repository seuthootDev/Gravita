# T158d 다섯째 바퀴: t158d_l3_53.json[0] 본 맵(강화 TGF 뺌, INBOX 22:45 (C)) + 방 A·B(t158b_room_491 [0]·[3], F=14) -> sim43 D.
# 층 1 = 출발 L만 + 방 밀기 · 층 2 = 본 맵 밀기 하나 + 방 밀기 하나(같은 탱크) · 층 3 = L + 밀기. 확인: 이중 리플레이, 9조합(참고 — 22:45).
# python t158d_dbl.py [save] -> t158d_D.json (씬 생성기 입력)
import sys, json, copy, numpy as np, sim42, sim43, t158d_g as g, t158b_room as R, t158d_fast as F
l = json.load(open('t158d_l3_53.json'))[0]; l['fu'][0] = 0.3  # 층 1 탱크 = 방 A 밀기 몫(147과 같음)
RM = json.load(open('t158b_room_491.json')); rA, rB = RM[0], RM[3]; FR = 14; OA = (4000., 0.); OB = (4000., 2000.)
SOL = [(275, 0, 0), (300, 72, 6), (20, 265, int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 18)]  # 층별 기본 해법 (L, A, N) — t158d_sol3.py 띠
RP = l['EA']['refl'][0]; WB = l['EB']['wind'][0]  # 틀린 요소 = 세 층 기본 길·몸체에서 떨어진 빈자리(_t158d5_spots.py, 첫 스크린샷: 답 자리에 겹쳐 윤곽이 쌓임)
EA = [copy.deepcopy(l['EA']),
      dict(wind=[dict(p=(1280.0, 120.0), size=list(WB['size']), ang=round(float(np.degrees(RP['ang'])), 1), acc=120.0, strong=True)]),
      dict(planets=[dict(p=(120.0, 480.0), cls=0, ab='mag', spin=1)])]
EB = [copy.deepcopy(l['EB']),
      dict(refl=[dict(p=(1000.0, 280.0), ang=float(np.radians(WB['ang'])), len=130.0, boost=True)]),
      dict(planets=[dict(p=(240.0, 760.0), cls=0, ab='mag', spin=-1)])]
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
def layer(lay, L, A, N, rc=None, maxf=3000):
    a, b = [L + A], [L + A + N]; q = sim42.run(lay, a, b, L=L, maxf=maxf); cf = int(q['core_f'][0])
    if rc is None or cf < 0: return q, cf
    q = sim42.run(lay, a, b, L=L, A2=[cf + rc[1]], B2=[cf + rc[1] + rc[2]], maxf=maxf); return q, cf
if __name__ == '__main__':
    cA, cB = center(rA), center(rB); print('room A center', cA, 'room B center', cB, 'tanks', [round(f*60) for f in l['fu']])
    m1 = sim43.main1(D); q1, cf1 = layer(m1, *SOL[0], cA); print('L1', SOL[0], 'res', int(q1['res'][0]), 'pt', int(q1['pt'][0]), 'core_f', cf1, 'fuel left', round(float(q1['fuel'][0]), 3), '/', D['fuel1'])
    m2 = sim43.main2(D, 0); q2, cf2 = layer(m2, *SOL[1], cB); print('L2', SOL[1], 'res', int(q2['res'][0]), 'pt', int(q2['pt'][0]), 'core_f', cf2, 'fuel left', round(float(q2['fuel'][0]), 3), '/', D['fuel2'])
    m3 = sim43.main3(D, 0, 0); L, A, N = SOL[2]; q3 = sim42.run(m3, [L + A], [L + A + N], L=L, maxf=3000); print('L3', SOL[2], 'res', int(q3['res'][0]), 'fr', int(q3['fr'][0]), 'fuel left', round(float(q3['fuel'][0]), 3), '/', D['fuel3'])
    Ls, As, Ns = np.arange(0, 360, 4), np.arange(150, 300, 6), np.arange(3, int(D['fuel3']*60) + 1, 3); LL, AA, NN = [x.ravel() for x in np.meshgrid(Ls, As, Ns, indexing='ij')]
    for a in range(3):
        print('combo a%d (ref)' % a, [int((F.run(sim43.main3(D, a, b), LL, AA, NN, maxf=1100)['res'] == 1).sum()) for b in range(3)], flush=True)
    if 'save' in sys.argv:
        json.dump(dict(D=D, sol=SOL, cA=cA, cB=cB, cf=[cf1, cf2], l=l), open('t158d_D.json', 'w'), default=float); print('saved')

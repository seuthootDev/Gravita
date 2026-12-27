# T162b Stage 150 층 1 + 방 A 확인. 층 1 통과본 = t162b_l1_6.json[0] -> t162b_L1.json(층 1 + 방 A 틀, T162c·d 입력).
#  방 A = t158b_room_491[2](F=14, 149가 쓴 [0]·[3]과 다른 방), 포인트 0 = ● 초가속 반사판(답) · 1·2 = 틀린 둘(T162c가 층 2에서 고름).
#  층 1 탱크 = 방 A 밀기 몫 0.3초(147·149와 같음). 확인: 이긴 L 전부에서 방 A 가운데 밀기로 포인트 0.
# python t162b_l1.py [save]
import sys, json, warnings, numpy as np, sim44, t162b_g as G, t158b_room as R
warnings.simplefilter('ignore')
l = json.load(open('t162b_l1_6.json'))[0]; RM = json.load(open('t158b_room_491.json')); rA = RM[2]; FR = 14; OA = (4000., 0.)
def gl(o_, p): return (o_[0] + p[0], o_[1] + p[1])
def center(r, vmax):
    As, Ns, xs, ys, al = R.runs(r['cfg'], FR, vmax); k = R.judge(r['cfg'], As, Ns, xs, ys, al, r['P'])[1:].reshape(len(As), len(Ns)); m = k == 0
    best = None
    for i, j in zip(*np.where(m)):
        d = 0
        while all(0 <= i+di < m.shape[0] and 0 <= j+dj < m.shape[1] and m[i+di, j+dj] for di in range(-d-1, d+2) for dj in range(-d-1, d+2)): d += 1
        if best is None or d > best[0] or (d == best[0] and Ns[j] < best[2]): best = (d, int(As[i]), int(Ns[j]))
    return best
base = {k: v for k, v in l.items() if k not in ('HA', '_i')}
base['planets'] = base['planets'] + [dict(p=gl(OA, rA['cfg']['pc']), cls=rA['cfg']['pcls'])]
roomA = dict(p=OA, size=(1152, 648), entry=tuple(rA['cfg']['entry']), vel=tuple(rA['cfg']['vel'])); ptsA = [gl(OA, p) for p in rA['P']]
main1 = dict(base, fuel=0.3, tess=dict(hole=[tuple(l['HA'])], room=roomA, points=ptsA))
if __name__ == '__main__':
    c = center(rA, base['vmax']); print('room A center (d, A, N)', c)
    res, fr, _ = G.sweep(l, Ls=G.L1); win = np.nonzero(res == 17)[0]; pts = {}
    for L in win:
        q = sim44.run(main1, [0], [0], L=int(L), maxf=int(L) + 900); cf = int(q['core_f'][0])
        q = sim44.run(main1, [0], [0], L=int(L), A2=[cf + c[1]], B2=[cf + c[1] + c[2]], maxf=int(L) + 1500)
        k = (int(q['res'][0]), int(q['pt'][0])); pts[k] = pts.get(k, 0) + 1
    print('win L', len(win), 'room result (res, pt) counts', pts)
    L0 = int(win[len(win)//2]); q = sim44.run(main1, [0], [0], L=L0, maxf=L0 + 900); cf = int(q['core_f'][0])
    print('base sol L', L0, 'core_f', cf, 'room push', (cf + c[1], cf + c[1] + c[2]))
    if len(sys.argv) > 1 and sys.argv[1] == 'save':
        json.dump(dict(l1=l, roomA_idx=2, roomA=roomA, pointsA=ptsA, roomA_planet=base['planets'][-1], fuel1=0.3, sol1=[L0, c[1], c[2]], core_f=cf), open('t162b_L1.json', 'w'), indent=1)
        print('saved t162b_L1.json')

# T162c Stage 150 층 2 + 방 B 확인. 후보 = t162c_l2_<seed>.json[i](t162c_g.py) -> 정석 해법(L, A, N 모든 띠 >= 6f, ●에 튕김) + 방 B.
#  방 B = t158b_room_491[RB](F=14; 149 = [0]·[3], 층 1 = [2]) at OB, 층 2 탱크 = 밀기 N + 방 밀기 N(같은 탱크).
# python t162c_l2.py <json> <i> [RB] [save]  -> save: t162c_L2.json (T162d 입력: L1 + l2 + roomB·pointsB + sol2)
import sys, json, copy, numpy as np, warnings, sim44 as M, t162c_g as g, t162b_l1 as B1
warnings.simplefilter('ignore')
SRC = json.load(open('t162b_L1.json')); OB = (4000., 2000.); FR = 14; RM = json.load(open('t158b_room_491.json'))
def gl(o_, p): return (o_[0] + p[0], o_[1] + p[1])
def runs(l, Ls, As, Ns, ans=True):  # out[L, A, N] = res, bounces
    lay = g.lay2(l, ans=ans); AN = [(a, n) for a in As for n in Ns]; R = []; Bo = []
    for L in Ls:
        q = g.runL(lay, L, AN); R.append(q['res'].reshape(len(As), len(Ns))); Bo.append(q['bounces'].reshape(len(As), len(Ns)))
    return np.array(R), np.array(Bo)
def runlen(v, i):  # i를 품은 True 연속 길이(칸)
    if not v[i]: return 0
    a = i; b = i
    while a > 0 and v[a-1]: a -= 1
    while b < len(v) - 1 and v[b+1]: b += 1
    return b - a + 1
def solve(l):
    t = int(round(l['fu2']*60)); Ls = np.arange(0, 200, 2); As = np.arange(0, 240, 2); Ns = np.arange(3, t - FR + 1)
    R, Bo = runs(l, Ls, As, Ns); win = (R == 17) & (Bo > 0)
    best = None
    for i, j, k in zip(*np.nonzero(win)):
        bL = runlen(win[:, j, k], i)*2; bA = runlen(win[i, :, k], j)*2; bN = runlen(win[i, j, :], k)
        sc = min(bL, bA, bN)
        if best is None or sc > best[0] or (sc == best[0] and Ls[i] < best[1]): best = (sc, int(Ls[i]), int(As[j]), int(Ns[k]), bL, bA, bN)
    return best, float(win.any((1, 2)).mean()), int(win.sum())
if __name__ == '__main__':
    l = json.load(open(sys.argv[1]))[int(sys.argv[2])]; RB = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 4
    print('cand', {k: l[k] for k in ('age2', 'fu2', 'pull2', 'HB')}, l['EA'], l['_i'], flush=True)
    best, w, n = solve(l); print('sol (minband, L, A, N, bL, bA, bN)', best, 'win cells', n, flush=True)
    if not best: sys.exit()
    _, L, A, N = best[:4]
    rB = RM[RB]; c = B1.center(rB, SRC['l1']['vmax']); print('room B', RB, 'center (d, A, N)', c, 'tank', int(round(l['fu2']*60)), 'need', N + c[2], flush=True)
    roomB = dict(p=OB, size=(1152, 648), entry=tuple(rB['cfg']['entry']), vel=tuple(rB['cfg']['vel'])); ptsB = [gl(OB, p) for p in rB['P']]
    lay = g.lay2(l); lay['planets'] = lay['planets'] + [dict(p=gl(OB, rB['cfg']['pc']), cls=rB['cfg']['pcls'])]; lay['tess'] = dict(lay['tess'], room=roomB, points=ptsB)
    q = M.run(lay, [L + A], [L + A + N], L=L, maxf=L + 1500); cf = int(q['core_f'][0])
    q2 = M.run(lay, [L + A], [L + A + N], L=L, A2=[cf + c[1]], B2=[cf + c[1] + c[2]], maxf=L + 2000)
    print('layer2 sol res', int(q['res'][0]), 'core_f', cf, 'age at core', round(l['age2'] + cf/60, 2), 's', '| room res', int(q2['res'][0]), 'pt', int(q2['pt'][0]), 'fuel left', round(float(q2['fuel'][0]), 3), flush=True)
    if 'save' in sys.argv:
        json.dump(dict(SRC, l2=l, roomB_idx=RB, roomB=roomB, pointsB=ptsB, roomB_planet=lay['planets'][-1], fuel2=l['fu2'], sol2=[int(L), int(A), int(N), int(c[1]), int(c[2])], core_f2=cf, band2=[int(x) for x in best[4:]]),
                  open('t162c_L2.json', 'w'), indent=1); print('saved t162c_L2.json')

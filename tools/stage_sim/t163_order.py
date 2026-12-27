# INBOX 2026-12-27 15:22 이중 테서랙트 방 순서 자유: 층 1에 문 B도 열림(엔진). 150 층 1(t162c_L2.json l1, 밀기 없음, L 0~719)을
#  문 A만(옛 시뮬) vs 문 A+B(새 엔진)로 훑어 어느 문에 닿는지 센다. 문 B 첫 방 = 반대 순서의 층 1 창.
# python t163_order.py
import sys, json, os, numpy as np
os.environ.setdefault('NUMBA_NUM_THREADS', '12')
import t162b_g as G
d = json.load(open(os.path.join(G.DIR, 't162c_L2.json'))); l = d['l1']; HA = tuple(l['HA']); HB = tuple(d['l2']['HB'])
def sweep(holes):
    lay = G.lay_of(l, hole=False); lay['tess'] = dict(hole=holes, room=None, points=[]); out = []
    for L in G.L1:
        q = G.one(lay, L, True); r = int(q['res'][0]); door = '-'
        if r == 17:
            T = np.array([(a[0][0], a[1][0]) for a in q['tr']]); e = int(q['fr'][0]) - int(L); p = T[min(max(e, 0), len(T) - 1)]
            door = 'A' if G.dist(p, HA) < G.dist(p, HB) else 'B'
        out.append((r, door))
    return out
def base():
    a = sweep([HA]); ab = sweep([HA, HB])
    wa = np.array([x[0] == 17 for x in a]); wA = np.array([x == (17, 'A') for x in ab]); wB = np.array([x == (17, 'B') for x in ab])
    same = sum(1 for x, y in zip(a, ab) if x == y)
    print('A only: w', round(G.window(wa), 3), 'bands', G.bands(wa)[:4])
    print('A+B: doorA w', round(G.window(wA), 3), 'bands', G.bands(wA)[:4], '| doorB w', round(G.window(wB), 3), 'bands', G.bands(wB)[:4])
    print('same result', same, '/', len(a), '| sol1 L', d['sol1'][0], 'A only', a[d['sol1'][0]], 'A+B', ab[d['sol1'][0]])
# 밀기 훑기(층 1 연료 fuel1): L 0~719/3 × 밀기 시작 L+0~360/6 × 길이 1~fuel1·60/2. python t163_order.py push
def push():  # 문 판별: A+B 결과 17이 A만 결과(17, 같은 frame)와 같으면 문 A, 아니면 문 B
    import time; t0 = time.time(); Nmax = int(round(d['fuel1'] * 60)); nA = nB = n = 0; LB = []
    lab = G.lay_of(l, hole=False); lab['tess'] = dict(hole=[HA, HB], room=None, points=[]); lab['fuel'] = d['fuel1']
    la = G.lay_of(l, hole=False); la['tess'] = dict(hole=[HA], room=None, points=[]); la['fuel'] = d['fuel1']
    for L in range(0, 720, int(os.environ.get('LSTEP', 3))):
        As = []; Ns = []
        for a in range(L, L + 361, 6):
            for k in range(1, Nmax + 1, 2): As.append(a); Ns.append(a + k)  # B = 끝 frame
        qb = M_run(lab, As, Ns, L); qa = M_run(la, As, Ns, L)
        for i in range(len(As)):
            n += 1
            if int(qb['res'][i]) != 17: continue
            if int(qa['res'][i]) == 17 and int(qa['fr'][i]) == int(qb['fr'][i]): nA += 1
            else: nB += 1; LB.append(L)
    print('push runs', n, 'doorA', nA, round(nA / n, 4), 'doorB', nB, round(nB / n, 4), 'B L', sorted(set(LB))[:20], 'secs', round(time.time() - t0))
def M_run(lay, As, Ns, L):
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter('ignore'); return G.M.run(lay, As, Ns, L=int(L), maxf=int(L) + G.MF)
if len(sys.argv) > 1 and sys.argv[1] == 'push': push()
else: base()

# TG 구조 캡슐 자리 찾기(선택): python tg_cap.py <칸> <seed> <초>
#  ① 저장 해법(기본·별·아이템·88 본 맵 1)을 조작마다 ±8 흔든 길이 모두 캡슐에서 CLEAR px 밖 → 기존 판정·여유 폭 그대로.
#  ② 이기는 길 위(밀기 끝나기 전)에 캡슐을 놓고, 끄는 채(추진 ×0.75) WIN이 많고 띠(L·A·N 각각)가 가장 넓은 자리.
#  출력 = 자리·표류·구조 해법·띠. free = 구조 WIN 중 캡슐이 없어도 같은 입력이 WIN인 비율(낮을수록 밀기를 고쳐야 함).
import sys, json, time, numpy as np, sim40, tg_lay as T, t128c_lay as Y88
s, seed, secs = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time()
CLEAR = 25.0; TOP = 14 if len(sys.argv) < 5 else int(sys.argv[4]); D = np.arange(-8, 9); l0 = T.lay(s); TWO = s in (112, 121, 128)
# 탐색 범위: L, 밀기 1 시작(출발 뒤)·길이, 밀기 2 시작(1 끝 뒤)·길이
RNG = {88: ((60, 281, 10), (0, 90), (8, 54)), 96: ((0, 240, 10), (100, 230), (8, 83)), 103: ((0, 180, 8), (20, 170), (8, 37)),
       112: ((0, 180, 8), (10, 90), (6, 34), (0, 70), (4, 34)), 121: ((0, 240, 10), (0, 140), (8, 38), (60, 260), (4, 40)), 128: ((97, 125, 3), (55, 150), (4, 36), (1, 130), (3, 38))}[s]
def go(l, P, **kw):  # P (m,5) L A1 N1 G N2(길이·간격) → L마다 묶어
    P = np.asarray(P); L = P[:, 0]; A = L + P[:, 1]; B = A + P[:, 2]; A2 = B + P[:, 3]; B2 = A2 + P[:, 4]; o = {k: np.zeros(len(P), t) for k, t in (('res', int), ('resc', bool), ('tow_f', int), ('fr', int), ('got', bool), ('fuel', float))}
    for v in np.unique(L):
        m = L == v; q = sim40.run(l, A[m], B[m], L=int(v), maxf=int(v) + 1200, **(dict(A2=A2[m], B2=B2[m]) if TWO else {}))
        for k in o: o[k][m] = q[k]
    return o
def traces(l, c):  # 입력 하나 → 프레임별 자리(L부터)
    L, a, n, g, n2 = map(int, c); q = sim40.run(l, [L+a], [L+a+n], L=L, maxf=L+1200, trace=True, **(dict(A2=[L+a+n+g], B2=[L+a+n+g+n2]) if TWO else {}))
    return L, np.array([[t[0][0], t[1][0]] for t in q['tr']])
def cell(L, t): return [L, t[0]-L, t[1]-t[0]] + ([t[2]-t[1], t[3]-t[2]] if TWO else [0, 0])
keep = []
for nm, (L, t) in T.SOL[s].items():
    ly = T.itemlay(s) if nm == 'item' else l0; c = np.array(cell(L, t))
    for k in range(5 if TWO else 3):
        for d in D[::2]:
            p = c.copy(); p[k] += d
            if (p >= 0).all(): keep.append(traces(ly, p))
if s == 88:
    for d in D: keep.append(traces(dict(Y88.main1(), star=None), [Y88.TESS_L + d, 0, 0, 0, 0]))
K = np.vstack([np.c_[tr, L + np.arange(len(tr))] for L, tr in keep])
Ls = np.arange(*RNG[0]); per = 5000 if s == 128 else 700 if TWO else 400
P = np.vstack([np.c_[np.full(per, v), *[r.integers(a, b, per) for a, b in RNG[1:]], *([np.zeros(per, int)]*(0 if TWO else 2))] for v in Ls])
o0 = go(l0, P); W0 = o0['res'] == 1; wi = np.flatnonzero(W0); print('win0', int(W0.sum()), '/', len(P), 'sec', round(time.time()-t0, 1), flush=True)
wb = l0['wb']; solid = [(p['p'], (45, 65, 140)[p['cls']]) for p in l0.get('planets', [])] + [(h, 70) for h in l0.get('bh', [])] + [(h['p'], 110) for h in l0.get('smbh', [])] + \
    [(w['p'], 55) for w in l0.get('worm', [])] + [(x['p'], 50) for k in ('turret', 'refl', 'pulsar') for x in l0.get(k, [])] + [(c, 50) for c in l0.get('charger', [])] + [(q['p'], 230) for q in l0.get('sun', [])] + [(l0["G"], 65), (l0["star"], 45), (l0['ship'], 45)]
if s == 88: solid += [((227.8, 285.0), 72), (Y88.OH, 70), (Y88.REFL['p'], 60), (Y88.PS['p'], 60)]
trc = {}; found = []; tried = 0; rej = [0, 0, 0, 0]; near = []
while time.time() - t0 < secs:
    i = int(r.choice(wi if s != 128 else wi[P[wi, 0] <= 110])); c = P[i]
    if i not in trc: trc[i] = traces(l0, c)
    L, tr = trc[i]; end = c[1] + c[2] + (c[3] + c[4] if TWO else 0); f = int(r.integers(2, max(4, min(end - 4, len(tr) - 1))))
    ang = float(np.round(r.uniform(-180, 180), 1)); u = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))]); fr = L + f
    p = np.round(tr[f] + r.uniform(-21, 21, 2) - u*12.0*fr/60, 1); ln = float(np.ceil(12.0*fr/60 + r.uniform(.5, 4))) if s == 128 else float(np.ceil((12.0*fr/60 + r.uniform(25, 90))/10)*10)  # 128: 서둘러 떠나야 잡히게(저장 해법이 지날 때는 이미 사라짐)
    seg = p + u*np.linspace(0, ln, 13)[:, None]
    if not ((seg[:, 0] > 45) & (seg[:, 0] < wb[2]-45) & (seg[:, 1] > 60) & (seg[:, 1] < wb[3]-60)).all(): rej[0] += 1; continue
    if any(np.hypot(seg[:, 0]-q[0], seg[:, 1]-q[1]).min() < d for q, d in solid): rej[1] += 1; continue
    dr = 12.0*K[:, 2]/60; m = dr < ln
    cl = np.hypot(K[m, 0]-p[0]-u[0]*dr[m], K[m, 1]-p[1]-u[1]*dr[m]).min() if m.any() else 999; near.append(cl)
    if cl < CLEAR: rej[2] += 1; continue
    tried += 1; cap = dict(p=(float(p[0]), float(p[1])), ang=ang, speed=12.0, len=ln); o = go(dict(l0, rescue=[cap]), P); R = o['resc']
    if R.sum() >= 4: found.append((int(R.sum()), len(set(P[R, 0].tolist())), round(float((R & W0).sum()/R.sum()), 2), cap, np.flatnonzero(R)))
found.sort(key=lambda t: -t[0]*(1.3 - t[2])); print('rejected edge/solid/clear', rej, 'clear pct', np.percentile(near, [50, 90, 99, 100]).round(1) if near else None); print('tried', tried, 'found', len(found), 'sec', round(time.time()-t0, 1), flush=True)
def bands(l, C):  # 입력 묶음을 한 번에: 조작마다 ±8에서 그 값을 품는 연속 구조 WIN 띠
    C = np.asarray(C); nk = 5 if TWO else 3; Q = np.repeat(C, nk*17, 0); off = np.zeros((nk*17, 5), int)
    for k in range(nk): off[k*17:(k+1)*17, k] = D
    Q = Q + np.tile(off, (len(C), 1)); ok = (Q >= 0).all(1); w = (go(l, np.maximum(Q, 0))['resc'] & ok).reshape(len(C), nk, 17); out = []
    for x in w:
        bb = []
        for y in x:
            a = b = 8
            while a > 0 and y[a-1]: a -= 1
            while b < 16 and y[b+1]: b += 1
            bb.append(int(b-a+1) if y[8] else 0)
        out.append(bb)
    return out
res = []
for n, nl, free, cap, ix in found[:TOP]:
    l = dict(l0, rescue=[cap]); own = [j for j in ix if not W0[j]] or list(ix); js = r.permutation(own)[:24]  # 캡슐이 없으면 이기지 못하는 입력만(밀기를 고쳐야 하는 길)
    B = bands(l, P[js]); k = max(range(len(js)), key=lambda i: (min(B[i]), sum(B[i]))); c = P[js[k]].tolist(); o = go(l, [c]); u = go(l0, [c]); L = c[0]; a = L+c[1]; b_ = a+c[2]
    th = [a, b_] + ([b_+c[3], b_+c[3]+c[4]] if TWO else [])
    res.append((min(B[k]), n, nl, free, cap, 'bands', B[k], 'L', L, 'thrust', th, 'tow', int(o['tow_f'][0]), 'fr', int(o['fr'][0]), 'fuel', round(float(o['fuel'][0]), 2), 'no capsule ->', int(u['res'][0])))
res.sort(key=lambda t: (-min(t[0], 8), t[3], -t[1]))
for x in res: print(*x)
print('sec', round(time.time()-t0, 1))

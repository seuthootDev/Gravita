# T99 Stage 57 배치 탐색 2(t99g의 거친 칸 대신 배치마다 Goal 격자 훑기). sim23, 정지 배치 L 0.
#  배치 = 출발 + 화염 행성(+ TWO=1이면 보통 행성). 표 = A 0~AMAX(2프레임) × N(2프레임), 화염 켬/끔.
#  Goal 후보(격자 24, 행성 몸체+HEAT+GM 밖, 출발 200 밖)마다: WIN(연료 70%+, 꾹 아님) A 띠 하나 [a0,a1], a0 ≥ AMIN, 폭 ≥ WMIN,
#  꾹 WIN 0, 연료 70% 미만 WIN ≤ 30%, 화염 끔이면 a1 뒤로 ≥ EXT 이어짐(늦은 끝 = 열), 화염 끔도 a0 앞은 없음,
#  밀기 시작 자리(WIN, 방치 궤적 위) 몸체에서 ≥ 몸체+25, 시작 자리 길이(호) ≤ ARC.
#  사용: python t99s.py <seed> <초>
import sys, os, time, numpy as np, sim23 as S
AMIN = int(os.environ.get('AMIN', 20)); HOT = float(os.environ.get('HOT', 0.6)); HOLDR = float(os.environ.get('HOLDR', 0.2)); LOWR = float(os.environ.get('LOWR', 0.4)); WMIN = int(os.environ.get('WMIN', 16)); EXT = int(os.environ.get('EXT', 10))
TWO = int(os.environ.get('TWO', 0)); GM = float(os.environ.get('GM', 50)); ARC = float(os.environ.get('ARC', 260)); AMAX = int(os.environ.get('AMAX', 150))
HM = 80.0; R = 26 + S.REACH; SUB = 2
def gen(rng):
    while True:
        cp = int(rng.choice([0, 1, 2])); pp = rng.uniform([330, 180], [820, 470]); bp, Rp, st = S.PLANET[cp][:3]
        if rng.random() < 0.6:  # 영향권 안에서 휘며 출발
            r0 = rng.uniform(bp + 30, bp + HM) if rng.random() < HOT else rng.uniform(bp + HM + 30, Rp*0.98); th = rng.uniform(0, 2*np.pi)
            sx, sy = pp + r0*np.array([np.cos(th), np.sin(th)])
            vc = np.sqrt(st / r0); sp = vc*rng.uniform(0.6, 1.15); dirn = rng.choice([-1, 1]); tilt = rng.uniform(-0.6, 0.2)
            t = np.array([-np.sin(th), np.cos(th)])*dirn; rad = np.array([np.cos(th), np.sin(th)])
            v = (t*np.cos(tilt) + rad*np.sin(tilt))*sp
        else:  # 밖에서 스쳐 들어옴
            sx, sy = rng.uniform([60, 60], [600, 590]); u = pp - (sx, sy); d = np.hypot(*u)
            if d < Rp + 40: continue
            perp = np.array([-u[1], u[0]])/d * rng.choice([-1, 1]); tgt = pp + perp*(bp+HM)*rng.uniform(0.7, 1.5)
            v = (tgt-(sx, sy)); v = v/np.hypot(*v)*rng.uniform(90, 220)
        if not (50 < sx < 1100 and 50 < sy < 600): continue
        lay = dict(ship=(round(sx), round(sy)), v0=(round(v[0]), round(v[1])), fuel=float(rng.choice([0.6, 0.8, 1.0, 1.2])),
                   planets=[dict(p=(round(pp[0]), round(pp[1])), cls=cp, ab='fire')])
        if TWO:
            c2 = int(rng.choice([0, 1])); q = rng.uniform([150, 100], [1050, 560])
            if np.hypot(*(q-pp)) < S.PLANET[c2][1] + Rp - 60 or np.hypot(*(q-(sx, sy))) < S.PLANET[c2][0] + 120: continue
            lay['planets'].append(dict(p=(round(q[0]), round(q[1])), cls=c2))
        return lay
def bands(a, gap=2):
    r = np.unique(a)
    if len(r) == 0: return []
    out = []; s = p = int(r[0])
    for x in r[1:]:
        x = int(x)
        if x > p+gap: out.append((s, p)); s = x
        p = x
    out.append((s, p)); return out
def table(lay, **kw):
    F = int(round(lay['fuel']*60)); As = np.arange(0, AMAX+1, 2); lens = np.arange(0, F+1, 2)
    AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel(); N = NN.ravel()
    o = S.run(lay, A, A+N, L=0, maxf=900, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']])[::SUB]; Y = np.array([t[1] for t in o['tr']])[::SUB]
    end = np.where(o['fr'] > 0, o['fr'] - 1, 10**6)
    alive = (np.arange(len(X))*SUB)[:, None] < end[None, :]
    return A, N, F, o, X, Y, alive
def score(lay):
    idle = S.run(lay, [0], [0], L=0, maxf=1500, trace=True)
    if idle['res'][0] in (0, 1): return []
    p0 = lay['planets'][0]; c0 = np.array(p0['p']); b0 = S.PLANET[p0['cls']][0]
    IX = np.array([t[0][0] for t in idle['tr']]); IY = np.array([t[1][0] for t in idle['tr']])
    A, N, F, o, X, Y, al = table(lay); _, _, _, of, Xf, Yf, alf = table(lay, ability_on=False)
    if ((o['res'] == 1) | True).all() and not (o['res'] != 1).any(): pass
    out = []
    # 미리 거르기: 24칸 점유(살아 있는 프레임) → 꾹 아닌 원소 6개 이상, 이른 A(< AMIN) 원소 없음인 칸만
    gi = np.round(X/24).astype(int); gj = np.round(Y/24).astype(int); run = np.broadcast_to(np.arange(X.shape[1])[None, :], X.shape)
    m = al & (gi >= 0) & (gi < 49) & (gj >= 0) & (gj < 28)
    key = np.unique((gj[m]*49 + gi[m]).astype(np.int64)*100000 + run[m])
    cell = key // 100000; rr = key % 100000
    ok_r = (N[rr] < F); early = A[rr] < AMIN - 6
    cnt = np.bincount(cell[ok_r], minlength=49*28); ecnt = np.bincount(cell[ok_r & early], minlength=49*28)
    cand = set(np.nonzero((cnt >= 6) & (ecnt == 0))[0].tolist())
    for gx in range(84, 1080, 24):
        for gy in range(72, 590, 24):
            if (gy//24)*49 + gx//24 not in cand: continue
            if np.hypot(gx-c0[0], gy-c0[1]) < b0 + HM + GM: continue
            if np.hypot(gx-lay['ship'][0], gy-lay['ship'][1]) < 200: continue
            if any(np.hypot(gx-p['p'][0], gy-p['p'][1]) < S.PLANET[p['cls']][0] + 60 for p in lay['planets']): continue
            d = (np.hypot(X-gx, Y-gy) < R) & al
            hit = d.any(0)
            if hit.sum() < 6: continue
            first = d.argmax(0)*SUB; used = np.minimum(np.clip(first - A, 0, None), N)/F
            W = hit & (used >= 0.7) & (N < F)
            if W.sum() < 6 or (hit & (N >= F)).sum() > W.sum()*HOLDR or (hit & (N >= F) & (A < AMIN)).any() or (hit & (used < 0.7)).sum() > W.sum()*LOWR: continue
            b = bands(A[W])
            if len(b) != 1: continue
            a0, a1 = b[0]
            if a0 < AMIN or a1 - a0 < WMIN: continue
            df = (np.hypot(Xf-gx, Yf-gy) < R) & alf; hf = df.any(0)
            ff = df.argmax(0)*SUB; uf = np.minimum(np.clip(ff - A, 0, None), N)/F
            Wf = hf & (uf >= 0.7) & (N < F)
            if (Wf & (A < a0 - 2)).any(): continue
            bf = bands(A[Wf]); f1 = max([e for s_, e in bf if s_ <= a1 + 2] or [a1])
            if f1 - a1 < EXT: continue
            sp = np.array([[IX[a], IY[a]] for a in range(a0, a1+1)])
            if np.hypot(*(sp - c0).T).min() < b0 + 25: continue
            arc = np.hypot(*np.diff(sp, axis=0).T).sum()
            if arc > ARC: continue
            ih = np.nonzero(np.hypot(IX-c0[0], IY-c0[1]) < b0 + HM)[0]; h0 = int(ih[0]) if len(ih) else -1
            sc = min(a1-a0, 40) + min(f1-a1, 30) + min(int(W.sum()), 40)//4
            out.append((sc, (gx, gy), (a0, a1), f1, h0, int(W.sum()), round(arc)))
    out.sort(key=lambda r: -r[0]); return out[:3]
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; k = 0
    while time.time() - t0 < secs:
        lay = gen(rng); s = score(lay); k += 1
        if s: res.append((s[0][0], s, lay))
    res.sort(key=lambda r: -r[0])
    for r in res[:8]: print(r[0], r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))

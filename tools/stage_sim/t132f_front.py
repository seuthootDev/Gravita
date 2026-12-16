# T132f 앞 구간(빙결탄·레이저·행성 M·건) 고르기: 밀기 1 뒤 살아서 x>1000에 닿는 길(흐름) 수·출발 창·건 의존
# python t132f_front.py <seed> <secs>
import sys, json, time, copy, numpy as np, sim33, t132f_rs2 as R2
def flow(lay, kM):
    LS = np.arange(0, 240, 6); A1 = np.arange(max(0, kM-150), kM+61, 10); N1 = np.arange(0, 41, 4)
    P = np.array(np.meshgrid(LS, A1, N1, indexing='ij')).reshape(3, -1).T
    ok = np.zeros(len(P), bool); xe = np.zeros(len(P))
    for L0 in LS:
        m = P[:, 0] == L0; Q = P[m]
        r = sim33.run(dict(lay, wb=(0, 0, 1000, 756), margin=0.0), L0+Q[:, 1], L0+Q[:, 1]+Q[:, 2], L=int(L0), maxf=int(L0)+900)
        ok[m] = (r['res'] == 4)  # 맵 밖 = x 1000 오른쪽(또는 위·아래) — 아래에서 거름
    return P, ok
def km(lay):
    M = np.array(lay['planets'][0]['p']); ks = []
    for L in range(0, 240, 24):
        q = sim33.run(lay, [L], [L], L=L, maxf=L+900, trace=True)
        if not q['tr']: continue
        xy = np.array([[t[0][0], t[1][0]] for t in q['tr']]); ks.append(int(np.argmin(np.hypot(*(xy - M).T))))
    return int(np.median(ks)) if ks else None
def exits(lay, P):
    # 오른쪽(x≥1000, 60<y<696)으로 나간 것만 셈
    ex = np.zeros(len(P), bool); nf = np.zeros(len(P), bool)
    for L0 in np.unique(P[:, 0]):
        m = P[:, 0] == L0; Q = P[m]
        l = dict(lay, wb=(0, 0, 1000, 756), margin=0.0, G=(1000.0, 378.0), GR=330.0)
        r = sim33.run(l, L0+Q[:, 1], L0+Q[:, 1]+Q[:, 2], L=int(L0), maxf=int(L0)+900)
        ex[m] = r['res'] == 1; nf[m] = r['frz_n'] == 0
    return ex, nf
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); out = []
    while time.time() - t0 < secs:
        lay = R2.front2(r); k = km(lay)
        if k is None: continue
        P, _ = flow(lay, k); ex, nf = exits(lay, P)
        if ex.sum() < 50: continue
        Lw = len(set(P[ex, 0]))/40
        g = copy.deepcopy(lay); g['turret'] = [t for t in g['turret'] if t['kind'] != 'gun']; exg, _ = exits(g, P)
        idle = (ex & (P[:, 2] == 0)).sum()
        s = dict(n=int(ex.sum()), kM=k, Lw=round(Lw, 2), nofrz=int((ex & nf).sum()), idle=int(idle), gun_x=round(float((exg ^ ex).sum()/ex.sum()), 2))
        out.append((s, lay)); print(s, flush=True)
    out.sort(key=lambda o: -(o[0]['n'] * (o[0]['Lw'] <= 0.6) * (o[0]['idle'] == 0) * min(1, o[0]['gun_x']) * (1 - o[0]['nofrz']/o[0]['n'])))
    json.dump(out[:30], open(f't132f_front_{seed}.json', 'w'), default=float)

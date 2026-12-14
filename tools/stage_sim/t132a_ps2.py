import sys, time, numpy as np, sim33, t132a_lay as T
N1s = [4, 6, 8, 10]; N2s = list(range(25, 60, 3))
SA_ = np.repeat(np.arange(0, 150, 6), 25); SN_ = np.tile(np.arange(0, 75, 3), 25)
def evalp(pu):
    per = int(round(pu['on']*60)) + int(round(pu['off']*60))
    l = T.lay(G=T.G, pulsar=pu)
    okL = 0; single = 0
    for L in range(0, per, 4):
        P = np.array([(n1, n2) for n1 in N1s for n2 in N2s])
        b = sim33.run(l, np.full(len(P), L + 30), L + 30 + P[:, 0], L=L, maxf=1000)['board_f']
        st = np.where(b >= 0, b + 30, 1600)
        r = sim33.run(l, np.full(len(P), L + 30), L + 30 + P[:, 0], A2=st, B2=st + P[:, 1], L=L, maxf=1500)
        okL += (r['res'] == 1).any()
        rs = sim33.run(l, L + SA_, L + SA_ + SN_, L=L, maxf=1500)
        single += int((rs['res'] == 1).sum())
    return okL / len(range(0, per, 4)), single
rng = np.random.default_rng(int(sys.argv[1])); t0 = time.time()
while time.time() - t0 < float(sys.argv[2]):
    p = (float(rng.uniform(180, 470)), float(rng.choice([rng.uniform(560, 700), rng.uniform(100, 230)])))
    pu = dict(p=p, on=round(float(rng.uniform(0.5, 1.6)), 2), off=round(float(rng.uniform(0.8, 2.6)), 2), phase=0.0)
    fr, s = evalp(pu)
    if 0.2 <= fr <= 0.6: print(round(fr, 2), s, pu, flush=True)

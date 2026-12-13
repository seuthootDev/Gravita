# T128e Stage 90 주황 블랙홀 자리(본 맵 1, sim33): 방치는 코어 못 감, 밀기 (A, N1)로 코어 — 칸 많고 남은 연료 넉넉(방 밀기용).
# 사용: python t128eh.py <seed> <초>
import sys, time, json, numpy as np, sim33, t128e_lay as Y
AS = np.arange(0, 151, 6); NS = np.arange(2, 41, 2)
AA, NN = [g.ravel() for g in np.meshgrid(AS, NS, indexing='ij')]


def ev(oh, L=0):
    o = sim33.run(Y.main1(oh=oh, room_on=False), np.r_[0, L+AA], np.r_[0, L+AA+NN], L=L, maxf=L+900)
    core = o['res'] == 17
    return core, o


if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2])
    rng = np.random.default_rng(seed); t0 = time.time()
    while time.time() - t0 < secs:
        oh = (float(rng.uniform(250, 1100)), float(rng.uniform(80, 600)))
        if np.hypot(oh[0]-Y.BHP[0], oh[1]-Y.BHP[1]) < 250 or np.hypot(oh[0]-Y.SHIP[0], oh[1]-Y.SHIP[1]) < 250: continue
        if np.hypot(oh[0]-Y.OPL['p'][0], oh[1]-Y.OPL['p'][1]) < 200 or np.hypot(oh[0]-Y.E[0], oh[1]-Y.E[1]) < 150: continue
        core, o = ev(oh)
        if core[0]: continue
        c = core[1:]; cf = o['core_f'][1:][c]; fu = o['fuel'][1:][c]*60
        good = c.copy(); good[c] = (cf < 420) & (fu >= 20)
        if good.sum() >= 40:
            print('HIT', int(good.sum()), 'cf %d-%d' % (cf.min(), cf.max()), json.dumps(dict(oh=oh)), flush=True)

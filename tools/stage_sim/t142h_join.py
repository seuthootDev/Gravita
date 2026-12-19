# T142h 본 맵 1 × 방 잇기(t142d_join 틀, 달 하나): 방 밀기 = 코어 + RA부터 N. 달 위상 shift s를 훑어 창을 고른다.
# python t142h_join.py → 상위 s, _t142h_join.npz
import json, numpy as np, sim37, t137h_join as J
RA = 20; TF = 60
def room_d():
    h = [json.loads(x.split(' ', 2)[2]) for x in open('_t142h_room.txt') if x.startswith('HIT')]; h.sort(key=lambda d: -float(d['frac']) * 0 - d['nw'] * 0 - 0); d = max(h, key=lambda d: 0)
    return d
def cfg_moons(d):
    c = dict(d['cfg']); c['moons'] = [dict(cls=c['mcls'], R=c['R'], w=c['w'], ph=c['ph'])]; return dict(d, cfg=c)
def pt_table(d, s=0, NF=TF):
    lay = J.pt_lay(d, s); Ns = np.arange(0, NF + 1); T = np.full((240, len(Ns)), -1)
    for E in range(240):
        o = sim37.run(lay, E + RA + 0*Ns, E + RA + Ns, L=E, maxf=E + 900); T[E] = np.where(o['res'] == 16, o['pt'], -1)
    return T
if __name__ == '__main__':
    import sys
    d = cfg_moons(json.loads(open('_t142h_room.txt').read().split('HIT 1.81 ', 1)[1].split('\n')[0]))
    json.dump(d, open('t142h_room.json', 'w'))
    m = np.load('_t142h_m1.npz'); W, C = m['W'], m['C']   # (L, A, N) 본 맵 1 코어 칸, A 0..60/2 N 0..60
    T0 = pt_table(d, 0); sym = {-1: '.', 0: 'o', 1: '^', 2: 'D'}
    for E in range(0, 240, 12): print('E%3d' % E, ''.join(sym[int(v)] for v in T0[E]))
    best = []
    Li, Ai, Ni = np.nonzero(W)
    for s in range(0, 240, 2):
        E = (C[Li, Ai, Ni] + s) % 240; ok = np.zeros(W.shape[0], bool); okc = 0
        for k in range(len(Li)):
            rem = TF - Ni[k]
            if rem >= 1 and (T0[E[k], 1:rem + 1] == 2).any(): ok[Li[k]] = True; okc += 1
        best.append((round(float(ok.mean()), 3), round(okc/len(Li), 3), s))
    best.sort(reverse=True); print(best[:10]); np.savez('_t142h_join.npz', T0=T0)

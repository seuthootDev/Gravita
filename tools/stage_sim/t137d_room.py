# T137d 방(달 하나, 주기 240) 위상 맞춤: 본 맵 1 이긴 (L,A,N) → 코어 frame E 분포에 대해 방 답(◆) 띠가 있게 달 위상 ph를 고른다.
import json, numpy as np, sim34, t137d_g1 as G1
R = json.load(open('t137d_room.json')); NF = 44
def room_lay(ph, goal):
    c = R['cfg']; return dict(ship=tuple(c['entry']), v0=tuple(c['vel']), wb=(0, 0, 1152, 648), fuel=NF/60, planets=[dict(p=tuple(c['pc']), cls=c['pcls'])],
                              moons=[dict(c=tuple(c['pc']), cls=c['mcls'], R=c['R'], w=c['w'], ph=ph)], G=tuple(goal), GR=44.0)
def table(ph, goal, Es=range(0, 240, 2)):
    Ns = np.arange(0, NF+1); T = np.zeros((len(Es), len(Ns)), np.int8)
    for i, E in enumerate(Es):
        o = sim34.run(room_lay(ph, goal), E+0*Ns, E+Ns, L=int(E), maxf=int(E)+900); T[i] = o['res']
    return T
if __name__ == '__main__':
    import sys
    c = json.load(open('t137d_m1.json')); m2 = json.load(open('t137d_m2.json')); c.update(ln2=m2['ln2'], ln2c=m2['ln2c'], extra=[m2['j3'], m2['j4']])
    w, cf = G1.window(c, step=2); E = cf[w == 17]; Lrow = np.repeat(np.arange(0, 240, 2)[:, None], w.shape[1], 1)[w == 17]
    print('E', E.min(), E.max(), 'n', len(E))
    T = table(0.0, R['ans']) == 1; print('ans reach by E(0 ph):', ''.join('#' if x else '.' for x in T[:, 1:].any(1)), 'idle', T[:, 0].sum())
    np.save('_t137d_roomT.npy', T)
    best = []
    for s in range(0, 240, 2):  # 위상을 s프레임 앞당긴 것과 같음
        rows = ((E + s) % 240)//2; ok = T[rows, 1:].any(1)
        perL = {}
        for L, k in zip(Lrow, ok): perL[L] = perL.get(L, False) or k
        best.append((round(float(np.mean(list(perL.values()))), 3), round(float(ok.mean()), 3), s))
    best.sort(reverse=True); print(best[:8])

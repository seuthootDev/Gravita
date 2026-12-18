# T137h 본 맵 1 × 방 잇기: 방 포인트 표 T[E, N](E = 진입 frame % 240, 달 위상 shift s) × 본 맵 1 격자(L, A, N1 → 코어 frame).
#  출발 L이 "어떤 (A, N1)로 코어 → 방에서 남은 연료(탱크 − N1) 안의 N으로 답 ◆"이면 창 안. s를 훑어 창·띠가 좋은 위상을 고른다.
# python t137h_join.py <room.json> <idx>   → 표 출력 + _t137h_join.npz
import sys, json, numpy as np, sim35, t137h_g1 as G1
RP = (4000.0, 0.0)
def gl(p): return (RP[0] + p[0], RP[1] + p[1])
def pt_lay(d, s=0, fuel=1.0):
    c = d['cfg']; hole = (100.0, 100.0)
    return dict(ship=hole, v0=(1.0, 0.0), wb=(0, 0, 1152, 648), fuel=fuel,
                moons=[dict(c=gl(c['pc']), cls=m['cls'], R=m['R'], w=m['w'], ph=m['ph'] + m['w']*s/60.0) for m in c['moons']],
                planets=[dict(p=gl(c['pc']), cls=c['pcls'])],
                tess=dict(hole=[hole], room=dict(p=RP, size=(1152, 648), entry=c['entry'], vel=c['vel']), points=[gl(d['w1']), gl(d['w2']), gl(d['ans'])]))
def pt_table(d, s=0, NF=34):
    lay = pt_lay(d, s); Ns = np.arange(0, NF + 1); T = np.full((240, len(Ns)), -1)
    for E in range(240):
        o = sim35.run(lay, E + 1 + 0*Ns, E + 1 + Ns, L=E, maxf=E + 900); T[E] = np.where(o['res'] == 16, o['pt'], -1)
    return T
if __name__ == '__main__':
    d = json.load(open(sys.argv[1]))[int(sys.argv[2])]; l = json.load(open('t137h_l3.json')); TF = int(round(l['fuel']*60))
    ax, R, CF = G1.lattice(l, (2, 2, 1)); LS, AS, NS = ax; W = R == 17
    T0 = pt_table(d, 0, NF=TF)
    sym = {-1: '.', 0: 'o', 1: '^', 2: 'D'}
    for E in range(0, 240, 6): print('E%3d' % E, ''.join(sym[int(v)] for v in T0[E]))
    best = []
    for s in range(0, 240, 2):
        ok = np.zeros(len(LS), bool)
        for i in range(len(LS)):
            for a, n in zip(*np.nonzero(W[i])):
                E = (int(CF[i, a, n]) + s) % 240; rem = TF - int(NS[n])
                if rem >= 1 and (T0[E, 1:rem + 1] == 2).any(): ok[i] = True; break
        best.append((round(float(ok.mean()), 3), s))
    best.sort(reverse=True); print(best[:10])
    np.savez('_t137h_join.npz', T0=T0)

# T120c Stage 78 확인(sim31): python t120cc.py <KEY> [sum|sol L A N]  — 배치 t120c_c.json
#  sum: L(STEPL) × A(AST) × N(1) 표 — WIN·창·A 띠·N 띠·연료 70~95%·방치(모든 L)·꾹·톡·폭풍 무효·급유선 없음·행성 끔·약화·중력 끔,
#   밀기 시작 자리(무추진 길 P[A], A 띠) 퍼짐과 그것을 덮는 렌즈 제안(중심·반축·회전), 캡슐 잡는 자리.
#  sol L A N: 한 해법의 결과·프레임·남은 연료·캡슐 잡은 프레임/자리.
import os, sys, json, numpy as np
import sim31 as S
from t111g import circ, bands
KEY = sys.argv[1]; lay = json.load(open(os.path.join(os.path.dirname(__file__), 't120c_c.json')))[KEY]
PER = 480; STEPL = int(os.environ.get('STEPL', 10)); AST = int(os.environ.get('AST', 2)); AMX = int(os.environ.get('AMX', 101))
nf = int(round(lay['fuel']*60)); NM = int(os.environ.get('NM', round(nf*1.35)))
Ls = np.arange(0, PER, STEPL); As = np.arange(0, AMX, AST); Ns = np.arange(0, NM + 1)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel(); sh = (len(Ls), len(As), len(Ns))
dep_off = lambda l: dict(l, turret=[dict(t, item='ability_off') if t['kind'] == 'deploy' else t for t in l['turret']])
tank_off = lambda l: dict(l, turret=[t for t in l['turret'] if t['kind'] != 'tanker'])
pm = lambda it: (lambda l: dict(l, planets=[dict(p, item=it) for p in l['planets']]))


def table(l, **kw):
    W = np.zeros((len(Ls), len(AA)), bool); U = np.zeros(W.shape); F = np.zeros(W.shape, int); G = np.zeros(W.shape, bool)
    for i, L in enumerate(Ls):
        o = S.run(l, AA + L, AA + NN + L, L=int(L), maxf=int(L) + 1800, **kw)
        W[i] = o['res'] == 1; U[i] = o['used']; F[i] = o['fr'] - L; G[i] = o['got']
    return W.reshape(sh), U.reshape(sh), F.reshape(sh), G.reshape(sh)


def cap_at(l, L, A, N):
    o = S.run(l, [A + L], [A + N + L], L=L, maxf=L + 1800, trace=True)
    T = np.array(o['tr'])[:, :, 0]
    fu = None
    for k in range(5):
        pass
    return o, T


def sol(L, A, N, l=lay):
    o = S.run(l, [A + L], [A + N + L], L=L, maxf=L + 1800, trace=True)
    T = np.array(o['tr'])[:, :, 0]
    # 트레이스 열: x, y, vx?, ... — 연료 열을 찾는다(늘어난 프레임 = 캡슐)
    return o, T


if __name__ == '__main__':
    mode = sys.argv[2] if len(sys.argv) > 2 else 'sum'
    if mode == 'sol':
        L, A, N = map(int, sys.argv[3:6])
        for nm_, l in (('base', lay), ('weak', pm('gravity_down')(lay))):
            o, T = sol(L, A, N, l)
            print(nm_, 'res', int(o['res'][0]), 'fr', int(o['fr'][0]), 'dur', int(o['fr'][0]) - L, 'used', round(float(o['used'][0]), 3),
                  'left', round(float(o['fuel'][0]), 3), 'cap_n', int(o['cap_n'][0]), 'got', bool(o['got'][0]))
            print('  tr cols sample', np.round(T[A:A + 3], 1).tolist())
        sys.exit()
    W, U, F, Gt = table(lay)
    base = int(W.sum()); cL = W.sum((1, 2))
    print('WIN', base, 'window(0.3)', circ(cL >= 0.3*cL.max())*STEPL, 'any', circ(cL > 0)*STEPL, 'Lwin', Ls[cL > 0].tolist())
    print('A bands', bands(As[W.any((0, 2))], AST), 'N bands', bands(Ns[W.any((0, 1))], 1), 'Nm', round(float(np.broadcast_to(Ns, sh)[W].mean()), 1))
    print('fuel70-95', int((W & (U >= 0.7) & (U <= 0.95)).sum()), 'hold(N>=nf)', int(W[:, :, nf:].sum()), 'tap(N<=2)', int(W[:, :, :3].sum()),
          'A0', int(W[:, 0, :].sum()), 'dur median', int(np.median(F[W])) if base else 0)
    idle = [int(S.run(lay, [0], [0], L=int(L), maxf=int(L) + 1800)['res'][0]) for L in range(0, PER, 10)]
    print('idle codes', sorted(set(idle)), 'idle WIN', idle.count(1))
    for nm_, fn in (('storm_off', dep_off), ('no_tanker', tank_off), ('pm_off', pm('gravity_off')), ('weak', pm('gravity_down')), ('strong', pm('gravity_up'))):
        w2 = table(fn(lay))[0]; c2 = w2.sum((1, 2))
        print(nm_, int(w2.sum()), round(w2.sum()/max(base, 1), 2), 'window', circ(c2 >= 0.3*max(c2.max(), 1))*STEPL)
    wg = table(lay, grav=False)[0]; print('grav_off', int(wg.sum()))
    P0 = np.array(S.run(lay, [10**5], [10**5], L=0, maxf=600, trace=True)['tr'])[:, :2, 0]
    ab = bands(As[W.any((0, 2))], AST); a0, a1 = ab[0][0], ab[-1][1]; Q = P0[a0:a1 + 1]
    c = (Q[0] + Q[-1])/2; d = Q[-1] - Q[0]; ang = np.arctan2(d[1], d[0]); half = np.hypot(*d)/2
    ex = np.array([np.cos(ang), np.sin(ang)]); ey = np.array([-ex[1], ex[0]]); off = np.abs((Q - c) @ ey).max()
    print('push-start P0[A]', np.round(Q[0]).tolist(), '->', np.round(Q[-1]).tolist(), 'center', np.round(c).tolist(), 'half', round(half), 'side', round(off),
          'lens rot(deg)', round(float(np.degrees(ang)), 1), 'radii >=', round(half + 20 + 12), round(off + 20 + 30))
    # 대표 해법: WIN 가장 많은 L 줄의 가운데
    i = int(np.argmax(cL)); w = W[i]; ia, iN = np.argwhere(w)[len(np.argwhere(w))//2]
    print('rep L', int(Ls[i]), 'A', int(As[ia]), 'N', int(Ns[iN]), 'used', round(float(U[i, ia, iN]), 3))

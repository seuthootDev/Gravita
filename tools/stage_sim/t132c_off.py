# T132c 끔 표·우회(시뮬): 기준 = 웜홀 지나는 조작 × L(0~897, 6) × n2(0~48, 2), 출구 뒤 5f에 둘째 밀기
import numpy as np, sim33, t132c_lay as T, t132c_loc as Lc, t132c_tl as TL
F = Lc.F; base = T.lay(fuel=F); P, wf = TL.ctrls(base); Ls = list(range(0, 900, 6))
def cnt(l):
    W, cap, seal = TL.sweep(l, P, wf, Ls); return int(W.any(2).sum()), int((W & cap).any(2).sum()), int((W & ~seal).any(2).sum())
print('base (win, w/cap, w/o seal hit)', cnt(base), 'ctrls', len(P))
for name, l in [('tanker off', T.lay(fuel=F, tanker=None)), ('seal off', T.lay(fuel=F, seal=None)),
                ('flare off', T.lay(fuel=F, sun=dict(T.SUN, period=0))), ('sprite ability off', T.lay(fuel=F, spr=dict(T.SPR, item='ability_off'))),
                ('planet M off', T.lay(fuel=F, pm=False))]:
    print(name, cnt(l))
# 우회: 방치·한 번 꾹(출발부터 N)·떠나기만(출구 뒤 무추진)
r = sim33.run(base, np.arange(0, 180), np.arange(0, 180), maxf=1500); print('idle wins', int((r['res'] == 1).sum()))
w1 = 0
for L in range(0, 180, 3):
    N = np.arange(1, 25); r = sim33.run(base, L+0*N, L+N, L=L, maxf=L+1500); w1 += int((r['res'] == 1).sum())
print('single burn wins', w1)

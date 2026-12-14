# INBOX 93: 고친 배치 해법 조작(n0 a n1 c n2)의 L 창(0~899) · 출구 프레임 · 엔진 solution_thrust
import sys, numpy as np, sim33, t93fix_lay, t132c_lay as T, t132c_loc as Lc
n0, a, n1, c, n2 = map(int, sys.argv[1:6])
lb = T.lay(fuel=Lc.F, sun=dict(T.SUN, period=0), tanker=None, seal=None, G=T.G, pm=T.PM)
r = sim33.run(lb, np.array([0]), np.array([n0]), A2=np.array([a]), B2=np.array([a+n1]), maxf=800, trace=True); tr = r['tr']
X = np.array([t[0] for t in tr])[:, 0]; Y = np.array([t[1] for t in tr])[:, 0]; w = int(np.where(np.hypot(X-T.X[0], Y-T.X[1]) < 3)[0][0])
l = T.lay(fuel=Lc.F, G=T.G, pm=T.PM); Ls = np.arange(0, 900)
out = {k: [] for k in ('res', 'fr', 'cap_n', 'seal_n', 'used', 'warped')}
for L in Ls:
    rr = sim33.run(l, np.array([L]), np.array([L+n0]), A2=np.array([L+a]), B2=np.array([L+a+n1]), A3=np.array([L+w+c]), B3=np.array([L+w+c+n2]), L=int(L), maxf=int(L)+1800)
    for k in out: out[k].append(rr[k][0])
res = np.array(out['res']); win = res == 1
print('exit rel', w, 'L win frac', round(win.mean(), 2), 'runs:', end=' ')
i = 0
while i < len(Ls):
    if win[i]:
        j = i
        while j+1 < len(Ls) and win[j+1]: j += 1
        print(f'{i}-{j}', end=' '); i = j+1
    else: i += 1
print()
for L in map(int, sys.argv[6:]):
    print('L', L, 'res', res[L], 'fr', out['fr'][L], 'cap', out['cap_n'][L], 'seal', out['seal_n'][L], 'used', round(float(out['used'][L]), 2),
          'thrust', [L, L+n0, L+a, L+a+n1, L+w+c, L+w+c+n2])
fails = collections = None
import collections
print('fail reasons (res codes over L)', collections.Counter(res[~win].tolist()))

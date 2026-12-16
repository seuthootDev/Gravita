# T132g 후보 분석: python t132g_an.py <json> <idx>
import sys, json, numpy as np, sim33, t132g_s as S
l = json.load(open(sys.argv[1]))[int(sys.argv[2])][1]
print(json.dumps(l))
LS, AS, NS, res, used = S.lattice(l, Lst=4, Ast=3, Nst=1); W = res == 1
print('W', W.sum(), 'core', S.core(W).sum(), 'Lw', W.any(axis=(1, 2)).mean().round(3), 'fuel<=.9', ((W & (used <= .9)).sum()/W.sum()).round(3))
nmax = int(np.ceil(l['fuel']*60))
def runs(m):
    out = []; i = 0
    while i < len(m):
        if m[i]:
            j = i
            while j + 1 < len(m) and m[j + 1]: j += 1
            out.append((i, j)); i = j + 1
        else: i += 1
    return out
for i in range(0, len(LS), 4):
    w = W[i]
    if not w.any(): continue
    txt = []
    for (a0, a1) in runs(w.any(axis=1)):
        j = (a0 + a1)//2; nn = NS[w[j]]
        txt.append(f"A{AS[a0]}-{AS[a1]}: N{nn.min()}-{nn.max()}" + ('*' if nn.max() >= nmax - 6 else ''))
    print('L', LS[i], ' | '.join(txt))
print('idle', S.idle_n(l, 1))
for k in ('deploy', 'shell', 'rail', 'worm', 'bh_weak'):
    W2 = S.lattice(S.without(l, k), Lst=4, Ast=3, Nst=1)[3] == 1
    print(k, 'W', W2.sum(), 'x', round(W2.sum()/W.sum(), 2), 'keep', round((W2 & W).sum()/W.sum(), 2), 'idle', S.idle_n(S.without(l, k), 4))

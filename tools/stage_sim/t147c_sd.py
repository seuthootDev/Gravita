# T147c 별 영역 깊이: 후보 점마다 별 먹는 좋은 승리의 격자 깊이(distance transform). python t147c_sd.py <lay.json> x,y x,y ...
import sys, os, json, numpy as np
c0 = json.load(open(sys.argv[1]))['_c']; os.environ['AMIN0'] = str(c0[1] - 24); os.environ['AMAX'] = str(c0[1] + 28); os.environ['GMAX'] = '160'
import t147c_g as S
l = json.load(open(sys.argv[1])); Ls = [(c0[0] + d) % S.PER for d in range(-24, 25, 8)]; st = (8, 4, 2, 4, 3)
for p in sys.argv[2:]:
    l['star'] = tuple(map(float, p.split(','))); ax, o = S.lattice(l, st, Ls=Ls); W = o['res'] == 1
    g = S.goodmask(o, W) & ~W[:, :, :, :, :1] & ~W[:, :, :1]; gs = g & o['got']
    print(p, 'star/good', round(float(gs.sum()/max(g.sum(), 1)), 3), 'depth', round(S.depth(gs, st), 2), 'base depth', round(S.depth(g, st), 2), flush=True)

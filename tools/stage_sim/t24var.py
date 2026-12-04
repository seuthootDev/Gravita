import sys, numpy as np, t24g
base = eval(sys.argv[1]); goals = eval(sys.argv[2]); vs = eval(sys.argv[3]); fuels = eval(sys.argv[4])
for k in vs:
    for fu in fuels:
        lay = dict(base, v0=(round(base['v0'][0]*k), round(base['v0'][1]*k)), fuel=fu)
        for g in goals:
            print(k, fu, g, t24g.evaluate(dict(lay, G=g)), flush=True)

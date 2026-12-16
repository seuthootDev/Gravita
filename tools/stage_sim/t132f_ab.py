# T132f 끔 비교: 기믹마다 빼고 WIN 수·안 맞은 WIN
import sys, json, copy, numpy as np, t132f_rs as R
def abl(lay):
    def wo(kind):
        l = copy.deepcopy(lay); l['turret'] = [t for t in l['turret'] if t['kind'] != kind]; return l
    def noab(i):
        l = copy.deepcopy(lay); l['planets'][i].pop('ab', None); return l
    out = {}
    base = None
    for nm, l in [('base', lay), ('no laser', wo('laser')), ('no freeze', wo('freeze')), ('no gun', wo('gun')), ('no mag', noab(1)), ('no tgf', noab(2))]:
        res, fz, used = R.ev(l); W = res == 1
        if base is None: base = W
        out[nm] = (int(W.sum()), int((W & (fz == 0)).sum()), int((W & base).sum()), round(len(set(R.P[W, 0]))/len(R.LS), 2))
    return out
if __name__ == '__main__':
    d = json.load(open(sys.argv[1]))
    for i in map(int, sys.argv[2].split(',')):
        print(i, d[i][0]['W'], abl(d[i][1]), flush=True)

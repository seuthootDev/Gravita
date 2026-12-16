import json, sys, numpy as np, os
os.environ.setdefault('PER','300'); os.environ.setdefault('NF','60')
import t128broom as R, sim33
d = json.load(open('t132h_room.json')); cfg = d['cfg']
def pt_lay(cfg, pts, hole=(100.0,100.0)):
    return dict(ship=hole, v0=(1.0,0.0), wb=(0,0,1152,648), fuel=int(os.environ["NF"])/60,
        planets=[dict(p=R.gl(cfg['pc']), cls=cfg['pcls'])],
        moons=[dict(c=R.gl(cfg['pc']), cls=m['cls'], R=m['R'], w=m['w'], ph=m['ph']) for m in cfg['moons']],
        tess=dict(hole=[hole], room=dict(p=R.RP, size=(1152,648), entry=cfg['entry'], vel=cfg['vel']), points=[R.gl(p) for p in pts]))
R.pt_lay = pt_lay
pts = [tuple(map(float, sys.argv[1:3])) if len(sys.argv)>2 else d['ans'], d['w1'], d['w2']]
pts = [d['w1'], d['w2'], d['ans']]   # 0 = ● 행성 L(틀림), 1 = ▲ 반사판(틀림), 2 = ◆ 자기장(답)
T = R.pt_table(cfg, pts, Ns=np.arange(0, int(os.environ["NF"])+1))
sym = {-1: '.', 0: 'o', 1: '^', 2: 'D'}
Es = np.arange(0,300,3)
for i in range(0,len(Es),2): print('E%3d' % Es[i], ''.join(sym[int(v)] for v in T[i]))
np.save('_t132h_roomT.npy', T)

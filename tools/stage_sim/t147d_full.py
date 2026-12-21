# T147d 본 맵 1 + 방 이어 확인(sim40, shift 없이): python t147d_full.py
import json, numpy as np, sim40, t147d_g as g
c = json.load(open('t147d_c.json')); R = json.load(open('t147d_room.json')); cf = R['cfg']; RP = (4000.0, 0.0); gl = lambda p: (RP[0] + p[0], RP[1] + p[1])
def lay(S=0):
    l = g.lay(c, 1); l['fuel'] = 1.2; l['planets'] = l['planets'] + [dict(p=gl(cf['pc']), cls=cf['pcls'])]
    l['moons'] = [dict(c=gl(cf['pc']), cls=cf['mcls'], R=cf['R'], w=cf['w'], ph=cf['ph'] + cf['w']*S/60)]
    l['tess'] = dict(hole=[tuple(c['oh'])], room=dict(p=RP, size=(1152, 648), entry=tuple(cf['entry']), vel=tuple(cf['vel'])), points=[gl(R['w1']), gl(R['w2']), gl(R['ans'])]); return l
if __name__ == '__main__':
    N = np.arange(0, 15)
    for L, a, n, cr in ((180, 8, 60, 448), (200, 8, 45, 0)):
        cr = cr or int(sim40.run(lay(), [L + a], [L + a + n], L=L, maxf=1200)['core_f'][0])
        o = sim40.run(lay(), 0*N + L + a, 0*N + L + a + n, L=L, maxf=1200, A2=cr + 20 + 0*N, B2=cr + 20 + N); print('core', o['core_f'][:3]); print([(int(k), int(r), int(p), int(f)) for k, r, p, f in zip(N, o['res'], o['pt'], o['fr'])])

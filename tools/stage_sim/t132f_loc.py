# T132f 손 배치 A 둘레 지역 탐색(맵 밖 나갔다 오기 금지 margin 0): 자기장·TGF·Goal 자리, 위상, 연료를 조금씩 흔듦
# python t132f_loc.py <in.json> <idx> <seed> <secs> <out.json>
import sys, json, time, copy, numpy as np, t132f_back as B, t132f_lay as T
def sc(l, G, N2):
    s = B.metr(l, G, N2)
    if not s: return None, -1
    v = s['W'] * (1 - s['idle2'])**2 * (1 - s['unb'])**3 * s['lowfuel']**2 * (1.0 if s['Lw'] <= 0.6 else 0.3) * (1 - s['keep_nomag']) * min(1, s['tgf_x']*3) * min(1, s['gun_x']*2) * min(1, s['las_x']*3) * (1 if s['nofrz'] == 0 else 0.5)
    return s, v
def jig(r, l):
    l = copy.deepcopy(l); k = r.integers(7)
    if k == 0: p = l['planets'][1]['p']; l['planets'][1]['p'] = (p[0] + r.normal(0, 15), p[1] + r.normal(0, 15))
    if k == 1: p = l['planets'][2]['p']; l['planets'][2]['p'] = (p[0] + r.normal(0, 15), p[1] + r.normal(0, 15))
    if k == 2: g = l['G']; l['G'] = (float(np.clip(g[0] + r.normal(0, 20), 60, 1540)), float(np.clip(g[1] + r.normal(0, 20), 60, 696)))
    if k == 3: l['planets'][2]['phase'] = round(float((l['planets'][2]['phase'] + r.normal(0, 0.15)) % 4), 4)
    if k == 4: t = [t for t in l['turret'] if t['kind'] == 'laser'][0]; t['phase'] = round(float((t['phase'] + r.normal(0, 0.1)) % 4), 4)
    if k == 5: t = [t for t in l['turret'] if t['kind'] == 'gun'][0]; t['phase'] = round(float((t['phase'] + r.normal(0, 0.15)) % 4), 4)
    if k == 6: l['fuel'] = round(float(np.clip(l['fuel'] + r.normal(0, 0.08), 0.6, 1.6)), 2)
    return l
if __name__ == '__main__':
    s0, l = json.load(open(sys.argv[1]))[int(sys.argv[2])]; seed = int(sys.argv[3]); secs = float(sys.argv[4]); out = sys.argv[5]
    l['margin'] = 0.0; t0 = time.time()
    G, N2, k2 = B.prep2(dict(T.lay(mag=None, tgf=None), margin=0.0))
    r = np.random.default_rng(seed); s, v = sc(l, G, N2); print('start', v, s, flush=True); best = (s, v, l)
    while time.time() - t0 < secs:
        l2 = jig(r, best[2]); s2, v2 = sc(l2, G, N2)
        if v2 > best[1]: best = (s2, v2, l2); print(round(v2, 1), s2, flush=True); json.dump([(best[0], best[2])], open(out, 'w'), default=float)

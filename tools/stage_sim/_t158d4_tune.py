# T158d 넷째 바퀴: 거의 선 층 3 후보(t158d_nm*.json)를 웜홀 ph·TGF phase·Goal 걸음으로 다듬기
import sys, json, copy, time, os, numpy as np, t158d_g as g, t158d_g3 as g3
fn, i = sys.argv[1], int(sys.argv[2]); l0 = json.load(open(fn))[i]; Am = l0['_nm'][4]; mode = sys.argv[3]
if os.environ.get('DG'): dx_, dy_ = map(float, os.environ['DG'].split(',')); l0['G'] = (l0['G'][0] + dx_, l0['G'][1] + dy_)
def ev(l):
    w = float(g3.grid3(l, Am).any(axis=(1, 2)).mean())
    if g.wd(w) > .03: return w, None
    return w, (int(g3.grid3(l, Am, elA=None).sum()), int(g3.grid3(l, Am, elB=None).sum()), int(g3.grid3(g3.nowo(l), Am).sum()))
t0 = time.time(); print('base', ev(l0), round(time.time() - t0, 1), flush=True); out = []
vs = []
if mode == 'ph': vs = [('ph', v) for v in range(0, 240, 6)]
if mode == 'tgf': vs = [('tp', round(v, 2)) for v in np.arange(0, 4, .2)]
if mode.startswith('tpos'):
    x0, x1 = map(int, os.environ['TX'].split(',')); vs = [('tpos', (x, y)) for x in range(x0, x1, 50) for y in range(150, 760, 50)]
if mode == 'G': vs = [('G', (dx, dy)) for dx in range(-40, 41, 10) for dy in range(-40, 41, 10)]
for k, v in vs:
    l = copy.deepcopy(l0)
    if k == 'ph': l['L3']['worm'][0]['ph'] = v
    if k == 'tp': l['L3']['planets'][0]['phase'] = v
    if k == 'tpos':
        P = np.array(v); E = [l['sun'][0]['p'], l['EA']['refl'][0]['p'], l['ship'], l['G'], l['planets'][0]['p'], l['smbh'][0]['p']] + [w_['p'] for w_ in l['L3']['worm']]
        if min(np.hypot(*(P - np.array(e))) for e in E) < 130: continue
        l['L3']['planets'][0]['p'] = list(v)
    if k == 'G': l['G'] = (l0['G'][0] + v[0], l0['G'][1] + v[1])
    w, n = ev(l); print(k, v, round(w, 3), n, flush=True)
    if n == (0, 0, 0): out.append(l); json.dump(out, open(f'_t158d4_ok_{mode}{os.environ.get("TX", "")}.json', 'w'), indent=0)

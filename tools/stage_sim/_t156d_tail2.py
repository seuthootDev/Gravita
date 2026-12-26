# 넷째 바퀴: 겹침 없는 변형(설치 꼬리 회전 / 자기꼬리 행성 옮김)의 본 맵 2 기준 — 창·답 없음·원본 캐링턴·방치·띠 좋은 기본 해법
import sys, json, copy, math, numpy as np, t156d_mv, t156d_g as g
sys.path.insert(0, '../'); import mag_overlap as MO
o, l, S = json.load(open('t156d_m4.json'))[0]
def zones(l_):
    mp = l_['planets'][0]; t = l_['turret'][0]; dc = g.dep_c(t)
    return [('mp', 'magtail', mp['p'][0], mp['p'][1], MO.BODY[mp['cls']] + 90.0, mp['tail']), ('dz', 'magtail', dc[0], dc[1], float(t['dep']['r']), t['dep']['tail'])]
def ev(l2, tag):
    if MO.overlap(*zones(l2)): print(tag, 'overlap'); return
    Ls, a, n, R = g.grid(l2, 2, Ls=np.arange(0, g.PER, 2), A=np.arange(0, 151, 3), st=2); w = R == 1; m = int(w.sum())
    if m < 20: print(tag, 'wins', m); return
    cnt = lambda l_, md: int((g.grid(l_, md)[3] == 1).sum())
    i, j = np.where(w[Ls <= 300]); V = np.stack([Ls[i], a[j], n[j], 0*i, 0*i], 1); V = V[np.random.default_rng(1).permutation(len(V))[:60]]
    B = max(((min(b), b, v.tolist(), round(v[2]/g.tk(l2), 2)) for v in V for b in [g.bands(l2, v.tolist())] if v[2] <= .9*g.tk(l2)), key=lambda t: t[0], default=None)
    print(tag, 'wins', m, 'Lw', round(float(w.any(1).mean()), 3), 'noans', cnt(l2, 0), 'origC', cnt(g.worig(l2), 2), 'idle', g.idle(l2, 2, 1), 'best', B, flush=True)
    return l2
out = {}
for d in map(int, sys.argv[1].split(',')):
    l2 = copy.deepcopy(l); l2['turret'][0]['dep']['tail'] = round(l['turret'][0]['dep']['tail'] + d, 1); r = ev(l2, f'dz{d}')
    if r: out[f'dz{d}'] = r
for dx, dy in [tuple(map(float, s.split(':'))) for s in sys.argv[2].split(',')] if len(sys.argv) > 2 else []:
    l2 = copy.deepcopy(l); p = l2['planets'][0]['p']; l2['planets'][0]['p'] = [round(p[0] + dx, 1), round(p[1] + dy, 1)]
    if not g.ok(l2): print('mp', dx, dy, 'not ok'); continue
    r = ev(l2, f'mp{dx}:{dy}')
    if r: out[f'mp{dx}:{dy}'] = r
json.dump(out, open('_t156d_tail2.json', 'w'))

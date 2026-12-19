# T142g 배치 평가: python t142g_ev.py <layout.json> [ST=4,6,2,12,3] [IDLE=1]
#  창(좋은/아무 승리), 급유 우회, 연료 60%, 끔 비교(캐링턴·원본 지자기·밀리초 펄서·마그네타·행성 S), 방치 WIN(아이템 변형 전부, L 1f)
import sys, os, json, copy, numpy as np, t142g_g as g
l = json.load(open(sys.argv[1])); st = tuple(int(x) for x in os.environ.get('ST', '4,6,2,12,3').split(','))
ax, o = g.lattice(l, st); W = o['res'] == 1; Ws = g.wins(g.variant(l, 'spr_off'), st); G = g.goodmask(o, W, Ws)
def win(M): return round(float(M.any(axis=(1, 2, 3, 4)).mean()), 3)
print('W', int(W.sum()), 'G', int(G.sum()), 'Lw good', win(G), 'LwA', win(W), 'sbyp', round(float((W & Ws).sum()/W.sum()), 3),
      'fuel60', round(float((G & (o['used'] >= 0.6)).sum()/max(G.sum(), 1)), 3), 'd', g.depth(G, st), 'star/WIN', round(float((W & o['got']).sum()/W.sum()), 3) if l.get('star') else '-')
print('good L', [int(x) for x in ax[0][G.any(axis=(1, 2, 3, 4))]])
for v in ('car_off', 'geo_off', 'ms_off', 'mgr_off', 's_off'):
    Wv = g.wins(g.variant(l, v), st)
    print(v, 'keep', round(float((Wv & G).sum()/max(G.sum(), 1)), 3), 'new', round(float((Wv & ~W).sum()/max(G.sum(), 1)), 3), 'LwA', win(Wv), 'idleN', bool(Wv[:, :, 0, :, 0].any()))
if os.environ.get('IDLE', '1') == '1':
    bad = []
    if g.idle_any(l): bad.append('base')
    for i, p in enumerate(l['planets']):
        for it in ('gravity_down', 'gravity_off', 'gravity_up', 'ability_off'):
            q = copy.deepcopy(l); q['planets'][i]['item'] = it
            if g.idle_any(q, 2): bad.append((p.get('ab') or 'cls%d' % p['cls'], it))
    for k_ in ('pulsar', 'geo'):
        for i, p in enumerate(l[k_]):
            for it in (('gravity_down', 'gravity_off', 'gravity_up', 'ability_off') if k_ == 'pulsar' else ('ability_off',)):
                q = copy.deepcopy(l); q[k_][i]['item'] = it
                if g.idle_any(q, 2): bad.append((k_, i, it))
    print('idle WIN', bad or 'none')

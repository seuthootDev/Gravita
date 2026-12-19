# T142i 배치 평가: python t142i_ev.py <layout.json|gen.json:i> [ST=4,6,2,12,3] [IDLE=1]
#  창(좋은/아무 승리), 급유 우회, 고리 우회, 연료 60%, 끔 비교(허리케인·캐링턴·초대질량 약화/무효·블루 제트·성운), 방치 WIN(아이템 변형, L 1f)
import sys, os, json, copy, numpy as np, t142i_g as g
a = sys.argv[1]; l = json.load(open(a.split(':')[0])); l = l[int(a.split(':')[1])] if ':' in a else l
if isinstance(l, list): l = l[1]
st = tuple(int(x) for x in os.environ.get('ST', '4,6,2,12,3').split(','))
ax, o = g.lattice(l, st); W = o['res'] == 1; Wt = g.wins(g.variant(l, 'tank_off'), st); Wh = g.wins(g.variant(l, 'hu_off'), st); G = g.goodmask(o, W, Wt, Wh)
def win(M): return round(float(M.any(axis=(1, 2, 3, 4)).mean()), 3)
print('W', int(W.sum()), 'G', int(G.sum()), 'Lw good', win(G), 'LwA', win(W), 'tbyp', round(float((W & Wt).sum()/max(W.sum(), 1)), 3), 'hbyp', round(float((W & Wh).sum()/max(W.sum(), 1)), 3),
      'fuel60', round(float((G & (o['used'] >= 0.6)).sum()/max(G.sum(), 1)), 3), 'd', g.depth(G, st), 'star/WIN', round(float((W & o['got']).sum()/max(W.sum(), 1)), 3) if l.get('star') else '-')
print('good L', [int(x) for x in ax[0][G.any(axis=(1, 2, 3, 4))]]); print('any L', [int(x) for x in ax[0][W.any(axis=(1, 2, 3, 4))]])
for v in ('car_off', 'sm_down', 'sm_off', 'jet_off', 'neb_off'):
    Wv = g.wins(g.variant(l, v), st)
    print(v, 'keep', round(float((Wv & G).sum()/max(G.sum(), 1)), 3), 'new', round(float((Wv & ~W).sum()/max(G.sum(), 1)), 3), 'LwA', win(Wv), 'idleN', bool(Wv[:, :, 0, :, 0].any()))
if os.environ.get('IDLE', '1') == '1':
    bad = []
    if g.idle_any(l): bad.append('base')
    for k_ in ('planets', 'smbh', 'storm', 'geo', 'clouds'):
        for i, p in enumerate(l[k_]):
            its = ('gravity_down', 'gravity_off', 'gravity_up', 'ability_off') if k_ in ('planets', 'smbh') else ('ability_off',)
            for it in its:
                q = copy.deepcopy(l); q[k_][i]['item'] = it
                if g.idle_any(q, int(os.environ.get('ISTEP', 2))): bad.append((k_, i, it))
    print('idle WIN', bad or 'none')

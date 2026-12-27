# 다섯째 바퀴 참고 값(22:45: 거름 아님): 층 3 ● 없이·▲ 없이·웜홀 없이 이긴 칸, 청색 거성 강화 → 원본 관여, 초대질량 무효
import json, copy, numpy as np, t158d_g as g, t158d_g3 as g3
l = json.load(open('t158d_l3_53.json'))[0]; Am = 300; kw = dict(sL=2, sA=5, sN=2)
Gw = g3.grid3(l, Am, **kw); n = int(Gw.sum())
print('wins', n, 'noA', int(g3.grid3(l, Am, elA=None, **kw).sum()), 'noB', int(g3.grid3(l, Am, elB=None, **kw).sum()), 'noW', int(g3.grid3(g3.nowo(l), Am, **kw).sum()))
lo = copy.deepcopy(l); lo['sun'][0]['strong'] = False; Go = g3.grid3(lo, Am, **kw); print('giant inv', round(float((Go ^ Gw).sum() / n), 2))
for k, i in (('turret', 0), ('turret', 1)):
    lo = copy.deepcopy(l); lo[k][i]['strong'] = False; w0 = g.sweep(l, Ls=g.L1)['res'] == 17; w1 = g.sweep(lo, Ls=g.L1)['res'] == 17; print(k, i, 'L1 inv', round(float((w0 ^ w1).sum() / max(1, w0.sum())), 2))

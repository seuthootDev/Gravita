# T142e Stage 115 배치(씬 값과 같게 유지, sim36). 1800x756, max_speed 500. 박자: 거성 플레어 180f · 혜성 3초 간격 · 고리 360f(틈 둘 = 180f) · TGF 240f.
# 출처: 퍼즐 = t142e_g_1.json[0] · 혜성 관문 + 피날레 = t142e_fin2_1_0b.json[0]. 확인 = t142e_x.py
import json
_s, _l = json.load(open('t142e_g_1.json', encoding='utf-8'))[0]
_f = json.load(open('t142e_fin2_1_0b.json', encoding='utf-8'))[0]
ENTRY = (1343.5, 600.9)   # 피날레 진입 원 = 초대질량 F 고리 안(중심 F, r 170): 고리 틈으로만 들어옴 — 상한 = vmax 그대로
FIN_R = 170.0
def base(**kw):
    d = {k: v for k, v in _l.items() if k != 'G'}
    d['comet'] = [dict(c) for c in _f['comet']]
    d['smbh'] = [dict(h) for h in _l['smbh']] + [dict(_f['F'], fin=True)]
    d['fin'] = dict(p=ENTRY, r=FIN_R, vmax=float(_l['vmax']))
    d['G'] = tuple(_f['G']); d.update(kw); return d

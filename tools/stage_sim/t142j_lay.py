# T142j Stage 120 배치 1(2차 바퀴, sim37). 2160x756.
# 퍼즐 = t142j_g_7.json[0](WIN_IN: 출발 반복 FRB·자이언트 제트 → 밀기 1 → 캐링턴 → 밀기 2 → 초대질량 원반 → 고리 안 웜홀 입구).
# 피날레(진입 = 웜홀 출구 E, 상한 FIN_V로 바로 잘림): 허리케인 고리가 꺾어(원본 폭풍이면 못 꺾음) → 은하수 길 입구(문) → 베지어로 휘어 정확히 위
#  → t142j_fin_pick(축 위 같은 위상 캐링턴 셋 → 행성 S 둘 → 축 위 Goal)을 평행 이동(피날레 FRB 행성은 보통 행성).  허리케인·문 = t142j_hz2.py seed 5.
import json, math, os, copy
_s, _l = json.load(open('t142j_g_7.json', encoding='utf-8'))[0]
_F = json.load(open('t142j_fin_pick.json', encoding='utf-8'))['lay']
FIN_V = 197.6
STAR = (958.1, 325.5)  # t142j_star.py: 별/WIN 0.236
SMBH_DPH = float(os.environ.get('SMDPH', 10.0))
# 고른 값 = t142j_hz2.py seed 5(전체 배치에서 퍼즐 이긴 칸 표본 → Goal 95%, 원본 폭풍 2.5%; 다른 표본 100개 94%)
E = (1515.5, 539.2)
HC = (1544.2, 665.8); HSPIN = -1
RAIL = [(1697.4, 619.7), (1708.56, 622.36), (1718.54, 622.48), (1727.35, 620.05), (1734.98, 615.06), (1741.44, 607.54), (1746.72, 597.46), (1750.84, 584.83), (1753.77, 569.66), (1755.53, 551.93), (1756.12, 531.66), (1756.12, 517.66)]  # 문(길 입구) → 2차 베지어 → 끝 구간 정확히 위(피날레 축 x = START.x)
GATE = RAIL[0]
START = (1756.12, 517.66); DX = START[0] - _F['ship'][0]; DY = START[1] - _F['ship'][1]
def _mv(p): return (round(p[0] + DX, 1), round(p[1] + DY, 1))
def base(**kw):
    d = copy.deepcopy({k: v for k, v in _l.items() if k not in ('G', 'GR', 'ref')})
    d['smbh'][0]['phase'] = round(_l['smbh'][0]['phase'] + SMBH_DPH, 1)  # 방치 WIN(L 31~33) 없앰: +6부터 0, 여유 +10
    d['worm'] = [dict(p=tuple(_l['G']), partner=1, off=(0.0, 0.0)), dict(p=E, partner=0, off=(0.0, 0.0))]
    d['storm'] = [dict(p=HC, r=40.0, strong=True, spin=HSPIN)]
    # 피날레 반복 FRB 행성 → 보통 행성 S(2차 바퀴: 파면이 허리케인 구간의 우주선을 뒤로 밀어 속력을 깎음, 피날레 결과엔 거의 무관 — 끔 93.5%)
    fp = [dict(pp, p=_mv(pp['p'])) for pp in _F['planets']]
    if os.environ.get('FINFRB') != '1': fp = [{k: v for k, v in pp.items() if k not in ('ab', 'strong', 'phase')} for pp in fp]
    d['planets'] = d['planets'] + fp
    d['geo'] = d['geo'] + [dict(gg, p=_mv(gg['p'])) for gg in _F['geo']]
    d['ast'] = [dict(a, p=_mv(a['p'])) for a in _F['ast']]
    d['rail'] = [dict(pts=list(RAIL))]
    d['fin'] = dict(p=E, r=40.0, vmax=FIN_V)
    d['star'] = STAR
    d['G'] = _mv(_F['G']); d.update(kw); return d
REF = _l['ref']
SOL = (28, 84, 12, 39, 36)  # 기본 해법(L, a1, N1, gap, N2) — INBOX 2026-12-22 11:00(출발 ≤ 300f): _inb_t120rank.py 좋은 승리 중 띠 최대, 연료 83.3% (옛 432,80,33,74,21)
if __name__ == '__main__':
    print('E', E, 'HC', HC, 'GATE', GATE, 'START', START, 'G', base()['G']); print('RAIL', RAIL)

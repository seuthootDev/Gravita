# T142e Stage 115 배치 2(씬 값과 같게 유지, sim36). 1800x756, max_speed 500.
# 퍼즐 = t142e_g_1.json[0](임시 Goal 자리 = 은하수 길 입구). 피날레(새 무대, t142e_f5): 진입 원 = 길 입구 r FIN_R, 상한 FIN_V
#  → 은하수 길(입구 → 오른쪽 아래, 끝 방향 45°) → 가속 반사판(튕긴 뒤 × 1.2 → 상한으로 잘려 속력 하나) → 혜성 통로 → 행성 S 둘레 U턴 → Goal.
import json, math
_s, _l = json.load(open('t142e_g_1.json', encoding='utf-8'))[0]
ENTRY = tuple(_l['G']); FIN_R = 40.0; FIN_V = 145.0
RAIL = [ENTRY, (1150.0, 405.0), (1230.0, 490.0), (1300.0, 560.0)]
REF2 = dict(p=(1385.0, 645.0), ang=-0.044, len=120.0, boost=True)
PF = dict(p=(1474.7, 215.3), cls=0)
GOAL = (1459.8, 70.7)
# 혜성 셋: 곧은 구간(반사판 뒤) 바깥쪽에 나란한 흐름 둘(길과 옆 거리 ≥ 99, 반사판 끝과 ≥ 32), 우주선과 같은 쪽으로 90 px/s, 맵 밖에서 들어와 맵 밖으로(C20)
_B = (1380.0, 630.0); _U = (0.644, -0.765); _N = (0.765, 0.644); CV = 90.0; _M = 24.0 + 140.0 + 8.0
def _lane(o):
    import math
    c = (_B[0] + _N[0]*o, _B[1] + _N[1]*o); ts = []
    for k, (lo, hi) in enumerate(((-_M, 1800 + _M), (-_M, 756 + _M))):
        ts += [(lo - c[k])/_U[k], (hi - c[k])/_U[k]]
    t0 = max(min(ts[0], ts[1]), min(ts[2], ts[3])); t1 = min(max(ts[0], ts[1]), max(ts[2], ts[3]))
    return (round(c[0] + _U[0]*t0, 2), round(c[1] + _U[1]*t0, 2)), round((t1 - t0)/CV, 3)
def _comets():
    out = []
    for o, phs in ((90.0, (0.0, 0.5)), (150.0, (0.25,))):
        p, per = _lane(o)
        out += [dict(p=p, v=(round(_U[0]*CV, 3), round(_U[1]*CV, 3)), period=per, phase=round(per*ph, 3)) for ph in phs]
    return out
COMETS = _comets()
NEB = dict(p=(110.0, 215.0), r=70.0, strong=True, travel=(0.0, 36.0), phase=0.0)  # 암흑 성운(물리 없음): 출발 자리를 덮고 위아래로 표류
STAR = (1001.4, 601.6)  # 별/WIN 0.268, 별 승리 칸 A·N 여유 4(t142e_star2.py), 기본 해법은 안 먹음
def base(**kw):
    d = {k: v for k, v in _l.items() if k != 'G'}
    d['refl'] = [dict(r) for r in _l['refl']] + [dict(REF2)]
    d['planets'] = [{k: v for k, v in p.items() if k not in ('ab', 'phase')} for p in _l['planets']] + [dict(PF)]  # TGF → 보통 행성 S(능력이 판정에 안 걸림, 끔 = 결과 같음)
    d['clouds'] = [dict(NEB)]
    d['rail'] = [dict(pts=list(RAIL))]
    d['comet'] = [dict(c) for c in COMETS]
    d['fin'] = dict(p=ENTRY, r=FIN_R, vmax=FIN_V)
    if STAR: d['star'] = STAR
    d['G'] = GOAL; d.update(kw); return d

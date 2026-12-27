# T162a 층마다 이어 자라는 붕괴 블랙홀(sim44 lay['collapse']['age0'] = 엔진 CollapseHole.layer_age_seconds[층]) + 층 바뀔 때 삼킨 것 되돌림.
#  사용: python t162a.py obj   — 테스트 씬 T161d_HyperTess(+ props) 기대값 = ReplayRunner OBJ 줄 lage_*.
#  엔진 = 시뮬: zero WIN 300 · late2 COLLAPSE 600(swf 엔진 437 = 출발 전 삼킴, 시뮬은 출발 460으로 셈 — T161a ③) · timeout COLLAPSE 60 · restore WIN 300.
#  층 하나 = run 하나(③-23): 층마다 collapse에 그 층 age0를 넣는다. 프레임 규약 = t157(ef).
import sys
import sim43, sim44, t157, t161d

CODE = t161d.CODE
ef = lambda c, fr: fr - 1 if c in (5, 21) else t157.ef(c, fr)  # 지평선·COLLAPSE = fr − 1(T161a)
MAXF = t161d.MAXF


def with_age(lay, age0):
    lay = dict(lay)
    lay['collapse'] = dict(lay['collapse'], age0=age0)
    return lay


def full(D_, ages, sol2, pull=True, n_room=90):
    """t161d.full과 같고 층마다 age0 = ages[층]."""
    c1 = 254
    o1 = sim44.run(with_age(sim43.main1(D_), ages[0]), [c1 + 1], [c1 + 91], L=0, maxf=MAXF)
    r = [('main1', CODE.get(int(o1['res'][0])), int(o1['fr'][0]), int(o1['pt'][0]), 'swf', int(o1['sw_f'][0]))]
    if int(o1['res'][0]) != 16: return r
    L, a, b = sol2
    lay = sim43.main2(D_, int(o1['pt'][0]))
    if pull: lay = dict(lay, tess=dict(lay['tess'], pull=t161d.PULL))
    lay = with_age(lay, ages[1])
    o = sim44.run(lay, [a], [b], L=L, maxf=MAXF); c2 = int(o['core_f'][0])
    if c2 < 0:
        return r + [('main2', CODE.get(int(o['res'][0])), int(o['fr'][0]), -1, 'swf', int(o['sw_f'][0]))]
    o2 = sim44.run(lay, [a], [b], L=L, A2=[c2 + 1], B2=[c2 + 1 + n_room], maxf=MAXF)
    r.append(('main2', CODE.get(int(o2['res'][0])), int(o2['fr'][0]), int(o2['pt'][0]), 'core', c2, 'swf', int(o2['sw_f'][0])))
    if int(o2['res'][0]) != 16: return r
    lay3 = with_age(sim43.main3(D_, int(o1['pt'][0]), int(o2['pt'][0])), ages[2])
    L3, A3, B3 = t157.MAIN3_SOL
    o3 = sim44.run(lay3, [A3[0]], [B3[0]], L=L3, maxf=MAXF); c = int(o3['res'][0])
    return r + [('main3', CODE.get(c), ef(c, int(o3['fr'][0])), 'swf', int(o3['sw_f'][0]))]


# 되돌림 시험: 블랙홀을 방 B 행성 (4600,2160) 아래 (4600,2420)로, 몸 30 → 300, 방 B hyper 끔(끌림 없음).
CO_R = dict(t161d.CO, p=(4600, 2420), body1=300.0)
D_R = dict(t157.D, base=dict(t157.D['base'], collapse=CO_R))


def obj():
    print('lage_zero  [0,0,0]      ', full(t161d.D, (0, 0, 0), t161d.SOL2))
    print('lage_late2 [0,110,0] L460', full(t161d.D, (0, 110, 0), (460, 460, 460)))
    print('lage_timeout [0,0,119]  ', full(t161d.D, (0, 0, 119), t161d.SOL2))
    print('lage_restore [110,0,0]  ', full(D_R, (110, 0, 0), (0, 266, 356), pull=False))
    print('lage_norestore(ref: room B planet gone in layer 2)')
    D_N = dict(D_R, base=dict(D_R['base'], planets=[D_R['base']['planets'][0]]))
    print('               ', full(D_N, (110, 0, 0), (0, 266, 356), pull=False))


if __name__ == '__main__':
    obj()

# T142d Stage 114 배치(씬 값과 같게 유지, sim36). 1440x756, 박자: 혜성 240f 간격 · 자이언트 제트 240f · 초대질량 고리 360f, max_speed 600.
# 본 맵 1 = 출발 → 혜성 흐름(꼬리 벽) 사이 → 액체질소 서리 → 주황 블랙홀. 방 = 행성 M + 달 둘(M 주기 2초 · L 주기 4초).
# 본 맵 2 = 오렌지 자기장 행성(답 ◆)이 위로 꺾음 → 자이언트 제트 둘 빔 사이 → 초대질량 고리 틈 안 Goal.
# 탐색: t142d_g1(본 맵 1) → t142d_g2(자기장·초대질량·Goal) → t142d_loc(국소) → t142d_jet(제트) → t137h_room NF=20(방) → t142d_join(달 위상 +120f)
#  → t142d_wr(틀린 요소). 확인 = t142d_x.py
import math, json
SHIP = (135.76, 563.34); V0 = (177.98, -22.21)
WB = (0, 0, 1440, 756); VMAX = 600.0
COMET = dict(p=(210.908, -293.84), v=(3.433, 58.46), n=6, phase=7.217)   # 흐름: 같은 길·속도, 4초 간격 위상 차(주기 4n초)
LN2 = dict(p=(506.77, 632.65), cls=0, ab='ice', strong=True)
SMBH = dict(p=(1069.29, 360.98), phase=151.19)
JETS = [{'p': (710.36, 512.75), 'cls': 0, 'ab': 'giant', 'dir': -143.98, 'phase': 2.427}, {'p': (467.78, 313.53), 'cls': 0, 'ab': 'giant', 'dir': 44.76, 'phase': 3.346}]
OH = (786.03, 558.08)
G = (1020.97, 303.61)
MAGP = dict(p=(441.63, 411.77), cls=1, ab='mag', spin=1)   # 답 ◆: 오렌지 자기장 행성
WBELT = dict(p=(336.7, 515.0), size=(169.9, 70.9), ang=119.9)   # 틀린 ●: 오렌지 바람 띠(일반 세기) (t142d_x wr)
WORM = [(321.8, 383.4), (1257.3, 652.5)]   # 틀린 ▲: 오렌지 웜홀 입구·출구 (t142d_x wr)
AST = []       # 본 맵 1 Goal 길 막기(필요하면, tess_goal)
FUEL = 0.8; TESS_FUEL = 1.0
ROOM_P = (4000.0, 0.0)
_S = 120  # 달 위상 shift(프레임, t142d_join)
ROOM = dict(entry=(166.92, 179.11), vel=(139.9, -36.83), pc=(501.96, 316.86), pcls=1,
            moons=[{'cls': 1, 'R': 124.53, 'w': -3.141592653589793, 'ph': 5.29306 + -3.141592653589793*_S/60}, {'cls': 2, 'R': 203.17, 'w': 1.5707963267948966, 'ph': 3.4787 + 1.5707963267948966*_S/60}])
PTS_L = [(468.0, 204.0), (756.0, 300.0), (468.0, 564.0)]    # ● · ▲ · ◆(답) — 방 로컬
ANSWER = 2
STAR = (722.1, 285.7)   # 별/WIN 0.20, 기본 해법은 안 먹음 (t142d_star)


def gl(p): return (ROOM_P[0] + p[0], ROOM_P[1] + p[1])


def comets():
    per = 4.0*COMET['n']
    return [dict(p=COMET['p'], v=COMET['v'], period=per, phase=COMET['phase'] + 4.0*i) for i in range(COMET['n'])]


def base(**kw):
    d = dict(ship=SHIP, v0=V0, wb=WB, vmax=VMAX, fuel=FUEL, planets=[dict(LN2)] + [dict(j) for j in JETS], moons=[], comet=comets(),
             smbh=[dict(SMBH)], ast=[dict(a) for a in AST])
    d.update(kw); return d


def worm():
    return [dict(p=WORM[0], partner=1, off=(0.0, 0.0)), dict(p=WORM[1], partner=0, off=(0.0, 0.0))]


def main2(k=ANSWER, **kw):
    kw.setdefault('G', G); lay = base(**kw)
    if k == 0: lay['wind'] = [dict(WBELT)]
    if k == 1: lay['worm'] = worm()
    if k == 2: lay['planets'] = lay['planets'] + [dict(MAGP)]
    return lay


def main1(oh=None, room=True, **kw):
    lay = base(fuel=TESS_FUEL, **kw)
    tess = dict(hole=[oh or OH], room=None, points=[])
    if room:
        lay['planets'] = lay['planets'] + [dict(p=gl(ROOM['pc']), cls=ROOM['pcls'])]
        lay['moons'] = [dict(c=gl(ROOM['pc']), cls=m['cls'], R=m['R'], w=m['w'], ph=m['ph']) for m in ROOM['moons']]
        tess.update(room=dict(p=ROOM_P, size=(1152, 648), entry=ROOM['entry'], vel=ROOM['vel']), points=[gl(p) for p in PTS_L])
    lay['tess'] = tess
    return lay

# 해법(엔진 export와 같게): 본 맵 1 = 출발 L, 밀기 [L+A1, L+A1+N1) · 방 밀기 = 코어 frame + ROOM_A부터 ROOM_N. 본 맵 2 = 출발 LAUNCH, 밀기 SOL 절대 frame.
TESS_L = 100; TESS_A = 0; TESS_N = 24; TESS_CORE = 255; ROOM_A = 20; ROOM_N = 17   # 코어 255 → 방 밀기 [275, 292), 방 ◆ 띠 N 14~21
LAUNCH = 82; SOL = (168, 199); STAR_LAUNCH = 586; STAR_SOL = (675, 678)   # t142d_pick: 기본 띠 L 22 · A 32 · N 23 / 별 L ≥25 · A ≥25 · N 1~23

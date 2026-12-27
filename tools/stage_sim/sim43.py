# T157 sim43 = sim42 + 이중 테서랙트 층 도우미(엔진 StageBase T157: MAIN1 → 방 A → MAIN2 → 방 B → MAIN3).
#  커널은 sim42 그대로(층마다 frame 0 새 run이라 단일 테서랙트 커널을 층마다 부르면 된다 — 비트까지 sim42와 같음, t157.py eq).
#  D = dict(base=본 맵 배치(ship·v0·wb·planets(방 천체 포함)·G 등), holeA=(x,y), roomA=dict(p,size,entry,vel), pointsA=[(x,y)…](번호 순),
#           elemsA=[{lay 키: [항목]}…], holeB, roomB, pointsB, elemsB, fuel1, fuel2, fuel3)
#  main1(D)       = base + tess([holeA, holeB], roomA, pointsA). INBOX 2026-12-27 15:22 방 순서 자유: 엔진은 층 1부터 두 문 다 열림(중력·코어) →
#                   두 문 중력을 다 넣는다(순서 = 엔진 그룹 순 문 A → 문 B). 코어는 어느 문이든 방 A로 간다 — 반대 순서(문 B 먼저) 길은 시뮬이 따로
#                   재지 않음(t163_order146.py가 A만/A+B 결과 비교로 문 B 길을 센다). 옛 동작(문 B 가속 0) = main1(D, old=True).
#  main2(D, a)    = base + elemsA[a] + tess(holeB, roomB, pointsB), 연료 fuel2. 방 A 블랙홀은 닫힘(그룹에서 빠짐) → 뺀다.
#  main3(D, a, b) = base + elemsA[a] + elemsB[b], tess 없음(= Goal·별 켬), 연료 fuel3.
#  오렌지 요소는 원본 물리(엔진 _orangeify = 그림만). 정거장·별·캡슐은 엔진도 마지막 본 맵(MAIN3)에서만 켜짐.
from sim42 import *  # noqa: F401,F403
import sim42

run = sim42.run


def _add(lay, el):
    lay = dict(lay)
    for key, v in el.items():
        lay[key] = list(lay.get(key, [])) + list(v)
    return lay


def main1(D, old=False):
    holes = [D['holeA']] if old or not D.get('holeB') else [D['holeA'], D['holeB']]
    return dict(D['base'], fuel=D['fuel1'], tess=dict(hole=holes, room=D['roomA'], points=list(D['pointsA'])))


def main2(D, a):
    lay = _add(D['base'], D['elemsA'][a])
    f2 = D.get('fuel2', -1.0)
    return dict(lay, fuel=D['fuel1'] if f2 < 0 else f2, tess=dict(hole=[D['holeB']], room=D['roomB'], points=list(D['pointsB'])))


def main3(D, a, b):
    return dict(_add(_add(D['base'], D['elemsA'][a]), D['elemsB'][b]), fuel=D['fuel3'])


def run_double(D, sol1, sol2, sol3, maxf=7200, **kw):
    """sol = (launch_frame, [A], [B]) 층마다(sol3 = MAIN3 해법). 반환 [(층, 결과 코드, fr, pt, core_f)…] — 포인트를 못 닿으면 그 층에서 끝."""
    out = []
    L, A, B = sol1
    o = run(main1(D), A, B, L=L, maxf=maxf, **kw)
    c, k = int(o['res'][0]), int(o['pt'][0])
    out.append(('main1', c, int(o['fr'][0]), k, int(o['core_f'][0])))
    if c != 16:
        return out
    L, A, B = sol2
    o = run(main2(D, k), A, B, L=L, maxf=maxf, **kw)
    c, kb = int(o['res'][0]), int(o['pt'][0])
    out.append(('main2', c, int(o['fr'][0]), kb, int(o['core_f'][0])))
    if c != 16:
        return out
    L, A, B = sol3
    o = run(main3(D, k, kb), A, B, L=L, maxf=maxf, **kw)
    out.append(('main3', int(o['res'][0]), int(o['fr'][0]), -1, -1))
    return out

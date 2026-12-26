# T161d 초강화 이중 테서랙트(sim44).  사용: python t161d.py obj | scan
#  T157_Tess2 배치(t157.D) + 두 방 hyper + 붕괴 블랙홀(왼쪽 위, 영향권 60 — 본 맵 1·3 길에 안 닿음). 본 맵 2 문 B (560,70)이
#  층 2 frame 0부터 블랙홀 쪽으로 끌림(pull 초, s = min(f/pull_f, 1)²) → 지평선에 닿으면 삼킴. 본 맵 2 해법은 scan으로 찾음.
#  obj = 테스트 씬 T161d_HyperTess 기대값(= ReplayRunner OBJ 줄). 프레임 규약 = t157(ef).
import sys, numpy as np
import sim43, sim44, t157

CODE = {**t157.CODE, 5: 'BLACK_HOLE', 21: 'COLLAPSE'}
ef = t157.ef
MAXF = 7200
PULL = 8.0
CO = dict(p=(80, 60), body0=30.0, body1=60.0, r0=60.0, r1=60.0, s0=1.0e5, s1=1.0e5, limit=120.0)
D = dict(t157.D, base=dict(t157.D['base'], collapse=CO))
NOH = t157.D


def m2(D_, a=0, pull=True):
    lay = sim43.main2(D_, a)
    if pull and 'collapse' in lay:
        lay = dict(lay, tess=dict(lay['tess'], pull=PULL))
    return lay


def layer(lay, L, A, B, A2=None, B2=None):
    o = sim44.run(lay, A, B, L=L, A2=A2, B2=B2, maxf=MAXF)
    return o


def scan():
    lay = m2(D)
    o = layer(lay, 0, [0], [0]); print('idle', CODE.get(int(o['res'][0])), int(o['fr'][0]), 'core', int(o['core_f'][0]), 'swf', int(o['sw_f'][0]))
    A = []; B = []
    for a in range(0, 260, 2):
        for n in range(0, 121, 2):
            A.append(a); B.append(a + n)
    A = np.array(A); B = np.array(B)
    o = layer(lay, 0, A, B)
    hit = np.where(o['core_f'] >= 0)[0]
    print('core hits', len(hit), 'of', len(A))
    for i in hit[:400:5]:
        print(' A', A[i], 'B', B[i], 'core', int(o['core_f'][i]))


SOL2 = (0, 0, 0)  # (L, 밀기 시작, 끝) 본 맵 2 — scan으로 정함


def full(D_, sol2, pull=True, n_room=90):
    """MAIN1(t157 답) → 방 A a0 → MAIN2(sol2 + 방 B 밀기 n_room) → MAIN3(t157)."""
    c1 = 254
    o1 = layer(sim43.main1(D_), 0, [c1 + 1], [c1 + 91]); r = [('main1', CODE.get(int(o1['res'][0])), int(o1['fr'][0]), int(o1['pt'][0]))]
    if int(o1['res'][0]) != 16: return r
    L, a, b = sol2
    lay = m2(D_, int(o1['pt'][0]), pull)
    o = layer(lay, L, [a], [b]); c2 = int(o['core_f'][0])
    if c2 < 0:
        return r + [('main2', CODE.get(int(o['res'][0])), int(o['fr'][0]), -1, 'swf', int(o['sw_f'][0]))]
    o2 = layer(lay, L, [a], [b], [c2 + 1], [c2 + 1 + n_room])
    r.append(('main2', CODE.get(int(o2['res'][0])), int(o2['fr'][0]), int(o2['pt'][0]), 'core', c2, 'swf', int(o2['sw_f'][0])))
    if int(o2['res'][0]) != 16: return r
    lay3 = sim43.main3(D_, int(o1['pt'][0]), int(o2['pt'][0])); lay3 = dict(lay3)
    L3, A3, B3 = t157.MAIN3_SOL
    o3 = layer(lay3, L3, A3, B3); c = int(o3['res'][0])
    return r + [('main3', CODE.get(c), ef(c, int(o3['fr'][0])))]


def old_b(D_, pull=True):
    """T157 옛 tess_solution_b [266,356](문 B가 (560,70)에 있을 때 방 B 밀기 90f) — 끌린 문은 232에 닿아 방 밀기가 늦음."""
    lay = m2(D_, 0, pull); o = layer(lay, 0, [266], [356]); c = int(o['res'][0])
    return ('main2', CODE.get(c), int(o['fr'][0]), 'pt', int(o['pt'][0]), 'core', int(o['core_f'][0]), 'swf', int(o['sw_f'][0]))


def obj():
    print('hyper_answer', full(D, SOL2))
    print('hyper_late (L 460 > swf)', full(D, (460, 460, 460)))
    print('hyper_old_b', old_b(D))
    print('hyper_no_hole', full(NOH, SOL2, pull=False, n_room=90))


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    scan() if a[0] == 'scan' else obj()

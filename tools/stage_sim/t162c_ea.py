# T162c 방 A 포인트 셋 요소(층 2·3에 놓임): [0] ● 초가속 반사판(답) · [1] 강착류 띠 · [2] 붕괴 웜홀(입구 + 출구 A·B·C) — 틀린 둘은 층 1·2 길에서 먼 빈자리(t162c_spots.py),
#  층 3 요소가 들어오면 T162d가 다시 확인. 틀린 요소일 때 층 2 창(참고 — INBOX 12-26 22:45: 필요성 거름은 막지 않음). python t162c_ea.py [save]
import sys, json, copy, numpy as np, warnings, t162c_g as g
warnings.simplefilter('ignore')
D = json.load(open('t162c_L2.json')); l2 = D['l2']
EX = lambda p: dict(p=p, partner=-1, exit=True, hyper=True)
EA = [copy.deepcopy(l2['EA']),
      dict(wind=[dict(p=(1620.0, 680.0), size=[220, 90], ang=90.0, hyper=True)]),
      dict(worm=[dict(p=(1440.0, 820.0), partner=1, off=(48, 0), alt=2, off_b=(48, 0), alt2=3, off_c=(48, 0), per=240, ph=0, hyper=True),
                 EX((1300.0, 860.0)), EX((1420.0, 680.0)), EX((1540.0, 900.0))])]
L, A, N = D['sol2'][:3]; Ls = np.arange(0, 720, 2); AN = g.ANg(l2, 6, 3, 40)
for i, ea in enumerate(EA):
    l = dict(copy.deepcopy(l2), EA=ea); w = g.grid(l, Ls, AN).any(1); q = g.runL(g.lay2(l), L, [(A, N)])
    print('EA', i, list(ea), 'layer2 window', round(float(w.mean()), 3), 'base sol res', int(q['res'][0]), flush=True)
if 'save' in sys.argv:
    D['elemsA'] = EA; json.dump(D, open('t162c_L2.json', 'w'), indent=1); print('saved elemsA')

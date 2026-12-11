# T116d: e2 급유선 선이 마그네타 몸체를 가로지름 → 기준 해법 급유 자리 Q·프레임을 지키며 급유선 각·거리만 바꿔 다시 잼.
#  사용: KEY=e2 GX=84 GY=460 python t116dfix.py   (선이 모든 천체 몸체 + CLR 밖인 것만)
import os, numpy as np, json
import sim29 as S, t116dc as D
from t111g import circ, seg_clear
L0, A1, N1 = 215, 38, 40
o = D.run_L(D.LAY, L0, [A1], [A1 + N1], trace=True)
Fu = np.array([t[4][0] for t in o['tr']]); cf = int(np.diff(Fu).argmax()) + 1
Q = np.array([o['tr'][cf][0][0], o['tr'][cf][1][0]]); print('cf', cf, 'Q', Q.round(1))
t0 = D.LAY['turret'][0]; a0 = t0['aim']; CLR = float(os.environ.get('CLR', 12))
Ls = np.arange(0, 300, int(os.environ.get('LS', 10))); As = np.arange(0, 151, 3); nf = D.nf
inn = (np.arange(1, nf + 1)[None, None, :, None] + np.arange(1, D.N2MAX + 1)[None, None, None, :]) <= nf
res = []
for da in np.arange(-40, 41, 5):
    for d in (150, 200, 250, 300, 350, 400):
        ang = np.radians(a0 + da); bd = np.array([np.cos(ang), np.sin(ang)]); tp = Q - bd*d
        if not (30 < tp[0] < 1122 and 30 < tp[1] < 618): continue
        reach = d + 120; e = tp + bd*reach
        if not seg_clear(tp, e, D.LAY['planets'], margin=CLR): continue
        if any(np.hypot(*(tp - np.asarray(p['p']))) < S.PLANET[p['cls']][0] + S.MGR_MARGIN*(p.get('ab') == 'magnetar') + 30 for p in D.LAY['planets']): continue
        g = 30 + int(round((d - S.TU_BODY)/(S.CAP_SPEED/60))); ph = ((g - cf - L0) % 300)/60
        tk = dict(t0, p=[round(tp[0]), round(tp[1])], aim=round(float(a0 + da), 1), reach=round(reach), phase=round(ph, 4))
        lay = dict(D.LAY, turret=[tk, D.LAY['turret'][1]])
        W1, W2 = D.table(lay, Ls, As); Wv = W2 & ~inn
        r = (int(Wv.sum()), int(W1.sum()), int((W2 & inn).sum()), circ(Wv.any((1, 2, 3)))*(Ls[1] - Ls[0]))
        print(da, d, r, json.dumps(tk), flush=True); res.append((r, tk))

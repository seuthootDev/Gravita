# T120e Stage 80 구조 캡슐 자리 찾기(sim31, t119ez 복사 — resc만 씀). 배치 = t120e_c.json[KEY].
#  shell: WIN 궤적 한 점을 그 절대 프레임에 지나도록 봉인탄 포대(주기 PER2, 위상 맞춤)를 놓고 표를 다시 셈.
#         조건: WIN 비율(봉인 있음/없음) R0~R1, 30% 창 ≥ 60, 잃은 입력의 L에 이기는 A가 남음(피할 수 있음) 비율 ≥ AV.
#  resc : WIN 궤적 한 점 옆 OFF px을 그 절대 프레임에 지나도록 캡슐(행성 M 표면으로 표류)을 놓고 구조 비율을 셈(Q0~Q1).
#  사용: python t119ez.py shell|resc <seed> <초>   env KEY, PER2(360), R0 R1, Q0 Q1, OFF0 OFF1
import os, sys, json, time, numpy as np
import sim31 as S
from t111g import circ, bands
D = json.load(open(os.path.join(os.path.dirname(__file__), 't120e_c.json'), encoding='utf-8'))
KEY = os.environ.get('KEY', 'e27n'); base = D[KEY]
nf = int(round(base['fuel']*60)); PER = 480; Ls = np.arange(0, PER, 10); As = np.arange(0, 201, 4); Ns = np.arange(0, nf + 1)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel(); sh = (len(Ls), len(As), len(Ns))
MAXF = 1500


def table(l, **kw):
    W = np.zeros((len(Ls), len(AA)), bool); R = np.zeros_like(W)
    for i, L in enumerate(Ls):
        o = S.run(l, AA + L, AA + NN + L, L=int(L), maxf=int(L) + MAXF, **kw)
        W[i] = o['res'] == 1; R[i] = o['resc']
    return W.reshape(sh), R.reshape(sh)


def path(l, L, A, N):
    o = S.run(dict(l, G=l['G']), [L + A], [L + A + N], L=L, maxf=L + MAXF, trace=True)
    P = np.array(o['tr'])[:, :2, 0]; fr = int(o['fr'][0])
    return P[:max(fr - L - 1, 1)]


def win30(W):
    cL = W.sum((1, 2)); return circ(cL >= 0.3*cL.max())*10 if cL.max() else 0


if __name__ == '__main__':
    mode, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
    rng = np.random.default_rng(seed); t0 = time.time()
    if mode == 'shell': lay0 = dict(base, turret=[t for t in base['turret'] if t['kind'] != 'shell'])
    elif mode == 'aim': lay0 = dict(base, turret=[dict(t, item='ability_off') if t['kind'] == 'shell' else t for t in base['turret']])
    else: lay0 = dict(base, rescue=[])
    W0, _ = table(lay0); n0 = int(W0.sum()); idx = np.argwhere(W0)
    print('base WIN', n0, 'win30', win30(W0), flush=True)
    pM = np.asarray(base['planets'][0]['p'], float); bM = S.PLANET[base['planets'][0]['cls']][0]
    R0, R1 = float(os.environ.get('R0', 0.6)), float(os.environ.get('R1', 0.88)); AV = float(os.environ.get('AV', 0.8))
    Q0, Q1 = float(os.environ.get('Q0', 0.04)), float(os.environ.get('Q1', 0.2))
    out = []
    while time.time() - t0 < secs:
        li, ai, ni = idx[rng.integers(len(idx))]; L, A, N = int(Ls[li]), int(As[ai]), int(Ns[ni])
        P = path(lay0, L, A, N)
        if len(P) < 30: continue
        j = int(rng.integers(5, len(P) - 3)); q = P[j]; tv = P[j + 1] - P[j - 1]; tv = tv/(np.hypot(*tv) + 1e-9); nv = np.array([-tv[1], tv[0]])
        F = L + j  # 절대 프레임(P[0] = 프레임 L 끝 자리)
        if mode == 'aim':
            per = int(rng.choice([180, 360])); t0_ = [t for t in base['turret'] if t['kind'] == 'shell'][0]; tp = np.asarray(t0_['p'], float)
            d_ = q - tp; fd = float(np.hypot(*d_))
            if fd < 40 or fd > 420: continue
            ang = np.arctan2(d_[1], d_[0])
            g = S.SHELL_WARN + (fd - S.TU_BODY)*60/S.SHELL_SPEED; ph = int(round(g - F)) % per
            reach = round(fd + float(rng.uniform(30, 140)), 1)
            if reach - S.TU_BODY >= S.SHELL_SPEED*(per - S.SHELL_WARN)/60: continue
            t_ = dict(t0_, aim=round(float(np.degrees(ang)), 1), reach=reach, period=per, phase=round(ph/60, 4))
            l2 = dict(base, turret=[t if t['kind'] != 'shell' else t_ for t in base['turret']])
            W, _ = table(l2); r = W.sum()/n0; w3 = win30(W)
            lost = W0 & ~W; lostL = lost.any((1, 2)); av = float((lostL & W.any((1, 2))).sum()/max(lostL.sum(), 1))
            if R0 <= r <= R1 and w3 >= 60 and av >= AV:
                print('AIM', round(float(r), 3), 'win30', w3, 'avoid', round(av, 2), 'lostL', [int(x) for x in Ls[lostL]], 'A', bands(As[W.any((0, 2))], 4), json.dumps(t_), flush=True)
        elif mode == 'shell':
            per = int(os.environ.get('PER2', 360))
            ang = np.arctan2(*(nv*rng.choice([-1, 1]))[::-1]) + rng.uniform(-0.7, 0.7); sd = np.array([np.cos(ang), np.sin(ang)])
            fd = float(rng.uniform(80, 240)); tp = q - sd*fd
            if not (40 < tp[0] < 1110 and 40 < tp[1] < 608): continue
            if any(np.hypot(*(tp - np.asarray(p['p']))) < S.PLANET[p['cls']][0] + 60 for p in base['planets']): continue
            if any(np.hypot(*(tp - np.asarray(t['p']))) < 60 for t in lay0['turret']) or np.hypot(*(tp - np.asarray(base['G']))) < 80 or np.hypot(*(tp - np.asarray(base['ship']))) < 80: continue
            g = S.SHELL_WARN + (fd - S.TU_BODY)*60/S.SHELL_SPEED; ph = int(round(g - F)) % per
            t_ = dict(p=[round(float(tp[0])), round(float(tp[1]))], kind='shell', aim=round(float(np.degrees(ang)), 1), reach=round(fd + float(rng.uniform(40, 140)), 1),
                      period=per, phase=round(ph/60, 4))
            l2 = dict(lay0, turret=lay0['turret'] + [t_])
            ok = True
            for L_ in range(0, PER, 30):
                if int(S.run(l2, [0], [0], L=L_, maxf=L_ + 2400)['res'][0]) in (0, 1): ok = False; break
            if not ok: continue
            W, _ = table(l2); r = W.sum()/n0; w3 = win30(W)
            lost = W0 & ~W; lostL = lost.any((1, 2)); av = float((lostL & W.any((1, 2))).sum()/max(lostL.sum(), 1))
            if R0 <= r <= R1 and w3 >= 60 and av >= AV:
                print('SHELL', round(float(r), 3), 'win30', w3, 'avoid', round(av, 2), 'lostL', [int(x) for x in Ls[lostL]], 'A', bands(As[W.any((0, 2))], 4), json.dumps(t_), flush=True)
        else:
            off = float(rng.uniform(float(os.environ.get('OFF0', 15)), float(os.environ.get('OFF1', 60))))*rng.choice([-1, 1])
            qc = q + nv*off; dv = pM - qc; dist = float(np.hypot(*dv))
            if dist < bM + 30: continue
            dv = dv/dist; dt = S.RESCUE_SPEED*F/60.0; cp0 = qc - dv*dt
            if not (40 < cp0[0] < 1110 and 40 < cp0[1] < 608): continue
            if any(np.hypot(*(cp0 - np.asarray(p['p']))) < S.PLANET[p['cls']][0] + 30 for p in base['planets']): continue
            rc = dict(p=[round(float(cp0[0]), 1), round(float(cp0[1]), 1)], ang=round(float(np.degrees(np.arctan2(dv[1], dv[0]))), 1), len=round(dist + dt - bM, 1))
            W, R = table(dict(lay0, rescue=[rc])); q_ = R.sum()/max(W.sum(), 1)
            if Q0 <= q_ <= Q1 and W.sum() >= 0.95*n0:
                NNg = np.broadcast_to(Ns, sh)
                print('RESC', round(float(q_), 3), int(R.sum()), 'WIN', int(W.sum()), 'N', round(float(NNg[R].mean()), 1), round(float(NNg[W & ~R].mean()), 1),
                      'L', [int(x) for x in Ls[R.any((1, 2))]], 'A', bands(As[R.any((0, 2))], 4), 'src', L, A, N, j, json.dumps(rc), flush=True)
    print('time', round(time.time() - t0, 1))

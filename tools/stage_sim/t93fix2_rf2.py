# INBOX 93: 반사판 하나(중심 극좌표 d,th + 방향 phi 자유) — 우회 수 최저 찾기
import sys, time, numpy as np, t93fix2_lay as Y, t93fix_loc as Q, t132c_lay as T
G = np.array(Y.S['G'], float); t0 = time.time(); res = []
dists = [float(v) for v in sys.argv[1].split(',')]; ths = [int(v) for v in sys.argv[2].split(',')]; lens = [float(v) for v in sys.argv[3].split(',')]
for d in dists:
    for th in ths:
        for ph in range(0, 180, 15):
            for ln in lens:
                if time.time()-t0 > 270: break
                t = np.radians(th); p = G + d*np.array([np.cos(t), np.sin(t)])
                Y.setup(None, {'refl': [{'p': [round(p[0]), round(p[1])], 'ang': float(np.radians(ph)), 'len': ln}]}); sc = Q.shortcut(Y.S)
                res.append((sc, d, th, ph, ln))
res.sort(); print(res[:12], len(res), round(time.time()-t0))

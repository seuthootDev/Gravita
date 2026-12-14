# INBOX 93 바늘: 속도 상한(max_speed)을 낮추면 태양 근점에서 속도가 잘려 떠나기 길이 n1 차가 지워지는지 — 배치 JSON × vmax
import sys, json, time, t132c_lay as T, t93fix_loc as Q, t93fix_full as F
s = json.loads(sys.argv[1]); t0 = time.time()
for vm in map(float, sys.argv[2].split(',')):
    Q.setl(s); n6, mx, best = F.ev(tuple(s['E']), lay_kw=dict(G=T.G, pm=T.PM, vmax=vm))
    print('vmax', vm, 'run>=6', n6, 'max', mx, 'cells', len(best), round(time.time()-t0), flush=True)

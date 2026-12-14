# INBOX 93 (다)+(라): 배치 평가 — 우회 수(shortcut) + F.ev(run>=6 칸, 최장)
import sys, json, time, t93fix2_lay as Y, t93fix_loc as Q, t93fix_full as F, t132c_lay as T
s = json.loads(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] != '-' else Y.S
Y.setup(s, json.loads(sys.argv[2]) if len(sys.argv) > 2 else None)
t0 = time.time(); sc = Q.shortcut(s); print('shortcut', sc, round(time.time()-t0), flush=True)
n6, mx, b = F.ev(tuple(s['E']), lay_kw=dict(G=T.G, pm=T.PM)); print('n6', n6, 'max', mx, 'cells', len(b), round(time.time()-t0))

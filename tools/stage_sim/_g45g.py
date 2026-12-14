# INBOX 17:50 Stage 45: 출구 후보 훑기 — python _g45g.py <ox,..> <oy,..> → 피날레 Goal 비율 · 퍼즐 새 WIN(기본·약화) · 잃은 WIN
import sys, numpy as np, t45w as W, t96y45 as Y, time
t = time.time(); e = Y.E()
for ox in map(int, sys.argv[1].split(',')):
    for oy in map(int, sys.argv[2].split(',')):
        q = dict(W.P_FIN, ox=ox, oy=oy, rx=ox - 35, ry=oy + 95, xe=ox - 25, Y=oy + 85, gy=oy + 65)
        c = W.mk(q); r = (Y.run(c, e)['res'] == 1).mean(); p = Y.puzzle(c)
        print(ox, oy, round(r, 4), p['old']['new_win'], p['item']['new_win'], p['old']['lost_win'], p['item']['lost_win'], '%.0fs' % (time.time() - t), flush=True)

# T152h 넷째 바퀴: a1 줄무늬(밀기 2 절대 시작 고정) 위 해법들의 띠 — 별 해법 후보 무리 찾기
import json, time, numpy as np, t152h_g as h, t152h_fast as F, t152c_g as g
o, l, S = json.load(open('t152h_b7.json'))[0]; L = 1956; t0 = time.time(); out = []
for a1 in range(0, 58, 2):
    for n1 in (12, 14, 16, 17):
        best = None
        for a2 in range(66, 96):
            s = [L, a1, n1, a2 - a1 - n1, 40]
            if s[3] < 0: continue
            if F.run(l, *[[v] for v in s], maxf=1000)['res'][0] != 1: continue
            b = g.bands(l, s); m = min(b[:4] + [b[4] + 4])
            if best is None or m > best[0]: best = (m, s, b)
        if best: out.append(best); print(best, flush=True)
print(round(time.time() - t0)); json.dump(out, open('_t152h_s4.json', 'w'))

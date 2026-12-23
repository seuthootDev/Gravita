# T152i 마감: 테서랙트 해법 본 맵 1 N 바늘(엔진 robust N0 2f) → (A, N)별 방 밀기 길이 승리 줄
import sys, json, numpy as np
sys.argv = ['x', 't152i_c4.json', 'pick']
import t152i_join as J
R = json.load(open('t152i_room.json'))[0]; s = R['S']
T = J.ptab(R); np.save('_t152i_T.npy', T)
W, C, F, AS, NS = J.W, J.C, J.F, J.AS, J.NS
for a in range(30, 56, 2):
    ai = list(AS).index(a); out = []
    for ni, n in enumerate(NS):
        if not W[87, ai, ni] or n < 38 or n > 62: continue
        row = (T[(C[87, ai, ni] + s) % 240] == 2) & (J.Ns <= F[87, ai, ni]); ks = np.nonzero(row[1:])[0] + 1
        out.append(f"{n}:{ks.min()}-{ks.max()}" if len(ks) else f"{n}:-")
    print('A', a, ' '.join(out))

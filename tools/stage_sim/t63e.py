# T63 셋째 추진 탐색: 요정에서 떠나는 둘째 추진(A2, len2) 뒤, 태양에 다가가며 셋째 추진(A3, len3)으로 스침 깊이를 맞춘다.
# 각 (A2, len2)마다 WIN인 (A3, len3) 수, A3별 len3 연속 폭 최대를 출력.
# python t63e.py <줄> <DY> <gx,gy> <B1> <A2목록> <len2목록> [fuel] [jsonl]
import sys, json, time, numpy as np
import sim14 as S, t63c


def run3(l, b1, a2, n2, a3s, maxlen, maxf=1800, **kw):
    A3 = np.array([a for a in a3s for _ in range(1, maxlen + 1)]); L3 = np.array([k for _ in a3s for k in range(1, maxlen + 1)])
    n = len(A3)
    o = S.run(l, np.zeros(n, int), np.full(n, b1), L=0, A2=np.full(n, a2), B2=np.full(n, a2 + n2), A3=A3, B3=A3 + L3, maxf=maxf, **kw)
    return A3, L3, o


def runs(v):
    best = cur = 0
    for x in v:
        cur = cur + 1 if x else 0; best = max(best, cur)
    return best


if __name__ == '__main__':
    line = int(sys.argv[1]); dy = int(sys.argv[2]); G = tuple(int(v) for v in sys.argv[3].split(',')); b1 = int(sys.argv[4])
    a2s = [int(x) for x in sys.argv[5].split(',')]; n2s = [int(x) for x in sys.argv[6].split(',')]
    path = sys.argv[8] if len(sys.argv) > 8 else t63c.DEF
    l = t63c.lay(line, dy, path=path); l['G'] = G
    if len(sys.argv) > 7 and sys.argv[7] != '-': l['fuel'] = float(sys.argv[7])
    F = int(round(l['fuel'] * 60)); t0 = time.time()
    for a2 in a2s:
        for n2 in n2s:
            a3s = list(range(a2 + n2 + 10, a2 + n2 + 400, 6))
            A3, L3, o = run3(l, b1, a2, n2, a3s, F)
            W = o['res'] == 1
            per = [runs(W[A3 == a]) for a in a3s]; wa = [a for a, p in zip(a3s, per) if p > 0]
            codes = {int(k): int((o['res'] == k).sum()) for k in np.unique(o['res'])}
            print(f'A2 {a2} n2 {n2}: WIN {int(W.sum())} A3 {wa[0] if wa else "-"}..{wa[-1] if wa else "-"} ({len(wa)}) maxlen3 {max(per)} codes {codes} {time.time()-t0:.0f}s', flush=True)

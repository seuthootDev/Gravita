# T62 배치 탐색 2: t62s + 아이템 지름길을 처음부터 거른다(남은 30 보상: 중력 약화·제거·역중력, 태양 또는 요정에).
# 지름길 = 아이템 WIN 키(B1, A2)의 A2 연속 폭 최대 >= 2 x 기본, 또는 아이템 WIN 키의 60% 이상이 끝까지 꾹 WIN
#          (둘째 추진 길이 판단이 사라짐) 이면서 아이템 A2 폭 >= 기본의 0.5.
# python t62s2.py <seed> <count> <out.jsonl>
import sys, json, time, numpy as np
import t62s
from t62s import grid, arrival, gen, NA, CX, CY

ITEMS = [(w, it) for w in ('sun', 'sprite') for it in ('gravity_down', 'gravity_off', 'gravity_invert')]


def a2run(W, B1, A2):
    best = 0
    for b in np.unique(B1[W]):
        a = np.unique(A2[W & (B1 == b)]); cur = 1; bb = 1
        for i in range(1, len(a)):
            cur = cur + 1 if a[i] - a[i - 1] == NA else 1; bb = max(bb, cur)
        best = max(best, bb * NA)
    return best


def holdfrac(W, B1, A2, Ln):
    key = B1 * 100000 + A2; wk = np.unique(key[W])
    if len(wk) == 0: return 0.0
    return float(np.mean([(W & (key == k) & (Ln == 999)).any() for k in wk]))


def evaluate2(lay):
    base = t62s.evaluate(lay, top=6)
    if not base: return []
    F = int(round(lay['fuel'] * 60)); B1, A2, Ln = grid(F)
    cells = [int(np.nonzero((CX == b['G'][0]) & (CY == b['G'][1]))[0][0]) for b in base]
    out = []
    for w, it in ITEMS:
        l2 = dict(lay, sun=[dict(lay['sun'][0], item=it)]) if w == 'sun' else dict(lay, planets=[dict(lay['planets'][0], item=it)])
        arr, _ = arrival(l2, B1, A2, Ln)
        for b, c in zip(base, cells):
            Wi = arr[c] < 10 ** 9
            if Wi.sum() < 10: continue
            ir = a2run(Wi, B1, A2); hf = holdfrac(Wi, B1, A2, Ln)
            if ir >= 2 * b['a2run'] or (hf >= 0.6 and ir >= 0.5 * b['a2run']):
                out.append(dict(b, item=w + ' ' + it, ir=ir, hf=round(hf, 2), inwin=int(Wi.sum())))
    return out


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); out = sys.argv[3]
    rng = np.random.default_rng(seed); t0 = time.time()
    for i in range(cnt):
        lay = gen(rng); r = evaluate2(lay)
        if r:
            line = json.dumps(dict(lay=lay, best=r))
            print('HIT', line, flush=True)
            with open(out, 'a') as fh: fh.write(line + '\n')
        if time.time() - t0 > 270: break
    print('done', i + 1, round(time.time() - t0, 1), 's', flush=True)

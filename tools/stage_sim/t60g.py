# T60 국소 탐색: 기준 배치 주변을 흔들어 "머물면 HEAT가 빨리 온다 + 둘째 바퀴 창이 넓다"를 찾는다.
# 점수(B1마다, 둘째 추진은 끝까지): 첫 창(A2 > B1 + 20)의 길이, 늦은 WIN(A2 > LATE) 수, 둘째 추진 없을 때 HEAT 프레임.
# python t60g.py <seed> <count> "<base lay>"
import sys, json, numpy as np, sim14 as S, t60s as T
LATE = 400


def score(lay):
    F = int(round(lay['fuel'] * 60)); A2s = np.arange(0, 700, 3); out = []
    for b in range(0, F + 1, 2):
        n = len(A2s); A = np.maximum(A2s, b)
        o = S.run(lay, np.zeros(n, int), np.full(n, b), A2=A, B2=np.full(n, 99999), maxf=1300)
        W = o['res'] == 1; z = S.run(lay, [0], [b], maxf=1300)
        w = W & (A2s > b + 20); best = cur = 0; st = None
        for i in range(n):
            cur = cur + 1 if w[i] and A2s[i] <= LATE else 0
            if cur > best: best = cur; st = A2s[i - cur + 1]
        out.append(dict(b=b, win=best * 3, st=None if st is None else int(st), late=int((W & (A2s > LATE)).sum()),
                        hold=bool(W[0]), noP2=(int(z['res'][0]), int(z['fr'][0]))))
    good = [r for r in out if r['win'] >= 45]
    sc = sum(min(r['win'], 90) for r in good) - 3 * sum(r['late'] for r in out) - 30 * sum(r['hold'] for r in out) \
        - 20 * sum(r['noP2'][0] != 8 for r in good)
    return sc, out


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); base = eval(sys.argv[3]); rng = np.random.default_rng(seed)
    for k in range(cnt):
        lay = json.loads(json.dumps(base))
        if k:
            lay['ship'] = (base['ship'][0] + int(rng.integers(-20, 21)), base['ship'][1] + int(rng.integers(-20, 21)))
            lay['v0'] = (base['v0'][0] + int(rng.integers(-15, 16)), base['v0'][1] + int(rng.integers(-15, 16)))
            lay['fuel'] = round(float(np.clip(base['fuel'] + rng.uniform(-0.06, 0.06), 0.1, 0.4)), 2)
            if rng.random() < 0.5: lay['G'] = (base['G'][0] + int(rng.integers(-30, 31)), base['G'][1] + int(rng.integers(-30, 31)))
        sc, out = score(lay)
        print(round(sc), json.dumps(lay), [(r['b'], r['win'], r['st'], r['late'], r['noP2']) for r in out if r['win'] >= 45], flush=True)

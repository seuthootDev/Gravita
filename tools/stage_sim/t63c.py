# T63 Stage 35 정밀 표: 후보 배치(t63_c.jsonl 줄) + DY 이동, Goal 후보 여러 개를 한 번의 궤적으로 잰다.
# 입력 1프레임 B1 x A2(2프레임) x 둘째 길이 1..F + 999. WIN = 살아 있는 동안 Goal 중심 거리 < 44(26 + Reach 18) 첫 도달.
# python t63c.py <줄> <DY> "<gx,gy;gx,gy;...>" [B1목록] [item_target item]
import sys, os, json, numpy as np
import sim14 as S

DEF = 't63_c.jsonl'


def lay(line, dy, item=None, target=None, path=DEF):
    l = json.loads(open(path).readlines()[line])['lay']; sh = lambda p: (p[0], p[1] + dy)
    l['ship'] = sh(l['ship']); l['planets'][0]['p'] = sh(l['planets'][0]['p']); l['sun'][0]['p'] = sh(l['sun'][0]['p'])
    for s in l.get('storm', []): s['p'] = sh(s['p'])
    if os.environ.get('VMAX'): l['vmax'] = float(os.environ['VMAX'])
    if item and target == 'sun': l['sun'][0]['item'] = item
    if item and target == 'sprite': l['planets'][0]['item'] = item
    return l


def table(l, goals, b1s, a2s=range(60, 640, 2), maxf=1800, **kw):
    F = int(round(l['fuel'] * 60)); lens = list(range(1, F + 1)) + [999]
    out = []
    for b1 in b1s:
        A2 = np.array([a for a in a2s for _ in lens]); Ln = np.array([n for _ in a2s for n in lens]); n = len(A2)
        o = S.run(dict(l, G=None), np.zeros(n, int), np.full(n, b1), L=0, A2=A2, B2=A2 + Ln, maxf=maxf, trace=True, **kw)
        T = len(o['tr']); dead = np.where(o['fr'] > 0, o['fr'] - 1, T)
        arr = np.full((len(goals), n), 10 ** 9); fuel = np.zeros((len(goals), n))
        for t in range(T):
            x, y, _, _, fu = o['tr'][t]; a = t < dead
            for g, (gx, gy) in enumerate(goals):
                h = a & (arr[g] == 10 ** 9) & (np.hypot(x - gx, y - gy) < 44)
                arr[g][h] = t; fuel[g][h] = fu[h]
        o['tr'] = None
        out.append((b1, A2, Ln, arr, fuel, o))
    return out


def runs(v):
    out = []; s = None
    for i, x in enumerate(v):
        if x and s is None: s = i
        if not x and s is not None: out.append((s, i - 1)); s = None
    if s is not None: out.append((s, len(v) - 1))
    return out


if __name__ == '__main__':
    line = int(sys.argv[1]); dy = int(sys.argv[2]); goals = [tuple(int(v) for v in g.split(',')) for g in sys.argv[3].split(';')]
    b1s = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else [16, 20, 24, 27]
    tgt, item = (sys.argv[5], sys.argv[6]) if len(sys.argv) > 6 else (None, None)
    kw = {}
    if tgt == 'ability': kw['ability_on'] = False; tgt = None
    l = lay(line, dy, item, tgt)
    for b1, A2, Ln, arr, fuel, o in table(l, goals, b1s, **kw):
        for g, gg in enumerate(goals):
            W = arr[g] < 10 ** 9; a2u = np.unique(A2); anyw = np.array([W[A2 == a].any() for a in a2u])
            rr = [(int(a2u[s]), int(a2u[e])) for s, e in runs(anyw)]
            used = 1 - fuel[g][W] / l['fuel']
            print(f'B1 {b1} G{gg}: WIN {int(W.sum())} hold {int((W & (Ln == 999)).sum())} runs {rr} used70-95 {((used>=.7)&(used<=.95)).mean():.2f} tmax {int(arr[g][W].max()) if W.any() else 0}')

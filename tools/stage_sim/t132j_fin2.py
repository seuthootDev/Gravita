# T132j 피날레 2: 블랙홀(왼쪽 아래) U자 → 바닥 바람 띠(오른쪽으로) → 오른쪽 아래 웜홀 → 오른쪽 위 출구 → Goal. 우회 검사 포함.
# python t132j_fin2.py <seed> <secs>
import sys, json, time, copy, numpy as np, sim33, t132j_lay as T
from t132j_lay import U
l0 = json.load(open('t132j_c2.json'))[0][1]; ent = np.load('_t132j_ent.npy'); G0 = np.array(l0['G'])
def run1(l, e, trace=False, maxf=1500):
    m = copy.deepcopy(l); m['ship'] = (float(e[1]), float(e[2])); m['v0'] = (float(e[3]), float(e[4])); L = int(e[0])
    return sim33.run(m, [L], [L], L=L, maxf=L + maxf, trace=trace)
def gen(r):
    l = copy.deepcopy(l0); l['fin'] = dict(p=tuple(G0), r=60.0)
    l['bh'] = [l['bh'][0], (U(r, 250, 650), U(r, 560, 720))]
    l['wind'] = [dict(p=(U(r, 700, 1300), U(r, 640, 730)), size=(round(U(r, 300, 700)), round(U(r, 60, 140))), ang=round(U(r, -15, 10), 2), acc=round(U(r, 150, 400)))]
    W2 = np.array([U(r, 1450, 1850), U(r, 80, 330)])
    l['worm'] = [dict(p=(U(r, 1300, 1800), U(r, 480, 700)), partner=1, off=(0.0, 0.0), r=round(U(r, 30, 60), 1)), dict(p=tuple(map(float, W2)), partner=0, off=(0.0, 0.0))]
    l['G'] = tuple(map(float, W2 + np.array([U(r, -120, 120), U(r, -120, 120)])))
    return l
def score(l, es):
    ok = 0; fr = []
    for e in es:
        q = run1(l, e); ok += int(q['res'][0] == 1); fr.append(int(q['fr'][0]) - int(e[0]))
    return ok/len(es), float(np.median(fr))
def bypass(l):
    LS, AS, NS, R, Q = T.grid(l, 6, 6, 2); W = R == 1; FF = np.array([q['fin_f'] for q in Q]).reshape(W.shape)
    idle = sum(int(sim33.run(l, [L], [L], L=L, maxf=L + 2400)['res'][0] == 1) for L in range(0, 480, 6))
    return int((W & (FF < 0)).sum()), idle, int(W.sum())
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; n = 0; sub = ent[::5]
    while time.time() - t0 < secs:
        l = gen(r); n += 1; s, f = score(l, sub)
        if s < 0.5: continue
        s, f = score(l, ent); bp, idle, w = bypass(l)
        print(round(s, 3), f, 'bypass', bp, 'idle', idle, 'W', w, flush=True)
        if bp == 0 and idle == 0:
            best.append(({'ok': s, 'frames': f}, l)); best.sort(key=lambda o: -o[0]['ok']); json.dump(best[:10], open(f't132j_fin2_{seed}.json', 'w'), default=float)
    print('tries', n, 'kept', len(best), round(time.time() - t0))

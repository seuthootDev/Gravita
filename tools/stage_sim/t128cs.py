# T128c 폭풍 붙이기: t128c HIT 배치의 이기는 길(L 0) 위에 설치탄 플라즈마 폭풍(주기 PER 480, 켜짐 240f)을 둔다.
#  폭풍 자리 = 이기는 run 거의 전부가 지나는 곳(자기장 앞, 출발에서 떨어짐). 포대 = 길 옆에서 쏨(몸체가 길을 안 막음).
#  출력: 폭풍 r·자리·포대, L(10 간격)마다 WIN 수 → 출발 창 비율. 사용: python t128cs.py <HIT 파일> <i> [seed]
import sys, json, numpy as np, sim33, t128c
PER = 480


def win_runs(lay, As=range(0, 61, 3)):
    F = int(round(lay['fuel']*60)); Ns = np.arange(1, F+1)
    AA, NN = [g.ravel() for g in np.meshgrid(np.array(list(As)), Ns, indexing='ij')]
    o = sim33.run(lay, AA, AA+NN, L=0, maxf=1100, trace=True)
    w = np.where(o['res'] == 1)[0]
    xs = np.array([t[0] for t in o['tr']]); ys = np.array([t[1] for t in o['tr']])
    return AA, NN, o, w, xs, ys


def place(lay, el, rng, tries=400):
    AA, NN, o, w, xs, ys = win_runs(lay)
    pm = np.array(el['p']); ship = np.array(lay['ship']); best = None
    for _ in range(tries):
        e = rng.choice(w); t = int(rng.integers(20, max(21, min(o['fr'][e], 400))))
        q = np.array([xs[t, e], ys[t, e]]); r = float(rng.uniform(30, 48)); hz = r*sim33.HB + sim33.HULL_R
        if np.hypot(*(q-ship)) < r + 90 or np.hypot(*(q-pm)) < r + 60 or np.hypot(*(q-np.array(lay['G']))) < r + 60: continue
        hit = np.zeros(len(w), bool); tt = []
        for i, e2 in enumerate(w):
            n = o['fr'][e2]; d = np.hypot(xs[:n, e2]-q[0], ys[:n, e2]-q[1]); k = np.where(d < hz)[0]
            if len(k): hit[i] = True; tt.append(k[0])
        cov = hit.mean()
        if cov < 0.97: continue
        spread = np.percentile(tt, 90) - np.percentile(tt, 10)
        s = cov - spread/400
        if best is None or s > best[0]: best = (s, q, r, cov, spread, int(np.median(tt)))
    return best


def turret_for(lay, el, q, rng):
    """길 옆에서 오는 포대(몸체가 이기는 길·자기장 행성에서 멀리)."""
    AA, NN, o, w, xs, ys = win_runs(lay)
    pts = np.stack([np.concatenate([xs[:o['fr'][e], e] for e in w]), np.concatenate([ys[:o['fr'][e], e] for e in w])], 1)[::7]
    for _ in range(300):
        ang = rng.uniform(0, 2*np.pi); reach = rng.uniform(150, 280); d = np.array([np.cos(ang), np.sin(ang)]); tp = q - d*reach
        if not (40 < tp[0] < 1112 and 40 < tp[1] < 608): continue
        if np.hypot(*(pts - tp).T).min() < 70 or np.hypot(*(tp - np.array(el['p']))) < 110 or np.hypot(*(tp - np.array(lay['ship']))) < 90: continue
        return dict(p=(round(float(tp[0]), 1), round(float(tp[1]), 1)), kind='deploy', aim=round(float(np.degrees(ang)), 1), reach=round(float(reach), 1),
                    period=PER, phase=0.0)
    return None


def ltable(lay, Ls=range(0, PER, 10), As=range(0, 61, 3)):
    F = int(round(lay['fuel']*60)); Ns = np.arange(1, F+1)
    AA, NN = [g.ravel() for g in np.meshgrid(np.array(list(As)), Ns, indexing='ij')]
    out = []; idle = set()
    for L in Ls:
        o = sim33.run(lay, np.r_[0, L+AA], np.r_[0, L+AA+NN], L=L, maxf=L+1100)
        out.append(int((o['res'][1:] == 1).sum())); idle.add(int(o['res'][0]))
    return np.array(out), idle


if __name__ == '__main__':
    lines = [l for l in open(sys.argv[1], encoding='utf-8') if l.startswith('HIT')]
    d = json.loads(lines[int(sys.argv[2])][lines[int(sys.argv[2])].index('{'):])
    rng = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 0)
    lay = t128c.with_el(dict(d['lay'], G=tuple(d['G'])), d['el'])
    b = place(lay, d['el'], rng)
    if not b: print('no storm spot'); sys.exit()
    s, q, r, cov, spread, tm = b
    print('storm q (%.1f,%.1f) r %.0f cov %.2f spread %.0f t_med %d' % (q[0], q[1], r, cov, spread, tm))
    tu = turret_for(lay, d['el'], q, rng)
    if not tu: print('no turret'); sys.exit()
    tu['dep'] = dict(kind='storm', r=round(r)); lay2 = dict(lay, turret=[tu])
    t, idle = ltable(lay2); base = ltable(lay, Ls=[0])[0][0]
    print('turret', json.dumps(tu)); print('static win', base, 'idle', idle)
    print('L win', ' '.join(str(x) for x in t)); print('window %.2f' % (t > 0.1*base).mean())

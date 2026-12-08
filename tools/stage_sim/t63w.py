# T63 Stage 35 탐색 4: 요정 급유 궤도 -> (가까운) 웜홀 입구 -> (멀리, 태양 곁) 출구 -> 태양 스침 -> Goal. 큰 맵 1728x756.
# 웜홀이 요정-태양 거리를 없애 길이 폭을 지킨다(t63s/t63g/t63e: 영향권 안 겹침이면 길이 폭 1~3프레임).
# 1) 태양 없이 요정 출구 직선(t63g.sprite_exits) -> 입구 E 후보(40px 격자, 요정 영향권 밖 + 60): 직선이 E 반경 40 안을 지나는 입력 수.
# 2) 출구 X는 태양 중심에서 DX 거리, 태양은 입구 도착 속도 평균 방향으로 충돌 매개변수 b(120~240)만큼 비켜 놓는다.
# 3) t63s.arrival(웜홀 포함, lag 1)로 Goal 칸 평가: 능력 끔·웜홀 끔 WIN <= 5%, 방치·중력 끔 0, 꾹 <= 0.35, 스침 80%+, mlen.
# python t63w.py <seed> <count> <out.jsonl>
import sys, os, json, time, numpy as np
import sim14 as S
import t63s, t63g, t63r
W_, H_ = 1728, 756; SUN_R = 340


def pick_entry(lay, st, B1, A2, Ln):
    v = np.nonzero(~np.isnan(st[:, 0]))[0]; s = st[v]
    spr = lay['planets'][0]['p']; sr = S.PLANET[lay['planets'][0]['cls']][1]
    gx, gy = np.meshgrid(np.arange(80, W_ - 79, 40), np.arange(80, H_ - 79, 40)); px = gx.ravel().astype(float); py = gy.ravel().astype(float)
    d0 = np.hypot(px - spr[0], py - spr[1]); k = (d0 > sr + 50) & (d0 < sr + 220) & ~((px < 400) & (py < 140)); px = px[k]; py = py[k]
    tc, d = t63g.closest(s[:, 0], s[:, 1], s[:, 2], s[:, 3], px, py)
    hit = (d < 36) & (tc > 0) & (tc < 4.0)
    # 다양성: 서로 다른 A2 수 x 길이 수
    score = np.array([len(np.unique(A2[v][h])) * max(1, len(np.unique(Ln[v][h]))) for h in hit])
    j = int(np.argmax(score))
    h = hit[j]
    ang = np.arctan2(s[h, 3], s[h, 2]); sp = np.hypot(s[h, 2], s[h, 3])
    return (int(px[j]), int(py[j])), int(score[j]), float(np.angle(np.exp(1j * ang).mean())), float(np.std(np.angle(np.exp(1j * (ang - np.angle(np.exp(1j * ang).mean())))))), float(sp.mean())


def evaluate(lay, top=3):
    F = int(round(lay['fuel'] * 60)); B1, A2, Ln = t63s.grid(F)
    arr, o = t63s.arrival(lay, B1, A2, Ln, fly=1500, lag=1)
    reach = arr < 10 ** 9
    if not reach.any(): return []
    CX, CY = t63s.CX, t63s.CY; sun = lay['sun'][0]; spr = lay['planets'][0]['p']; wx = lay['worm'][1]['p']
    ok = (CX > 60) & (CX < W_ - 60) & (CY > 60) & (CY < H_ - 60) & ~((CX < 400) & (CY < 140)) & ~((CX > 1100) & (CY > H_ - 200))
    ok &= (np.hypot(CX - sun['p'][0], CY - sun['p'][1]) > 160) & (np.hypot(CX - sun['p'][0], CY - sun['p'][1]) < 500) & (np.hypot(CX - wx[0], CY - wx[1]) > 200)
    ok &= np.hypot(CX - spr[0], CY - spr[1]) > 320
    D = os.environ.get('DBG')
    if D: print('  reach cells', int((reach.sum(1) >= 15).sum()), 'geo+reach', int((ok & (reach.sum(1) >= 15)).sum()), 'res', {int(k): int((o['res'] == k).sum()) for k in np.unique(o['res'])}, 'warp', int((o['warped'] > 0).sum()))
    ok &= reach.sum(1) >= 15
    if not ok.any(): return []
    idle, _ = t63s.arrival(lay, np.array([0]), np.array([99999]), np.array([1]), lag=1)
    nog, _ = t63s.arrival(lay, np.array([F]), np.array([99999]), np.array([1]), grav=False, lag=1)
    ok &= (idle[:, 0] == 10 ** 9) & (nog[:, 0] == 10 ** 9)
    if not ok.any(): return []
    off_n = (t63s.arrival(lay, B1, A2, Ln, fly=1500, lag=1, ability_on=False)[0] < 10 ** 9).sum(1)
    wof = (t63s.arrival(lay, B1, A2, Ln, fly=1500, worm_on=False)[0] < 10 ** 9).sum(1)
    nwv = reach.sum(1); ok &= (off_n <= 0.05 * nwv) & (wof <= 0.05 * nwv)
    if D: print('  after off/wof', int(ok.sum()))
    gzf = ((o['tclose'][None, :] < arr) & reach).sum(1) / np.maximum(nwv, 1); ok &= gzf >= 0.8
    if D: print('  after graze', int(ok.sum()))
    key = B1 * 100000 + A2; _, kinv = np.unique(key, return_inverse=True); hk = Ln == 999; R = o['res']; res = []
    for c in np.nonzero(ok)[0]:
        W = reach[c]; nw = int(W.sum())
        used = 1 - o['farr'][c][W] / lay['fuel']
        if ((used >= 0.6) & (used <= 0.97)).mean() < 0.4: continue
        wk = np.unique(kinv[W]); hf = len(np.unique(kinv[W & hk])) / max(1, len(wk))
        if hf > 0.35: continue
        run, nbk = t63s.a2run(W, B1, A2)
        nb = np.isin(kinv, wk) & ~W
        res.append(dict(G=[int(CX[c]), int(CY[c])], nwin=nw, mlen=round(nw / max(1, len(wk)), 2), a2run=run, nb=nbk, hold=round(hf, 2),
                        off=int(off_n[c]), wof=int(wof[c]), cor=int((R[nb] == 10).sum()), tmax=int(arr[c][W].max())))
    res.sort(key=lambda r: -(min(r['a2run'], 120) + 10 * r['nb'] + 40 * r['mlen'] + min(r['nwin'], 200) / 4))
    return res[:top]


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); out = sys.argv[3]
    t63s.setgrid(W_, H_); t63s.FMAX = 0.6
    rng = np.random.default_rng(seed); t0 = time.time()
    for i in range(cnt):
        lay = t63s.gen(rng); lay.pop('sun')
        F = int(round(lay['fuel'] * 60)); B1, A2, Ln = t63r.grid(F)
        st = t63g.sprite_exits(lay, B1, A2, Ln)
        if (~np.isnan(st[:, 0])).sum() < 100: continue
        E, sc, ang, spread, sp = pick_entry(lay, st, B1, A2, Ln)
        if sc < 40: continue
        spr = lay['planets'][0]['p']
        for _ in range(4):
            # 출구 X: 요정에서 멀리(오른쪽 반), 태양 = X에서 ang 방향 거리 DX, 옆으로 b
            X = (rng.uniform(900, W_ - 450), rng.uniform(120, H_ - 120))
            DX = rng.uniform(SUN_R + 30, SUN_R + 140); b = rng.uniform(110, 240) * rng.choice([-1, 1])
            sx = X[0] + np.cos(ang) * DX - np.sin(ang) * b; sy = X[1] + np.sin(ang) * DX + np.cos(ang) * b
            if not (200 < sx < W_ - 200 and 180 < sy < H_ - 180): continue
            if np.hypot(sx - spr[0], sy - spr[1]) < S.PLANET[lay['planets'][0]['cls']][1] + SUN_R + 20: continue
            if np.hypot(X[0] - sx, X[1] - sy) < SUN_R + 20: continue
            L2 = dict(lay, worm=[dict(p=E, partner=1, off=(0, 0)), dict(p=(round(X[0]), round(X[1])), partner=0, off=(0, 0))],
                      sun=[dict(p=(round(sx), round(sy)), period=0.0, on=1.2, phase=0.0)])
            r = evaluate(L2)
            if r:
                line = json.dumps(dict(lay=L2, best=r, entry=[sc, round(spread, 2), round(sp)])); print('HIT', line, flush=True)
                with open(out, 'a') as fh: fh.write(line + '\n')
        if time.time() - t0 > 230: break
    print('done', i + 1, round(time.time() - t0, 1), 's', flush=True)

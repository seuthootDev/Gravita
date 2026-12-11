# T96t Stage 25 피날레: 자기장 쌍 회전 방향 지금(sgn -1 = 축 위 +1·아래 -1) vs 반대(sgn +1) 나란히 재기.
#  사용: python t96t.py cmp | scan | rand <sgn> <seed> [hmin hmax]   (sim26, NUMBA_NUM_THREADS=8)
import sys, time, numpy as np, sim26 as S, t96l as K, t96l_lane as Ln
BASE = dict(X=(1290, 510), phi=-25.0, n=4, sp=128.0, h=110.0, cls=0, s0=66.0, gy=150.0, W=1920)

def measure(lay, o, w, Bc, star):
    q = S.run(lay, o['A'][w], Bc, L=K.LF, maxf=K.LF+3000); win = q['res'] == 1
    fin = q['fr'] - o['r0']['fr'][w]
    res = {K.NAMES[int(k)]: int(v) for k, v in zip(*np.unique(q['res'], return_counts=True))}
    return dict(goal=float(win.mean()), star=f'{(win & star).sum()}/{star.sum()}', nostar=f'{(win & ~star).sum()}/{(~star).sum()}', res=res,
                fin=np.percentile(fin[win], [0, 50, 100]).round().tolist() if win.any() else None,
                magf=float(np.median(q['mag_f'][win])) if win.any() else None)

if __name__ == '__main__':
    o = K.old_sets(); r0 = o['r0']; w = np.where(r0['res'] == 1)[0]; Bc = np.minimum(o['B'][w], r0['fr'][w]); star = r0['got'][w].astype(bool)
    if sys.argv[1] == 'cmp':
        for sgn in (-1, 1):
            lay = Ln.lane(sgn=sgn, **BASE); print('sgn', sgn, measure(lay, o, w, Bc, star), Ln.puzzle_check(lay) if sgn == 1 else '')
    if sys.argv[1] == 'scan':
        # 반대 회전(sgn +1)에 공정한 기회: 축·간격·h·첫 거리·출구 y 이웃을 훑어 가장 좋은 Goal 비율
        t0 = time.time(); best = []
        for phi in (-35, -30, -25, -20, -15):
            for h in (70, 85, 100, 110, 125, 140):
                for sp in (110, 128, 150, 175):
                    kw = dict(BASE, phi=phi, h=h, sp=sp); lay = Ln.lane(sgn=1, **kw)
                    if not Ln.ok_geom(lay, 1920, 648): continue
                    q = S.run(lay, o['A'][w], Bc, L=K.LF, maxf=K.LF+3000); best.append((float((q['res'] == 1).mean()), phi, h, sp))
                    if time.time() - t0 > 270: break
        best.sort(reverse=True); print('tried', len(best), 'time %.0f' % (time.time()-t0)); [print(b) for b in best[:8]]
    if sys.argv[1] == 'rand':
        # t96l_lane 무작위 탐색과 같은 범위, 회전만 sgn 고정 → 두 방향 최선안 나란히
        sgn = int(sys.argv[2]); rng = np.random.default_rng(int(sys.argv[3])); t0 = time.time(); best = []
        while time.time() - t0 < 240:
            kw = Ln.rnd(rng); kw['sgn'] = sgn; kw['W'] = 1920
            if len(sys.argv) > 4: kw['h'] = rng.uniform(float(sys.argv[4]), float(sys.argv[5]))  # h 범위 덮어쓰기
            lay = Ln.lane(**kw)
            if not Ln.ok_geom(lay, 1920, 648): continue
            q = S.run(lay, o['A'][w], Bc, L=K.LF, maxf=K.LF+3000); win = q['res'] == 1
            fin = (q['fr'] - r0['fr'][w])[win]
            best.append((float(win.mean()), float(np.median(fin)) if win.any() else 0, kw))
        best.sort(key=lambda t: -t[0]); print('sgn', sgn, 'tried', len(best))
        for b in best[:6]: print('%.3f fin %.0f' % b[:2], {k: (round(v, 1) if isinstance(v, float) else v) for k, v in b[2].items()})

# T132i 배치 6: 렌즈(배치 4 틀) + 밀기 하나 [L+A, L+A+N) — 갈래 안에서 밀며 요정 부채꼴·급유 캡슐이 밀기 도중 탱크를 채움. 점수 = 갈래별 띠 두께(탱크 끝 = 벽)
# python t132i_s6.py <seed> <secs> → t132i_s6_<seed>.json
import sys, json, time, numpy as np, sim33, t132i_s as S, t132i_s3 as S3, t132i_s4 as S4
from scipy.ndimage import distance_transform_edt
ST = (4, 4, 2); AW = (40, 640)
def depth(M):
    M = np.pad(M, ((0, 0), (0, 0), (0, 1)))
    return float(distance_transform_edt(M, sampling=ST).max()) if M.any() else 0.0
def evals(l):
    P = S.per(l)
    if any(sim33.run(l, [L], [L], L=L, maxf=L + 1500)['res'][0] == 1 for L in range(0, P, 3)): return None
    ax, res, used, br, _ = S3.lattice(l, ST, A=AW); W = res == 1
    if W.sum() < 20: return None
    up = W & ((br & 1) == 1); upc = W & ((br & 5) == 5); dn = W & ((br & 3) == 2); no = W & ((br & 3) == 0)
    s = dict(W=int(W.sum()), du=depth(upc), dd=depth(dn), dnone=depth(no), none=round(float(no.sum()/W.sum()), 3), Lw=round(float(W.any(axis=(1, 2)).mean()), 3),
             hold=round(float(W[..., -1].sum()/W.sum()), 3), fuel_ok=round(float((W & (used <= 0.9)).sum()/W.sum()), 3))
    s['score'] = min(s['du'], s['dd']) * (1 - s['none']) * max(0.1, 1 - 4*max(0, s['Lw'] - 0.6)) * s['fuel_ok'] + 0.05*(s['du'] + s['dd'])
    return s
def gen(r):
    l = S4.gen(r)
    if l: l['fuel'] = round(float(r.uniform(0.2, 0.5)), 2)
    return l
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, gen=0, ev=0)
    while time.time() - t0 < secs:
        st['tries'] += 1; l = gen(r)
        if not l: continue
        st['gen'] += 1; s = evals(l)
        if not s: continue
        st['ev'] += 1
        if s['score'] > 0.3:
            print(s, flush=True); best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't132i_s6_{seed}.json', 'w'), default=float)
    print(st, 'sec', round(time.time() - t0))

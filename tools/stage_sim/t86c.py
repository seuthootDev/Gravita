# T86 Stage 50 정밀 표. 배치 = env T86(json: t86g 배치 + G = 진입 원 중심(탐색 Goal, 반경 26 + Reach 18 = 진입 radius 44), star).
#  계획 = L(위상 트릭, LS 간격) × N1(출발과 동시) × A2(둘째 추진 시작 프레임(출발 기준), 연료가 다할 때까지 꾹, -1 = 없음).
#  사용: python t86c.py [sum|phase|items|sol L N1 A2 [B2]|row L]
#   sum: 기본 L 창·판단 폭·방치·한 번 꾹·끔 대조(TGF 능력·TGF 제거·바람·블루·자이언트·중력).  env LS(기본 2), NS(3), AS(3)
#   phase: TGF phase 0~4초를 훑어 잠김이 지우는 비율(TGF 능력 끔 대비)과 L 창.
import os, sys, json, numpy as np
from sim19 import run
from t86g import with_L, strip

LAY = json.loads(os.environ['T86'])
LS = int(os.environ.get('LS', 2)); NS = int(os.environ.get('NS', 3)); AS = int(os.environ.get('AS', 3)); AMAX = int(os.environ.get('AMAX', 520))


def plans(NF):
    N1, A2 = [], []
    for n in range(0, NF + 1, NS):
        N1.append(n); A2.append(-1)
        if n < NF:
            for a in range(n + 3, AMAX, AS):
                N1.append(n); A2.append(a)
    N1.append(NF); A2.append(-1)
    return np.array(N1), np.array(A2)


def table(lay, Ls, **kw):
    NF = int(round(lay['fuel']*60*(1.5 if 'fuel_boost' in kw.get('ship_items', ()) else 1)))
    N1, A2 = plans(NF); a2 = np.where(A2 < 0, 5000, A2)
    W = np.zeros((len(Ls), len(N1)), bool); S = W.copy(); R = np.zeros(W.shape, int); FR = R.copy(); U = np.zeros(W.shape)
    for i, L in enumerate(Ls):
        o = run(with_L(lay, L), np.zeros(len(N1), int), N1, A2=a2, B2=a2 + 900, L=0, maxf=1400, **kw)
        W[i] = o['res'] == 1; S[i] = W[i] & o['got']; R[i] = o['res']; FR[i] = o['fr']; U[i] = o['used']
    return W, S, R, FR, U, N1, A2


def circ(ok):
    ok = list(ok); n = len(ok)
    if n and all(ok): return n, 0
    b = r = 0; st = 0
    for i in range(2*n):
        r = r + 1 if ok[i % n] else 0
        if b < r <= n: b = r; st = (i - r + 1) % n
    return b, st


def good_L(W, N1, A2, kmin=None):
    """좋은 L = WIN 계획이 kmin개 이상(둘째 추진 A2 연속 30프레임 덩어리 하나 이상 또는 꾹 WIN)."""
    out = []
    for w in W:
        ok = bool(w[-1])
        for n in np.unique(N1):
            m = (N1 == n) & (A2 >= 0); a = A2[m][w[m]]
            if len(a) and (a.max() - a.min() >= 30) and len(a)*AS >= 30: ok = True; break
        out.append(ok)
    return np.array(out)


def summary(name, lay, Ls, **kw):
    W, S, R, FR, U, N1, A2 = table(lay, Ls, **kw)
    g = good_L(W, N1, A2); b, st = circ(g); sb, sst = circ([s.sum() >= 3 for s in S])
    print(f'{name}: WIN {int(W.sum())} | L 창 {b*LS} (L {Ls[st] if len(Ls) else 0}~) | 별 창 {sb*LS} 별/WIN {S.sum()/max(1, W.sum()):.2f} | '
          f'방치 WIN {int(W[:, 0].sum())} | 한 번 추진(A2 없음) WIN {int(W[:, A2 < 0].sum())}', flush=True)
    return W, S, R, FR, U, N1, A2, g, b, st


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'sum'
    Ls = np.arange(0, 240, LS)
    if arg == 'sol':
        L, n1, a2 = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); b2 = int(sys.argv[5]) if len(sys.argv) > 5 else a2 + 900
        for nm, l0, kw in (('켬', LAY, {}), ('TGF 능력 끔', strip(LAY, 'tgf_off'), {}), ('TGF 제거', strip(LAY, 'tgf_gone'), {}), ('바람 끔', strip(LAY, 'wind_off'), {}),
                           ('중력 끔', LAY, dict(grav=False))):
            o = run(with_L(l0, L), [0], [n1], A2=np.array([a2]), B2=np.array([b2]), L=0, maxf=1400, **kw)
            print(nm, 'res', int(o['res'][0]), 'fr(+L)', int(o['fr'][0]) + L, 'used', round(float(o['used'][0]), 3), 'star', bool(o['got'][0]), 'lock', int(o['lock_f'][0]), 'wind', int(o['wind_f'][0]))
        sys.exit()
    if arg == 'row':
        L = int(sys.argv[2]) if len(sys.argv) > 2 else 120
        for nm, l0 in (('켬', LAY), ('바람 끔', strip(LAY, 'wind_off')), ('TGF 능력 끔', strip(LAY, 'tgf_off'))):
            W, S, R, FR, U, N1, A2 = table(l0, [L])
            w = W[0]; print(f'{nm} L {L}: WIN {int(w.sum())}/{len(w)} 둘째 없음 WIN N1 {sorted(set(N1[w & (A2 < 0)]))} 별 {int(S[0].sum())}')
            if nm == '켬':
                for n in sorted(set(N1)):
                    m = (N1 == n) & (A2 >= 0); a = A2[m][w[m]]
                    if len(a): print(f'   N1 {n}: A2 {a.min()}~{a.max()} ({len(a)}/{m.sum()}) 별 {int(S[0][m].sum())} 사용 {U[0][m][w[m]].mean():.2f}')
        sys.exit()
    if arg == 'phase':
        for ph in np.arange(0, 4, 0.25):
            l2 = dict(LAY, planets=[dict(p, phase=float(ph)) if p['ab'] == 'tgf' else p for p in LAY['planets']])
            W, *_ = table(l2, Ls[::4]); Wo, *_ = table(strip(l2, 'tgf_off'), Ls[::4])
            print(f'phase {ph:.2f}: WIN {int(W.sum())} / TGF 끔 {int(Wo.sum())} = {W.sum()/max(1, Wo.sum()):.2f}', flush=True)
        sys.exit()
    W, S, R, FR, U, N1, A2, g, b, st = summary('기본', LAY, Ls)
    span = [(st + k) % len(Ls) for k in range(b)]
    for i in span[::max(1, len(span)//6)]:
        w = W[i]; ns = sorted(set(N1[w]))
        print(f'  L {Ls[i]}: WIN {int(w.sum())} N1 {ns[:1]}~{ns[-1:]} 꾹 {bool(w[-1])} 별 {int(S[i].sum())}')
        for n in ns[::3]:
            a = A2[(N1 == n) & w]; print(f'     N1 {n}: A2 {a.min() if len(a) else "-"}~{a.max() if len(a) else "-"} ({len(a)})')
    print('방치 결과:', {int(k): int(v) for k, v in zip(*np.unique(R[:, 0], return_counts=True))})
    print('좋은 L 꾹 WIN 비율:', round(float(W[g, -1].mean()) if g.any() else 0, 2))
    L2 = Ls[::2]
    for nm, l0, kw in (('TGF 능력 끔', strip(LAY, 'tgf_off'), {}), ('TGF 제거', strip(LAY, 'tgf_gone'), {}), ('바람 끔', strip(LAY, 'wind_off'), {}),
                       ('블루 끔', dict(LAY, planets=[dict(p, item='ability_off') if p['ab'] == 'blue' else p for p in LAY['planets']]), {}),
                       ('자이언트 끔', dict(LAY, planets=[dict(p, item='ability_off') if p['ab'] == 'giant' else p for p in LAY['planets']]), {}),
                       ('중력 끔', LAY, dict(grav=False))):
        summary(nm, l0, L2, **kw)
    if arg == 'items':
        for k, p in enumerate(LAY['planets']):
            for it in ('gravity_up', 'gravity_down', 'gravity_off', 'gravity_invert', 'ability_off'):
                l2 = dict(LAY, planets=[dict(q, item=it) if j == k else q for j, q in enumerate(LAY['planets'])])
                summary(f'{p["ab"]} {it}', l2, L2)
        summary('바람 ability_off', strip(LAY, 'wind_off'), L2)
        summary('연료 1.5배', LAY, L2, ship_items=('fuel_boost',))

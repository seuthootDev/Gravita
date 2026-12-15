# 지금 배치 둘레 무작위 국소 탐색: 점수 = (정거장·반사판 모두 거친 WIN) − 5×(건너뛴 WIN)
import numpy as np, t132e_s as Q, t132e_lay as T, sys, time, json, copy
seed = int(sys.argv[1]); rng = np.random.default_rng(seed)
A1 = range(90, 260, 6); N1 = range(4, 34, 3); A2 = range(10, 300, 10); N2 = range(3, 27, 3)
B = json.loads(open(sys.argv[2], encoding='utf-8').read()) if len(sys.argv) > 2 else dict(FUEL=0.5, REFL=dict(p=[1450, 700], ang=0.05, len=150), FINP=[1600, 450], dy=0)
def build(b):
    P = {}
    dy = b['dy']
    for k in ('SHIP', 'CH'): P[k] = (T.P[k][0], T.P[k][1] + dy)
    for k in ('MGR', 'PM', 'FIRE'): P[k] = dict(T.P[k], p=(T.P[k]['p'][0], T.P[k]['p'][1] + dy))
    P['FUEL'] = b['FUEL']; P['REFL'] = b['REFL']; P['FINP'] = b['FINP']
    return P
def score(b):
    P = build(b); lay = T.lay(P, fin=False, finale=False, G=P['FINP'], GR=50.0)
    r = Q.grid([60], A1, N1, A2, N2, lay=lay)[0]; R = r[5]; w = R['res'] == 1
    good = w & (R['charge_f'] >= 0) & (R['bounces'] > 0); skip = w & ~good
    return int(good.sum()) - 5*int(skip.sum()), int(good.sum()), int(skip.sum())
best = score(B); print('start', best, flush=True); t = time.time()
while time.time() - t < 260:
    b = copy.deepcopy(B)
    b['dy'] = float(np.clip(b['dy'] + rng.normal(0, 15), -120, 40))
    b['REFL']['p'] = [b['REFL']['p'][0] + rng.normal(0, 25), float(np.clip(b['REFL']['p'][1] + rng.normal(0, 20), 300, 740))]
    b['REFL']['ang'] = b['REFL']['ang'] + rng.normal(0, 0.1)
    b['FINP'] = [float(np.clip(b['FINP'][0] + rng.normal(0, 30), 1300, 1680)), float(np.clip(b['FINP'][1] + rng.normal(0, 30), 80, 680))]
    if rng.random() < 0.2: b['FUEL'] = float(rng.choice([0.4, 0.45, 0.5, 0.55]))
    s = score(b)
    if s[0] > best[0]:
        best = s; B = b; print(json.dumps(dict(s=s, b=B)), flush=True)
json.dump(B, open('../../_tmp/t132e_best.json', 'w')); print('best', best, B)

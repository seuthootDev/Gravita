# T147a 해법 띠: python t147a_band.py <lay.json> L,A1,N1,gap,N2 [star]  → 다섯 조작 ±8 연속 WIN 띠(Robust fixed 식)
import sys, json, numpy as np, sim40, t147a_g as S
l = json.load(open(sys.argv[1])); c = [int(x) for x in sys.argv[2].split(',')]; STAR = len(sys.argv) > 3
if STAR: l['star'] = tuple(map(float, sys.argv[3].split(',')))
D = np.arange(-8, 9)
def run(P):
    P = np.asarray(P); out = []; 
    for p in P:
        L, A1, N1, G, N2 = p; a = L + A1; b = a + N1; a2 = b + G; b2 = a2 + N2
        out.append((L % S.PER, a - L + L % S.PER, b - L + L % S.PER, a2 - L + L % S.PER, b2 - L + L % S.PER))
    res = []
    for (L, a, b, a2, b2) in out:
        q = sim40.run(l, [a], [b], A2=[a2], B2=[b2], L=int(L), maxf=int(L) + S.MAXF); res.append(q)
    return res
w = []
for k in range(5):
    P = np.repeat(np.array(c)[None], 17, 0); P[:, k] += D; P = np.maximum(P, 0)
    R = run(P); win = np.array([q['res'][0] == 1 and q['jet_f'][0] > 0 and q['charge_f'][0] >= 0 and q['frost_f'][0] > 0 and (q['got'][0] if STAR else True) for q in R])
    fu = [q['fuel'][0] for q in R]
    if k in (2, 4):
        for j in range(9, 17):
            if fu[j - 1] <= 1e-9: win[j:] = False; break
    if not win[8]: w.append(0); continue
    a = b = 8
    while a > 0 and win[a - 1]: a -= 1
    while b < 16 and win[b + 1]: b += 1
    w.append(b - a + 1)
L, A1, N1, G, N2 = c; a = L + A1; b = a + N1; a2 = b + G; b2 = a2 + N2
q = sim40.run(l, [a], [b], A2=[a2], B2=[b2], L=L, maxf=L + S.MAXF)
print('bands L A1 N1 gap N2', w, 'thrust', [a, b, a2, b2], 'res', q['res'][0], 'fr', q['fr'][0], 'fuel_left', round(float(q['fuel'][0]), 3), 'used', round(float(q['used'][0]), 3), 'got', q['got'][0], 'charge_f', q['charge_f'][0])

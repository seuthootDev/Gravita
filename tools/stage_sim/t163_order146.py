# INBOX 2026-12-27 15:22 방 순서 자유: 146~149 층 1(본 맵 1, sim43 main1 + 층 1 탱크)에서 문 A·B 둘 다 열렸을 때 문 B에 먼저 닿는 조작 수.
#  문 판별 = A+B 결과 17(코어)이 A만 결과(17, 같은 frame)와 같으면 문 A, 아니면 문 B. 훑기 L 0~359/LSTEP × 밀기 시작 L+0~300/6 × 길이 1~탱크/2.
# python t163_order146.py <a|b|c|d>   (a = 146, b = 147, c = 148, d = 149)
import sys, os, json, time, numpy as np, warnings
os.environ.setdefault('NUMBA_NUM_THREADS', '12')
import sim43
s = sys.argv[1]; D = json.load(open('t158%s_D.json' % s))['D']; HA, HB = tuple(D['holeA']), tuple(D['holeB'])
la = dict(D['base'], fuel=D['fuel1'], tess=dict(hole=[HA], room=None, points=[]))
lab = dict(D['base'], fuel=D['fuel1'], tess=dict(hole=[HA, HB], room=None, points=[]))
Nmax = max(int(round(D['fuel1'] * 60)), 1); n = nA = nB = 0; LB = []; t0 = time.time()
for L in range(0, 360, int(os.environ.get('LSTEP', 2))):
    As = []; Ns = []
    for a in range(L, L + 301, 6):
        for k in range(1, Nmax + 1, 2): As.append(a); Ns.append(a + k)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore'); qa = sim43.run(la, As, Ns, L=L, maxf=L + 1500); qb = sim43.run(lab, As, Ns, L=L, maxf=L + 1500)
    for i in range(len(As)):
        n += 1
        if int(qb['res'][i]) != 17: continue
        if int(qa['res'][i]) == 17 and int(qa['fr'][i]) == int(qb['fr'][i]): nA += 1
        else: nB += 1; LB.append(L)
print('stage', {'a': 146, 'b': 147, 'c': 148, 'd': 149}[s], 'tank', Nmax, 'f | runs', n, 'doorA', nA, round(nA / n, 4), 'doorB', nB, round(nB / n, 4), 'B L', sorted(set(LB))[:12], 'secs', round(time.time() - t0))
# 층 2 비교(python t163_order146.py <s> l2): 정석 = 방 A 답 요소 + 문 B(탱크 2) · 반대 = 방 B 답 요소 + 문 A(탱크 2). 코어 닿는 조작 비율.
if len(sys.argv) > 2 and sys.argv[2] == 'l2':
    f2 = D['fuel2'] if D.get('fuel2', -1) >= 0 else D['fuel1']; N2 = max(int(round(f2 * 60)), 1)
    def frac(el, hole):
        lay = dict(sim43._add(D['base'], el), fuel=f2, tess=dict(hole=[hole], room=None, points=[])); n = w = 0
        for L in range(0, 360, int(os.environ.get('LSTEP', 2))):
            As = []; Ns = []
            for a in range(L, L + 301, 6):
                for k in range(1, N2 + 1, 2): As.append(a); Ns.append(a + k)
            with warnings.catch_warnings():
                warnings.simplefilter('ignore'); q = sim43.run(lay, As, Ns, L=L, maxf=L + 1500)
            n += len(As); w += int((q['res'] == 17).sum())
        return n, w, round(w / n, 4)
    print('layer2 canonical (elemA0 -> door B)', frac(D['elemsA'][0], HB), '| reverse (elemB0 -> door A)', frac(D['elemsB'][0], HA))

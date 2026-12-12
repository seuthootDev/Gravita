# T39b 고정 Goal 정밀 측정. python t39bm.py '<lay json>' [step]
# 출발 L마다: 꾹 WIN, 밀기 시작 늦춤 폭(A, 꾹, 0부터 이어진), 길이 하한(A=L, 위에서 이어진 WIN 길이 폭), 달 A/B 끔 같은 L의 어떤 누르기(늦춤×꾹, 길이) WIN.
import sys, json, numpy as np
from sim9m import run
from t39s2 import runs


def measure(lay, L0=0, L1=900, st=2, dmax=180, moon_on=None, star=False):
    ff = int(round(lay['fuel']*60)); Ls = np.arange(L0, L1, st)
    ds = np.arange(0, dmax, st); ns = np.arange(st, ff+1, st)
    # 늦춤 × 꾹
    LL, DD = np.meshgrid(Ls, ds, indexing='ij'); r = run(lay, LL.ravel(), LL.ravel()+DD.ravel(), LL.ravel()+10**6, moon_on=moon_on, maxf=L1+1000)
    WA = (r['res'] == 1); WA = (WA & r['got']) if star else WA; WA = WA.reshape(LL.shape)
    LL2, NN = np.meshgrid(Ls, ns, indexing='ij'); r2 = run(lay, LL2.ravel(), LL2.ravel(), LL2.ravel()+NN.ravel(), moon_on=moon_on, maxf=L1+1000)
    WN = (r2['res'] == 1); WN = (WN & r2['got']) if star else WN; WN = WN.reshape(LL2.shape)
    ri = run(lay, Ls, Ls+10**6, Ls+10**6, moon_on=moon_on, maxf=L1+1000)['res'] == 1
    hold = WA[:, 0]
    aband = np.array([(np.cumprod(WA[i]).sum())*st for i in range(len(Ls))])
    nband = np.array([(np.cumprod(WN[i, ::-1]).sum())*st for i in range(len(Ls))])
    anyw = WA.any(1) | WN.any(1) | ri
    return dict(Ls=Ls, hold=hold, aband=aband, nband=nband, anyw=anyw, idle=ri, ff=ff, used=r2['used'].reshape(LL2.shape))


def window(m, offs, aband_min=0, pre=30):
    ok = m['hold'] & (m['aband'] >= aband_min) & ~m['idle']
    for o in offs: ok &= ~o['anyw']
    v = ok.copy(); v[m['Ls'] < pre] = False; w, bs = runs(v, 0)
    if not w: return 0, None
    return w*(m['Ls'][1]-m['Ls'][0]), (int(m['Ls'][bs[0]]), int(m['Ls'][bs[1]]))


def full(lay, L0=0, L1=900, st=2):
    import os
    m = measure(lay, L0, L1, st, star=bool(lay.get('star')) and os.environ.get('STAR') == '1'); offs = [measure(lay, L0, L1, st, moon_on=[i != k for i in range(2)]) for k in range(2)]
    return m, offs

if __name__ == '__main__':
    import time; t = time.time()
    lay = json.loads(sys.argv[1]); st = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    m, offs = full(lay, 0, int(sys.argv[3]) if len(sys.argv) > 3 else 900, st)
    for ab in (0, 30, 45, 60, 90):
        print('aband>=', ab, 'window', window(m, offs, ab))
    w, (s, e) = window(m, offs, 45) if window(m, offs, 45)[0] else window(m, offs, 0)
    sel = (m['Ls'] >= s) & (m['Ls'] <= e)
    print('in window: aband min/med', m['aband'][sel].min(), int(np.median(m['aband'][sel])), 'nband min/med', m['nband'][sel].min(), int(np.median(m['nband'][sel])), 'ff', m['ff'])
    print('first anyWIN L', m['Ls'][m['anyw']][:1], 'offA anyW count', int(offs[0]['anyw'].sum()), 'offB', int(offs[1]['anyw'].sum()))
    print('aband row', ' '.join(f"{int(L)}:{int(a)}/{int(n)}" for L, a, n in zip(m['Ls'][::5], m['aband'][::5], m['nband'][::5]) if a or n))
    print('sec', round(time.time()-t, 1))

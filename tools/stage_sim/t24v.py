# T24 배치 하나 + Goal 후보 평가. 출발 L(주기 전체) × 출발 직후 추진 길이로 WIN 표.
import sys, numpy as np, sim11 as S, t24s
CODE = {0: 'T', 1: 'W', 2: 'P', 4: 'M', 5: 'B', 6: 'H', 7: 'X'}
def grid(lay, Lstep=2, nstep=1, maxf=900, **kw):
    F = int(round(lay['fuel']*60)); pu = lay['pulsar'][0]; per = int(round((pu['on']+pu['off'])*60))
    lens = np.arange(0, F+1, nstep); out = {}
    for L in range(0, per, Lstep):
        o = S.run(lay, np.full(len(lens), L), L+lens, L=L, maxf=L+maxf, **kw)
        out[L] = o
    return lens, out
def summary(lay, Lstep=2, show=False):
    F = int(round(lay['fuel']*60)); lens, out = grid(lay, Lstep)
    wins = [(L, int(n), float(o['used'][i]), bool(o['got'][i])) for L, o in out.items() for i, n in enumerate(lens) if o['res'][i] == 1]
    if show:
        for L, o in out.items():
            print('%4d ' % L + ''.join(CODE[int(r)] for r in o['res']))
    return wins
if __name__ == '__main__':
    lay = eval(sys.argv[1])
    if len(sys.argv) > 2 and sys.argv[2] == 'cells':
        s, g = t24s.score(lay); ys, xs = np.nonzero(g)
        for y, x in zip(ys, xs): print('cell', x*24, y*24)
        sys.exit()
    wins = summary(lay, show=True)
    F = int(round(lay['fuel']*60))
    print('wins', len(wins), 'low(<0.65)', sum(1 for w in wins if w[2] < 0.65), 'star', sum(w[3] for w in wins))
    for k, kw in (('on', None), ('off', dict(pulsar_on_flag=False))):
        if k == 'on':
            pu = lay['pulsar'][0]; l2 = dict(lay); l2['pulsar'] = [dict(pu, on=pu['on']+pu['off'], off=0.0)]
            lens, out = grid(l2, 30)
        else:
            lens, out = grid(lay, 30, **kw)
        print(k, 'wins', sum(int((o['res'] == 1).sum()) for o in out.values()))

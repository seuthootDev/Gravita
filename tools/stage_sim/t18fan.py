# T18 탐색 보조: 배치 하나의 단일 추진 궤적 부채꼴을 본다(웜홀·Goal 없이).
import sys, numpy as np, sim10 as S
def fan(lay, lens, A=0, maxf=900, every=40):
    lens = list(lens); o = S.run(lay, [A]*len(lens), [A+l for l in lens], maxf=maxf, trace=True)
    for i, l in enumerate(lens):
        pts = [(int(t[0][i]), int(t[1][i])) for k, t in enumerate(o['tr']) if k % every == 0]
        print('len', l, 'res', o['res'][i], 'fr', o['fr'][i], pts[:22])
if __name__ == '__main__':
    lay = eval(sys.argv[1]); fan(lay, eval(sys.argv[2]))

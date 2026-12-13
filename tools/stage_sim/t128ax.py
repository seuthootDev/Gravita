# T128a 표: python t128ax.py tab <HIT 파일>  — 본 맵 2 L × A 별 N 띠
import sys, json, numpy as np
import t128a
def load(p):
    s = open(p, encoding='utf-8').read(); return json.loads(s[s.index('{'):])
if __name__ == '__main__' and sys.argv[1] == 'tab':
    d = load(sys.argv[2])
    tab, out = t128a.ev2(d['lay'], d['el'], tuple(d['G']), quiet=True, Lst=4)
    Ls = np.arange(0, 240, 4)
    print('L win', ''.join('#' if x else '.' for x in tab.any((1, 2))))
    print('A<=12 ', ''.join('#' if x else '.' for x in tab[:, :5].any((1, 2))))
    for li in range(0, 60, 3):
        row = []
        for ai in range(0, 41, 4):
            ns = np.where(tab[li, ai])[0] + 1
            row.append('%2d-%2d' % (ns.min(), ns.max()) if len(ns) else '  -  ')
        print('L%3d' % Ls[li], ' '.join(row))

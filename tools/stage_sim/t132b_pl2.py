import sys, numpy as np, t132b_lay as T, t132b_plot as PL
c = {'geo': {'p': (501.8, 254.7), 'r': 80.2, 'flip': 1.09, 'phase': 0.0}, 'bh': (766.4, 389.4), 'big': {'p': (1025.1, 173.8), 'cls': 2}}
l = T.lay(**c, G=(1280, 190))
L = int(sys.argv[1]); n1 = int(sys.argv[2]); d2 = int(sys.argv[3])
runs = [(L, L+10, L+10+n1, L+d2, L+d2+n2, 'g' if a <= n2 <= b else 'w') for n2 in range(0, 76, 5) for a, b in [tuple(map(int, sys.argv[4].split('-')))]]
PL.plot(l, runs, '_t132b_p2.png')

import sys, numpy as np, t132b_lay as T, t132b_plot as PL
dy = 250
C = {'ship': (100.0, 200+dy), 'v0': (150.0, 0.0), 'geo': {'p': (501.8, 254.7+dy), 'r': 80.2, 'flip': 1.09, 'phase': 0.0}, 'bh': (766.4, 389.4+dy), 'big': {'p': (1025.1, 173.8+dy), 'cls': 2}}
T.SHIP = C['ship']; T.V0 = C['v0']
l = T.lay(geo=C['geo'], bh=C['bh'], big=C['big'], G=(1280, 440))
L = int(sys.argv[1]); n1 = int(sys.argv[2]); d2 = int(sys.argv[3]); a, b = map(int, sys.argv[4].split('-'))
runs = [(L, L+10, L+10+n1, L+d2, L+d2+n2, 'g' if a <= n2 <= b else 'w') for n2 in range(0, 76, 5)]
runs += [(L2, L2+10, L2+10+n1, L2+d2, L2+d2+25, 'r') for L2 in range(0, 130, 16)]
PL.plot(l, runs, '_t132b_p3.png')

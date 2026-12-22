import json, numpy as np, t152e_rail as T
B = json.load(open('t152e_rail_1.json'))
for i, b in enumerate(B[:10]):
    E = np.array(b['E']); d = np.array(b['d'])/1000; d /= np.hypot(*d); ok = []
    for v in range(int(b['v']) - 60, int(b['v']) + 31, 6): ok.append(int(T.fly(E, d, v, b['n'] + 200, G=tuple(b['G']))[0] == 1))
    print(i, b['v'], ''.join(map(str, ok)), b['box'])

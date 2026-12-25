# T156e 피날레: 길 들어오는 속력 v+1~v+200(3 걸음) × 입구 앞 0~6px(1 걸음) Goal 비율
import sys, json, numpy as np
import t156e_fin as F
B = json.load(open(sys.argv[1]))
for i in map(int, sys.argv[2].split(',')):
    b = B[i]; G = tuple(b['G']); g = np.array([[F.path(F.lay(b, dx, dvs=dv - F.VIN, G=G), b['n'] + 120)[0] == 1 for dx in range(0, 7)] for dv in range(1, 201, 3)])
    print(i, 'all', round(float(g.mean()), 3), 'by vin band', [round(float(g[k:k+10].mean()), 2) for k in range(0, len(g), 10)])

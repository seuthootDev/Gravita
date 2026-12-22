# T152e 4바퀴: 변형 만들기 — 중력건 period/위상, 극저온 위상, 연사 위상 목록 → t152e_p4_<tag>.json (o, l, S) 목록
import sys, json, copy
P = json.load(open(sys.argv[1])); o, l, S = P[int(sys.argv[2])]; gp, ga, cb = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); tag = sys.argv[6]; out = []
for d in [int(x) for x in sys.argv[7].split(',')]:
    l2 = copy.deepcopy(l); l2['turret'][1]['period'] = gp; l2['turret'][1]['phase'] = round(ga/60, 4); l2['turret'][2]['phase'] = round(cb/60, 4)
    l2['turret'][0]['phase'] = round(d/60, 4); out.append(({'las_d': d}, l2, S))
json.dump(out, open(f't152e_p4_{tag}.json', 'w')); print(len(out))

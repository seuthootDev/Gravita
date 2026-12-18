# t142d_lay.py 의 SMBH·JETS·G·MAGP 줄을 국소 탐색 결과 json 값으로 바꿈. python t142d_mk.py <c.json>
import json, re, sys
c = json.load(open(sys.argv[1])); R = lambda p, k=2: tuple(round(float(v), k) for v in p)
s = open('t142d_lay.py', encoding='utf-8').read()
s = re.sub(r"SMBH = dict\(.*\)", f"SMBH = dict(p={R(c['sm'])}, phase={round(c['smph'], 2)})", s)
s = re.sub(r"JETS = \[.*\]", "JETS = [" + ', '.join(repr(dict(p=R(j['p']), cls=j['cls'], ab='giant', dir=round(j['dir'], 2), phase=round(j['phase'], 3))) for j in c['jets']) + "]", s)
s = re.sub(r"^G = .*$", f"G = {R(c['G'])}", s, flags=re.M)
s = re.sub(r"MAGP = dict\(p=[^,]*, [^,]*\)", f"MAGP = dict(p={R(c['mag'])}", s)
open('t142d_lay.py', 'w', encoding='utf-8').write(s)

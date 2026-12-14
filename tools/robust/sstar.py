import sys; sys.path.insert(0,'.'); from trylib import *
# usage: sstar.py stage L pre_segs_json n_lo n_hi sx sy dx,dy ...   (varies last-seg end, last seg starts at given start)
import json
st=sys.argv[1]; L=int(sys.argv[2]); pre=json.loads(sys.argv[3]); a=int(sys.argv[4]); lo,hi=int(sys.argv[5]),int(sys.argv[6]); sx,sy=float(sys.argv[7]),float(sys.argv[8])
P=f"res://scenes/stages/stage{st}/Stage{st}.tscn"
ns=range(lo,hi)
for d in sys.argv[9:]:
  dx,dy=map(int,d.split(','))
  r=run(P,[{"L":L,"thrust":pre+[a,a+n],"props":{"StarPickup":{"position":[sx+dx,sy+dy]}}} for n in ns],1500)
  print(f"{dx:4d}{dy:4d}",''.join(('S' if x[1] else 'w') if x[0] else '.' for x in r))
print("n from",lo)

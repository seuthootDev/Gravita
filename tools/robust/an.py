import sys, json; sys.path.insert(0,'.'); from trylib import *
# an.py stage L a_lo a_hi n_lo n_hi [props_json]   single push map: rows a, cols n
st=sys.argv[1]; L=int(sys.argv[2]); al,ah,nl,nh=map(int,sys.argv[3:7]); props=json.loads(sys.argv[7]) if len(sys.argv)>7 else None
P=f"res://scenes/stages/stage{st}/Stage{st}.tscn"
c=[];k=[]
for a in range(al,ah+1):
  for n in range(nl,nh+1):
    d={"L":L,"thrust":[a,a+n]}
    if props: d["props"]=props
    c.append(d); k.append((a,n))
r=run(P,c,1500)
print("cols n",nl,"..",nh)
for a in range(al,ah+1):
  print(f"{a:4d}",''.join(('S' if x[1] else 'w') if x[0] else '.' for kk,x in zip(k,r) if kk[0]==a))

import sys, json; sys.path.insert(0,'.'); from trylib import *
# plane.py stage L segs_json i n_lo n_hi da_lo da_hi step [star 0/1] [props_json]
st=sys.argv[1]; L=int(sys.argv[2]); S=json.loads(sys.argv[3]); i=int(sys.argv[4])
nl,nh,al,ah,stp=map(int,sys.argv[5:10]); need=sys.argv[10]=='1' if len(sys.argv)>10 else True
props=json.loads(sys.argv[11]) if len(sys.argv)>11 else None
P=f"res://scenes/stages/stage{st}/Stage{st}.tscn"
n0=S[i][1]-S[i][0]; c=[]; k=[]
for n in range(nl,nh):
  for da in range(al,ah+1,stp):
    s=[list(x) for x in S]; dn=n-n0
    s[i][1]+=dn
    for j in range(i+1,len(s)):
      s[j][0]+=dn+(da if j>=i+1 else 0); s[j][1]+=dn+da
    d={"L":L,"thrust":flat(s)}
    if props: d["props"]=props
    c.append(d); k.append((n,da))
r=run(P,c,2500)
print("cols da",list(range(al,ah+1,stp))[0],"..",ah,"step",stp)
for n in range(nl,nh):
  row=[x for kk,x in zip(k,r) if kk[0]==n]
  print(f"{n:4d}",''.join(('S' if x[1] else 'w') if x[0] else '.' for x in row), "*" if n==n0 else "")

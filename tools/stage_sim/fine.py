import sys,math,json,collections
from scan import *
kw=json.loads(sys.argv[1]); l=layout(**kw)
fmax=int(round(l.fuel*60))
print('idle',run(l,[],True)[:2])
grid={}
for s in range(0,90,2):
    row=''
    for d in range(4,fmax+12,4):
        r=run(l,[s,s+d],True)
        grid[(s,d)]=r
        row+={'WIN':'#','MOON':'m','PLANET':'p','HAZARD':'h','MAP_OUT':'.','TIMEOUT':'t'}[r[0]]
    print(f"{s:3d} {row}")
wins=[(k,v) for k,v in grid.items() if v[0]=='WIN']
print('wins',len(wins))
nm=[k for k,v in wins if run(l,[k[0],k[0]+k[1]],False)[0]=='WIN']
print('wins without moon', len(nm), nm[:20])

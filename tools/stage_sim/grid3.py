# (시작,길이) WIN 지도. 인자: layout kwargs JSON (G 포함)
import sys,json
from explore3 import *
l=layout(**json.loads(sys.argv[1])); fm=int(round(l.fuel*60))
print('idle',run(l,[])[:2], 'fuel frames',fm)
sym={'WIN':'#','PLANET':'p','HAZARD':'h','MAP_OUT':'.','TIMEOUT':'t'}
print('    d='+''.join(str((d//10)%10) for d in range(4,fm+1,2)))
for s in range(0,130,4):
    print(f"{s:3d} "+''.join(sym[run(l,[s,s+d])[0]] for d in range(4,fm+1,2)))

# 주어진 레이아웃+Goal의 1펄스 WIN 지도(lag 0·1 모두 WIN인 것만 '#', lag0만 '+'). python wins5.py '<layout json>'
import sys,json
from explore5b import *
l=layout(**json.loads(sys.argv[1]))
print('idle',run(l,[],maxf=1200)[:2])
S=range(int(sys.argv[2]) if len(sys.argv)>2 else 0,300,3); D=range(3,int(l.fuel*60)+1,3)
print('     '+''.join(str(d//10%10) if d%30==0 else ' ' for d in D))
tot=0
for s in S:
    row=''
    for d in D:
        a=run(l,[s,s+d],maxf=1200)[0]=='WIN'; b=run(l,[s,s+d],maxf=1200,lag=1)[0]=='WIN'
        row+='#' if a and b else '+' if a else '-' if b else '.'; tot+=a and b
    if '#' in row or '+' in row: print(f'{s:4d} '+row)
print('robust wins',tot)

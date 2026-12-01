# Stage4: (시작,길이)별 "블랙홀에서 R만큼 떨어진 원을 나가는 지점의 각도"(10도 단위 문자). B=코어, .=못 나감
import sys,json,math
from sim3 import *
from explore4 import layout
def exit_angle(l,th,R):
    r=run(l,th,trace=True,maxf=1200); P=l.planets[0]['p']
    if r[0]=='PLANET': return 'B'
    inside=False
    for x,y in r[3]:
        d=math.hypot(x-P[0],y-P[1])
        if d<R-5: inside=True
        if inside and d>R: return math.degrees(math.atan2(y-P[1],x-P[0]))%360
    return '.'
if __name__=='__main__':
    kw=json.loads(sys.argv[1]); R=float(sys.argv[2])
    for k in ('ship','v0'): kw[k]=tuple(kw[k])
    for P in kw['planets']: P['p']=tuple(P['p'])
    l=layout(**kw); print('idle',run(l,[])[:2])
    D=range(3,int(l.fuel*60)+1,3)
    print('     '+''.join(f'{d:<4d}' for d in D[::1]))
    for s in range(0,int(sys.argv[3]) if len(sys.argv)>3 else 90,6):
        row=''
        for d in D:
            a=exit_angle(l,[s,s+d],R); row+=(f'{a:<4}' if isinstance(a,str) else f'{int(a):<4d}')
        print(f'{s:4d} '+row)

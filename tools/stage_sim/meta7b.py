# Stage 7 배치 메타 탐색 2: 직선 경로에서 150px 이상 떨어진 Goal(달이 크게 꺾어야 닿음)
import itertools
from goalmap7 import main
res=[]
for w, y0, R, ms, ps in itertools.product([0.6,-0.6],[540],[190,230],[4000000,7000000],[(2000000,130),(4500000,200)]):
    lay={"ship":[90,y0],"v0":[50,0],"fuel":2.0,
         "planet":{"p":[600,330],"s":ps[0],"r":ps[1],"md":60,"b":45},
         "moon":{"c":[600,330],"R":R,"w":w,"phase":3.14159,"s":ms,"r":150,"md":40},"gapmin":120,"linemin":120}
    o=main(lay,2)
    if o: res.append((o,w,y0,R,ms,ps)); print(o,w,y0,R,ms,ps,flush=True)
res.sort(key=lambda r:r[0][0],reverse=True)
print('BEST'); [print(r) for r in res[:8]]

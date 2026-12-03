# Stage 7 배치 메타 탐색 3: 느린 달(w 0.3, 주기 21초) — R이 frame 0으로 되돌리므로 긴 주기도 기다릴 필요 없음
import itertools
from goalmap7 import main
res=[]
for w, y0, R, ms, ps in itertools.product([0.3,-0.3],[540],[190,230],[4000000,7000000],[(2000000,130),(4500000,200)]):
    lay={"ship":[90,y0],"v0":[50,0],"fuel":2.0,
         "planet":{"p":[600,330],"s":ps[0],"r":ps[1],"md":60,"b":45},
         "moon":{"c":[600,330],"R":R,"w":w,"phase":3.14159,"s":ms,"r":150,"md":40},"gapmin":200,"Lstep":12,"linemin":120}
    o=main(lay,2)
    if o: res.append((o,w,y0,R,ms,ps)); print(o,w,y0,R,ms,ps,flush=True)
res.sort(key=lambda r:r[0][0],reverse=True)
print('BEST'); [print(r) for r in res[:8]]

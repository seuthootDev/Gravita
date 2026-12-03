# Stage 7 배치 메타 탐색: 여러 배치에서 goalmap7 최고 Goal의 출발 창을 비교
import itertools, json, time
from goalmap7 import main
res=[]
for w, ps, ms, y0, R in itertools.product([0.6,-0.6],[(1500000,120),(4500000,200)],[3000000,5500000],[430,520],[170,210]):
    lay={"ship":[90,y0],"v0":[50,0],"fuel":2.0,
         "planet":{"p":[620,300],"s":ps[0],"r":ps[1],"md":60,"b":45},
         "moon":{"c":[620,300],"R":R,"w":w,"phase":3.14159,"s":ms,"r":150,"md":40},
         "gapmin":120}
    o=main(lay,3)
    if o: res.append((o[:2],w,ps,ms,y0,R)); print(o[0],w,ps,ms,y0,R,flush=True)
res.sort(key=lambda r:(r[0][0],r[0][1]),reverse=True)
print('BEST'); [print(r) for r in res[:8]]

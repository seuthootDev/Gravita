# Stage 7 배치 메타 탐색 5: 연료 50% 미만 WIN이 있는 Goal은 버린다(지름길 금지)
import itertools
from goalmap7 import main
for v, w, ps in itertools.product([50,110,150],[0.3,-0.3],[(2000000,130),(4500000,200)]):
    lay={"ship":[90,450],"v0":[v,0],"fuel":2.0,
         "planet":{"p":[600,240],"s":ps[0],"r":ps[1],"md":60,"b":45},
         "moon":{"c":[600,240],"R":190,"w":w,"phase":3.14159,"s":4000000,"r":150,"md":40},
         "gapmin":200,"Lstep":12,"linemin":60,"lenr":[0,121,8],"cheap":0.5}
    print(main(lay,3),v,w,ps,flush=True)

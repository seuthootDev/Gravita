# Stage 7 배치 메타 탐색 4: 초기 속도를 올려 "바로 출발 + 느린 표류"로 달을 만나는 길을 없앤다
import itertools
from goalmap7 import main
for v, w, ms in itertools.product([110,150],[0.3,-0.3],[4000000,7000000]):
    lay={"ship":[90,450],"v0":[v,0],"fuel":2.0,
         "planet":{"p":[600,240],"s":2000000,"r":130,"md":60,"b":45},
         "moon":{"c":[600,240],"R":190,"w":w,"phase":3.14159,"s":ms,"r":150,"md":40},
         "gapmin":200,"Lstep":12,"linemin":100,"lenr":[8,121,8]}
    print(main(lay,3),v,w,ms,flush=True)

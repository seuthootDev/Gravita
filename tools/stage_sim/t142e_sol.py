# T142e Stage 115 해법 셋 확인(sim36): 기본·별·아이템(청색 거성 능력 무효)
import numpy as np, sim36, t142e_lay2 as t, t142e_fchk as fc
SOL = (46, [171, 185]); STAR = (46, [163, 171]); ITEM = (100, [130, 164])
if __name__ == "__main__":
  for nm, (L, th), l in (('base', SOL, t.base()), ('star', STAR, t.base()), ('item', ITEM, fc.V(t.base(), 'giant_off'))):
      q = sim36.run(l, [th[0]], [th[1]], L=L, maxf=L + 2000)
      print(nm, 'res', q['res'][0], 'fr', q['fr'][0], 'fuel_left', round(float(q['fuel'][0]), 3), 'got', q['got'][0], 'bo', q['bounces'][0], 'fin_f', q['fin_f'][0], 'board', q['board_f'][0])

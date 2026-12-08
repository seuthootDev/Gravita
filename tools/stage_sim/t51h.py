# T51 별 자리 재검(Goal 켬): 후보마다 table()의 WIN·별 WIN, 별 WIN의 A1·N1·d 범위. 사용: python t51h.py J3c "x,y;x,y"
import sys, numpy as np, t51c
for s in sys.argv[2].split(';'):
    x, y = [int(v) for v in s.split(',')]
    t51c.setup(sys.argv[1], star=(x, y)); rows, W, got, used, fr, _ = t51c.table(); G = W & got
    if not G.any(): print((x, y), 'WIN', W.sum(), 'star 0'); continue
    r = rows[G]
    print((x, y), 'WIN', W.sum(), 'star', G.sum(), '%.1f%%' % (100*G.sum()/W.sum()), 'A1 %d-%d N1 %s d %d-%d m %s flight max %.1f' % (
        r[:, 4].min(), r[:, 4].max(), sorted(set(r[:, 5].tolist())), r[:, 6].min(), r[:, 6].max(), sorted(set(r[:, 7].tolist())), (fr[G].max()-t51c.LF)/60))

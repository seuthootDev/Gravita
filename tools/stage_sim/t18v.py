# T18: 배치 dict를 인자로 받아 t18c 표 + 검사.
import sys, t18s as T, t18c as C
def lay_of(ship=(90,130), P=(450,360), bh=(150,500), EA=(779,290), XA=(654,70), EB=(627,423), XB=(174,380), G=(836,179), offa=(25,15), offb=(-6,29), star=(745,125), fuel=1.5):
    base = dict(T.BASE, ship=ship, planets=[dict(p=P, cls=1)], bh=[bh], fuel=fuel)
    return T.mk(base, EA, XA, EB, XB, G, offa, offb, star=star)
if __name__ == '__main__':
    lay = lay_of(**eval('dict(%s)' % (sys.argv[1] if len(sys.argv) > 1 else '')))
    C.by_len(lay); C.table(lay); print(T.checks(lay))

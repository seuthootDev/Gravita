import t96i as I, time, sys
t = time.time()
for kw in [dict(), dict(phi=0), dict(phi=20), dict(h=70), dict(M=(1010, 200))]:
    lay = I.build(**kw); print(kw, lay['G'], lay['wb'][2], I.evaluate(lay), '%.0fs' % (time.time()-t), flush=True)

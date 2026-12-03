# T15b: 스테이지 레이아웃 평가 도우미. wins(lay) → (A,B,fuel%,star,frames) 목록.
import numpy as np, simb
def wins(lay, L=0, amax=None, step=2, **kw):
    A,B,res,fr,u,got = simb.grid(lay, L, amax, step, **kw)
    w = res==1
    return [(int(a),int(b),round(float(x)*100),bool(g),int(f)) for a,b,x,g,f in zip(A[w],B[w],u[w],got[w],fr[w])]
def summary(lay, L=0, amax=None, step=2, lo=40, hi=85, **kw):
    W = wins(lay, L, amax, step, **kw)
    ok = [w for w in W if lo<=w[2]<=hi and w[3]]
    cheap = [w for w in W if w[2]<lo]
    idle = simb.run(lay, L, [0], [0])[0][0]
    print(f"wins={len(W)} ok(star,{lo}-{hi}%)={len(ok)} cheap(<{lo}%)={len(cheap)} idle={idle}")
    return W, ok

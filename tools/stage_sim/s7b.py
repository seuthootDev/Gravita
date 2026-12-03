import numpy as np, collections
from sim7 import run
def lay(G=(880,380), fuel=2.0, star=None):
    return {"ship": [90, 450], "v0": [50, 0], "fuel": fuel, "G": G, "star": star,
         "planet": {"p": [600, 240], "s": 2.7e6, "r": 200, "md": 60, "b": 40},
         "moon": {"c": [600, 240], "R": 190, "w": 0.3, "phase": 4.58159, "s": 1.1e6, "r": 130, "md": 40}}
def grid(l, Ls=range(0,1257,6), offs=(0,10,20,40), lens=range(0,121,4)):
    g=[(L,o,n) for L in Ls for o in offs for n in lens]
    Lv=np.array([x[0] for x in g]); A=Lv+np.array([x[1] for x in g]); B=A+np.array([x[2] for x in g])
    res,fr,fuel,got,_=run(l,Lv,A,B,maxf=1800,goal=tuple(l['G']),star=l['star'])
    return Lv,A,B,res,fr,l['fuel']-fuel,got

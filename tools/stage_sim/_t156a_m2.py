import sys, json, os; os.environ['NO2']='1'; import t156a_g as g
f=sys.argv[1]; C=json.load(open(f)); R=[]
for i,(o,l,S) in enumerate(C):
    r=g.score(l,S,n=9600); R.append([r,l,r.get('sol',S)]); print(i, {k:r.get(k) for k in ('Lw','dens','drop','steam','idle','band','sol','s','ibad','short')},flush=True)
R.sort(key=lambda x:-x[0]['s']); json.dump(R,open(sys.argv[2],'w'))

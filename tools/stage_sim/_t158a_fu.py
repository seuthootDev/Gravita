# T158a: 층 1·2 탱크를 방 밀기 몫만큼 늘렸을 때 창·거름. python _t158a_fu.py f1 f2
import sys,json,copy,t158a_g as g
o,l,S=json.load(open('t158a_lead4.json'))[0]
for f1,f2 in [(float(a),float(b)) for a,b in zip(sys.argv[1::2],sys.argv[2::2])]:
    l2=copy.deepcopy(l); l2['fu'][0]=f1; l2['fu'][1]=f2; print(f1,f2,g.score(l2),flush=True)

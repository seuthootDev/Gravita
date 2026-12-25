import json, numpy as np, t156c_g as G
o, l, S = json.load(open('t156c_c.json'))[0]; SOL = [200, 20, 33, 178, 7]; print('STAR_R', G.F.M.STAR_R)
q, TB = G.xy(l, SOL); TB = TB[:int(q['fr'][0])]; print('base res', q['res'][0], 'fr', q['fr'][0], 'goal', l['G'])
for sv in ([200,20,33,178,12],[200,20,33,178,20],[200,20,33,178,35],[192,10,34,182,35],[200,20,33,150,7],[200,20,33,200,7]):
    qv, T = G.xy(l, sv); T = T[:int(qv['fr'][0])]; d = [np.hypot(TB[:,0]-p[0], TB[:,1]-p[1]).min() for p in T[::5,:2]]
    print(sv, 'res', qv['res'][0], 'fr', qv['fr'][0], 'maxdev', round(max(d)), 'at', T[::5][int(np.argmax(d)), :2].round())

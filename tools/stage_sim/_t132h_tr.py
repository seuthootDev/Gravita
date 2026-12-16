import numpy as np, sim33, t132h_lay as Y
Y.WB = (0,0,1440,756)
lay = Y.main1(); lay['tess']['hole'] = [(-500.0,-500.0)]
for L in (0, 60, 120, 180, 240):
    o = sim33.run(lay,[L],[L],L=L,maxf=L+900,trace=True); tr=o['tr']
    print('L',L,o['res'],o['fr'], ' '.join('(%.0f,%.0f)'%(float(t[0][0]),float(t[1][0])) for t in tr[100::25]))

import sim36, _inb_s111 as M
l = M.lay()
for o in l['comet'] + l['ast']: o['p'] = [round(o['p'][0], 2), round(o['p'][1], 2)]
for nm, L, th, it in [('base', 176, [184,212,388,409], 0), ('star', 176, [176,206,344,350], 0), ('item', 90, [98,126,302,323], 1), ('item-no', 90, [98,126,302,323], 0)]:
    import copy; ll = copy.deepcopy(l)
    if it: ll['comet'][0]['item'] = 'ability_off'
    q = sim36.run(ll, [th[0]], [th[1]], A2=[th[2]], B2=[th[3]], L=L, maxf=L+1300)
    print(nm, q['res'][0], q['fr'][0], round(float(q['fuel'][0]),3), q['got'][0])

import sys, json, t156c_g as G, t152c_g as g
o, l, S = json.load(open(sys.argv[1]))[int(sys.argv[2])]
for s in json.loads(sys.argv[3]):
    nd2 = int(G.go(g.rm(l, ('turret', G.TK)), [[x] for x in s])['res'][0] == 1)
    print(s, 'bd', g.bands(l, s), 'fu', round(G.fuel_use(l, s), 2), 'nd2', nd2, flush=True)

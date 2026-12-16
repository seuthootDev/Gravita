import sys, json, t132h_ps as P, t132h_s as S, t132h_lay as Y
S.setup(json.load(open(sys.argv[1])))
print(P.wins(P.el_lay({}), stop=False))

import sys, json, re
c = json.load(open(sys.argv[1])); s = open('t137h_lay.py', encoding='utf-8').read(); R = lambda x: round(float(x), 2)
s = re.sub(r"\nG = \([^)]*\)", f"\nG = ({R(c['G'][0])}, {R(c['G'][1])})", s, count=1)
rf = c['rf']; s = re.sub(r"REFL = dict\(p=\([^)]*\), ang=[-0-9.]+,", f"REFL = dict(p=({R(rf['p'][0])}, {R(rf['p'][1])}), ang={rf['ang']},", s, count=1)
s = re.sub(r"WORM = \[\(([^)]*)\), \([^)]*\)\]", f"WORM = [(\\1), ({R(c['W2'][0])}, {R(c['W2'][1])})]", s, count=1)
s = re.sub(r"FUEL = [0-9.]+;", f"FUEL = {c['fuel']};", s, count=1)
for t in c['las']:
    s = re.sub(r"(dict\(p=\(%s, %s\), kind='laser', )aim=[-0-9.]+, reach=([0-9.]+), period=240, phase=[0-9.]+\)" % (re.escape(str(R(t['p'][0]))), re.escape(str(R(t['p'][1])))),
               f"\\1aim={t['aim']}, reach=\\2, period=240, phase={t['phase']})", s, count=1)
open('t137h_lay.py', 'w', encoding='utf-8', newline='\n').write(s)

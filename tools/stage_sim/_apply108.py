# main1 json → t137h_lay.py constants (V0, PULSAR, LAS[0:2], WIND, OH)
import sys, json, re
l = json.load(open(sys.argv[1])); s = open('t137h_lay.py', encoding='utf-8').read()
R = lambda x: round(float(x), 2)
s = re.sub(r"V0 = \([^)]*\)", f"V0 = ({R(l['v0'][0])}, {R(l['v0'][1])})", s, 1)
p = l['pulsar'][0]
s = re.sub(r"PULSAR = dict\(p=\([^)]*\), on=1.0, off=1.0, phase=[0-9.]+,", f"PULSAR = dict(p=({R(p['p'][0])}, {R(p['p'][1])}), on=1.0, off=1.0, phase={round(p['phase'], 3)},", s, 1)
lines = s.split('\n')
for i, ln in enumerate(lines):
    for j in (0, 1):
        t = l['turret'][j]
        if f"dict(p=({t['p'][0]:.2f}, {t['p'][1]:.2f}), kind='laser'" in ln or f"dict(p=({R(t['p'][0])}, {R(t['p'][1])}), kind='laser'" in ln:
            lines[i] = re.sub(r"aim=[-0-9.]+, reach=([0-9.]+), period=240, phase=[0-9.]+\)", f"aim={t['aim']}, reach=\\1, period=240, phase={t['phase']})", ln)
s = '\n'.join(lines)
w = l['wind'][0]
s = re.sub(r"WIND = dict\(p=\([^)]*\), size=\(([^)]*)\), ang=[-0-9.]+,", f"WIND = dict(p=({R(w['p'][0])}, {R(w['p'][1])}), size=(\\1), ang={w['ang']},", s, 1)
h = l['tess']['hole'][0]; s = re.sub(r"OH = \([^)]*\)", f"OH = ({R(h[0])}, {R(h[1])})", s, 1)
open('t137h_lay.py', 'w', encoding='utf-8', newline='\n').write(s)

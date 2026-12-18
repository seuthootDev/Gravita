"""C20 (INBOX 2026-12-19 01:03): a repeating drift obstacle (DriftObstacle/Comet with drift_period > 0) teleports
from its end point back to its start point, so both points must lie outside world_bounds by the body's visual
radius (DANGER ring 22.5 -> 24 px); a comet also by its tail (BodyClass.COMET_TAIL_LEN 140).
Prints one line per offender (empty output = OK)."""
import glob, re
R, TAIL = 24.0, 140.0
VEC = r'Vector2\(\s*([-\d.e]+)\s*,\s*([-\d.e]+)\s*\)'
def outside(x, y, wb, m):
    x0, y0, w, h = wb
    return x <= x0 - m or x >= x0 + w + m or y <= y0 - m or y >= y0 + h + m
out = []
for f in sorted(glob.glob('scenes/stages/stage*/Stage*.tscn')):
    s = open(f, encoding='utf-8').read()
    ext = {i: p for p, i in re.findall(r'\[ext_resource [^\]]*path="([^"]+)"[^\]]*id="([^"]+)"\]', s)}
    m = re.search(r'world_bounds = Rect2\(([^)]*)\)', s)
    if not m: continue
    wb = [float(v) for v in m.group(1).split(',')]
    for blk in re.split(r'\n(?=\[node )', s):
        per = re.search(r'^drift_period = ([-\d.e]+)', blk, re.M)
        if not per or float(per.group(1)) <= 0: continue
        name = re.search(r'name="([^"]+)"', blk).group(1)
        if re.search(r'^use_orbit = true', blk, re.M): continue
        inst = re.search(r'instance=ExtResource\("([^"]+)"\)', blk)
        src = ext.get(inst.group(1), '') if inst else ''
        par = re.search(r'parent="([^"]*)"', blk)
        if par and par.group(1) != '.': out.append(f'{f}:{name}: nested drift node (check by hand)'); continue
        p = re.search(r'^position = ' + VEC, blk, re.M); v = re.search(r'^drift_velocity = ' + VEC, blk, re.M)
        if not v:
            v = re.search(r'^drift_velocity = ' + VEC, open(src.replace('res://', ''), encoding='utf-8').read(), re.M) if src else None
        px, py = (float(p.group(1)), float(p.group(2))) if p else (0.0, 0.0)
        vx, vy = float(v.group(1)), float(v.group(2)); T = float(per.group(1))
        mg = R + (TAIL if 'Comet' in src else 0.0)
        for tag, (x, y) in (('start', (px, py)), ('end', (px + vx*T, py + vy*T))):
            if not outside(x, y, wb, mg): out.append(f'{f}:{name}: {tag} ({x:.0f},{y:.0f}) inside bounds+{mg:.0f}')
print('\n'.join(out))

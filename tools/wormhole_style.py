"""C19: wormhole endpoint art must match its link's pair_style.

pair_style = 1 (Amber dotted line) -> both endpoints use wormhole_amber.svg.
pair_style = 0 / unset (Blue)      -> both endpoints use the default wormhole.svg.
Prints one token per mismatch (empty output = pass). Usage: python tools/wormhole_style.py
"""
import glob
import re

AMBER = "res://assets/svg/space/wormhole_amber.svg"


def parse(path):
    text = open(path, encoding="utf-8").read()
    ext = {m.group(2): m.group(1) for m in re.finditer(r'\[ext_resource[^\]]*path="([^"]+)"[^\]]*id="([^"]+)"', text)}
    blocks = re.split(r'(?m)^(?=\[node )', text)
    sprite_tex = {}  # endpoint node name -> texture path override
    links = []
    for b in blocks:
        h = re.match(r'\[node name="([^"]+)"[^\]]*\]', b)
        if not h:
            continue
        pm = re.search(r'parent="([^"]*)"', h.group(0))
        name, parent = h.group(1), pm and pm.group(1)
        if name == "Sprite2D" and parent and parent != ".":
            t = re.search(r'(?m)^texture = ExtResource\("([^"]+)"\)', b)
            if t:
                sprite_tex[parent] = ext.get(t.group(1), "")
        if 'WormholeLink.gd' in ext.get((re.search(r'(?m)^script = ExtResource\("([^"]+)"\)', b) or [None, ""])[1], ""):
            a = re.search(r'(?m)^a_path = NodePath\("\.\./([^"]+)"\)', b)
            bb = re.search(r'(?m)^b_path = NodePath\("\.\./([^"]+)"\)', b)
            st = re.search(r'(?m)^pair_style = (\d+)', b)
            links.append((name, a and a.group(1), bb and bb.group(1), int(st.group(1)) if st else 0))
    return sprite_tex, links


bad = []
for sc in sorted(glob.glob("scenes/stages/stage*/Stage*.tscn")):
    stage = re.search(r'Stage(\d+)\.tscn', sc).group(1)
    tex, links = parse(sc)
    for name, a, b, style in links:
        for ep in (a, b):
            if not ep:
                continue
            amber = tex.get(ep, "") == AMBER
            if style == 1 and not amber:
                bad.append(f"{stage}:{ep}(amber-link,default-art)")
            if style != 1 and amber:
                bad.append(f"{stage}:{ep}(blue-link,amber-art)")
print(" ".join(bad))

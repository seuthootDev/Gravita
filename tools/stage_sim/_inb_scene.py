# INBOX 01:03 씬 고치기: Stage 111 혜성·소행성 / Stage 92 소행성 → 흐름 노드
import re, _inb_s111 as A, _inb_s92p as B
def block(name, ext, o):
    return (f'[node name="{name}" parent="." instance=ExtResource("{ext}")]\n'
            f'position = Vector2({round(o["p"][0], 2)}, {round(o["p"][1], 2)})\n'
            f'drift_velocity = Vector2({o["v"][0]}, {o["v"][1]})\n'
            f'drift_period = {round(o["period"], 4)}\ndrift_phase = {o["phase"]}\n')
def patch(path, pat, new):
    s = open(path, encoding='utf-8').read(); s2, k = re.subn(pat, new, s, count=1, flags=re.S); assert k == 1, path
    open(path, 'w', encoding='utf-8', newline='\n').write(s2)
l = A.lay()
nb = '\n'.join(block('Comet' if i == 0 else f'Comet{i+1}', 'cm', c) for i, c in enumerate(l['comet'])) + '\n' + \
     '\n'.join(block('Asteroid' if i == 0 else f'Asteroid{i+1}', 'ast', c) for i, c in enumerate(l['ast'])) + '\n'
patch('../../scenes/stages/stage111/Stage111.tscn', r'\[node name="Comet".*?(?=\[node name="BlueJet")', nb)
nb = '\n'.join(block(f'Asteroid{i+1:02d}', 'ast', a) for i, a in enumerate(B.shifted(39))) + '\n'
patch('../../scenes/stages/stage92/Stage92.tscn', r'\[node name="Asteroid01".*?(?=\[node name="Ship")', nb)

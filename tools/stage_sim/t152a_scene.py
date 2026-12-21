# T152a: t152a_c.json → scenes/stages/stage131/Stage131.tscn + 마감 확인(해법 셋·혜성 하나만 무효 창·아이템 방치). python t152a_scene.py [chk]
import os, sys, json, copy, numpy as np, sim42, t152a_g as g, t152a_fine as f
_, l0, _ = json.load(open('t152a_c.json'))[0]; l = g.full(l0)
SOL = [180, 74, 17, 127, 6]; STAR = [180, 90, 19, 111, 12]; ITEM = [12, 50, 19, 154, 18]; SP = (1112.0, 226.0)
def ab(s, base=0): L, a, n, gp, m = s; L += base; return L, [L+a, L+a+n, L+a+n+gp, L+a+n+gp+m]
def one(l, s, base=0, **kw): L, t = ab(s, base); q = sim42.run(dict(l, star=SP), [t[0]], [t[1]], A2=[t[2]], B2=[t[3]], L=L, maxf=L + 1200, **kw); return int(q['res'][0]), int(q['fr'][0]), round(float(1 - q['used'][0]), 2), bool(q['got'][0])
def com(k): m = copy.deepcopy(l); m['comet'][k]['item'] = 'ability_off'; return m
hits = [(k, b) for b in (0, 240, 480) for k in range(3) if one(com(k), ITEM, b)[0] == 1 and one(l, ITEM, b)[0] != 1]; K, BASE = hits[0]; print('item comet', hits)
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def thr(s, b=0): return "PackedInt32Array(" + ", ".join(map(str, ab(s, b)[1])) + ")"
def nd(n, res, pos, **kw): return f'[node name="{n}" parent="." instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
pl = l['planets'][0]; pu = l['pulsar'][0]; w = l['wind'][0]; la, ra = l['turret']
b = nd('PlanetM', 'rock', pl['p'], size_class=pl['cls']) + '[node name="GravityViz" type="Node2D" parent="PlanetM"]\nscript = ExtResource("4")\n\n'
b += nd('SolarWind', 'solar', w['p'], rotation=round(float(np.radians(w['ang'])), 6), size=v(w['size'])) + nd('ChargeStation', 'ch', l['charger'][0])
b += nd('PulsarMs', 'ms', pu['p'], on_seconds=pu['on'], off_seconds=pu['off'], phase_seconds=pu['phase'])
for n, r, t in (('Laser', 'laser', la), ('RapidLaser', 'rapid', ra)): b += nd(n, r, t['p'], aim_deg=t['aim'], reach=float(t['reach']), period_frames=t['period'], phase_seconds=t['phase'])
for k, q in enumerate(l['comet']): b += nd(f'Comet{k+1}', 'comet', q['p'], drift_velocity=f"Vector2({q['v'][0]}, {q['v'][1]})", drift_period=q['period'], drift_phase=q['phase'])
b += nd('Ship', '2', l['ship'], initial_velocity=v(l['v0']))
b += f'''[node name="Goal" type="Area2D" parent="."]
position = {v(l['G'])}
collision_layer = 0

[node name="Sprite" type="Sprite2D" parent="Goal"]
scale = Vector2(0.59, 0.59)
texture = ExtResource("5")

[node name="GoalShape" type="CollisionShape2D" parent="Goal"]
shape = SubResource("CircleShape2D_1")

''' + nd('StarPickup', 'star', SP)
so = 'res://scenes/objects/space_objects/'; PS = 'PackedScene'
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PS, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PS, 'res://scenes/objects/planets/Planet_Rocky.tscn', 'rock'), (PS, so+'WindBelt_Solar.tscn', 'solar'), (PS, so+'ChargeStation.tscn', 'ch'),
       (PS, so+'Pulsar_Ms.tscn', 'ms'), (PS, so+'Turret_Laser.tscn', 'laser'), (PS, so+'Turret_Rapid.tscn', 'rapid'), (PS, so+'Obstacle_Comet.tscn', 'comet'),
       ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'), (PS, so+'StarPickup.tscn', 'star'), (PS, 'res://scenes/ui/HUD.tscn', 'hud')]
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for t, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage131" type="Node2D"]
script = ExtResource("1")
stage_id = "stage131"
display_name = "S131_NAME"
fuel_seconds = {l['fuel']}
world_bounds = Rect2(0, 0, {l['wb'][2]}, {l['wb'][3]})
max_speed = {l['vmax']}
solution_thrust = {thr(SOL)}
launch_frame = {SOL[0]}
star_solution_thrust = {thr(STAR)}
star_launch_frame = {STAR[0]}
item_solution_thrust = {thr(ITEM, BASE)}
item_launch_frame = {ITEM[0] + BASE}
item_solution_items = {{
"Comet{K+1}": "ability_off"
}}

''' + b + '''[node name="BG" type="CanvasLayer" parent="."]
layer = -1000

[node name="Background" type="ColorRect" parent="BG"]
material = ExtResource("6")
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2

[node name="HUD" parent="." instance=ExtResource("hud")]
'''
os.makedirs('../../scenes/stages/stage131', exist_ok=True)
open('../../scenes/stages/stage131/Stage131.tscn', 'w', encoding='utf-8', newline='\n').write(s)
for n, S, q, bs in (('base', SOL, l, 0), ('star', STAR, l, 0), ('item', ITEM, com(K), BASE), ('item without', ITEM, l, BASE)): print(n, ab(S, bs), one(q, S, bs))
if 'chk' in sys.argv:
    X = f.Xw(l0, 17, 4000, 4); w = f.W_(l0, X); V = g.wins(X, w); q = g.go(dict(l0, star=SP), V.T); print('star/win', round(float(q['got'].mean()), 3), 'window', w.any(1).mean(), 'peak speed', q['peak'].max().round())
    vc = f.W_(g.off(l0, 'cs'), X); print('comet off all', vc.any(1).mean(), '-> one comet over 720f', round(float((2*w.any(1).mean() + vc.any(1).mean())/3), 3))
    bad = {}; print('idle', g.idle(l0))
    for n, k in (('M', ('planets', 0)), ('ms', ('pulsar', 0))):
        for it in ('gravity_down', 'gravity_off', 'gravity_up', 'gravity_invert', 'ability_off'):
            z = g.idle(g.off(l0, k, it))
            if z: bad[n + ':' + it] = z
    for n, k in g.VAR + [('laser', ('turret', 0))]:
        z = g.idle(g.off(l0, k))
        if z: bad[n] = z
    print('idle with one item', bad)

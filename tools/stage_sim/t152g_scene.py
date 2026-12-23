# T152g: t152g_c.json[0] → scenes/stages/stage137/Stage137.tscn + 마감 확인(sim42 직접). python t152g_scene.py [write] [chk]
import os, sys, json, math, numpy as np, sim42, t152g_g as f
g = f.g; _, l, _ = json.load(open('t152g_c.json'))[0]
SOL = json.loads(os.environ.get('SOL', '[260, 127, 9, 34, 22]')); STAR = json.loads(os.environ.get('STAR', '[260, 124, 9, 36, 23]')); SP = tuple(json.loads(os.environ.get('SP', '[1440.0, 170.0]')))
ITEM = json.loads(os.environ.get('ITEM', '[392, 10, 18, 233, 25]'))
def ab(s): L, a, n, gp, m = s; return L, [L+a, L+a+n, L+a+n+gp, L+a+n+gp+m]
def one(m, s, **kw): L, t = ab(s); q = sim42.run(dict(m, star=SP), [t[0]], [t[1]], A2=[t[2]], B2=[t[3]], L=L, maxf=L + 1400, **kw); return int(q['res'][0]), int(q['fr'][0]), round(float(1 - q['used'][0]), 2), bool(q['got'][0])
def it_(m): return g.off(m, ('sun', 0))  # 청색 거성 능력 무효
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def thr(s): return "PackedInt32Array(" + ", ".join(map(str, ab(s)[1])) + ")"
def nd(n, res, pos, parent='.', **kw): return f'[node name="{n}" parent="{parent}" instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
def rel(t): a = math.radians(t['aim']); return (math.cos(a)*t['reach'], math.sin(a)*t['reach'])
P = l['planets'][0]; su = l['sun'][0]; wd, st, gn = l['turret']
assert wd['dep']['kind'] == 'wind' and wd.get('strong') and st['dep']['kind'] == 'storm' and not st.get('strong') and gn['kind'] == 'gun' and gn['up'] and gn['target'] == 0 and su.get('strong')
b = nd('PlanetS', 'rock', P['p'], size_class=P['cls']) + '[node name="GravityViz" type="Node2D" parent="PlanetS"]\nscript = ExtResource("4")\n\n'
b += nd('BlueGiant', 'giant', su['p'], phase_seconds=su['phase'])
b += nd('DeployStrong', 'deps', wd['p'], aim_deg=wd['aim'], reach=wd['reach'], period_frames=wd['period'], phase_seconds=wd['phase'])
b += nd('Payload', 'solar', rel(wd), parent='DeployStrong', rotation=round(math.radians(wd['dep']['ang']), 6), size=f"Vector2({wd['dep']['size'][0]}, {wd['dep']['size'][1]})", accel=wd['dep']['acc'])
b += nd('Deploy', 'dep', st['p'], aim_deg=st['aim'], reach=st['reach'], period_frames=st['period'], phase_seconds=st['phase'])
b += nd('Payload', 'storm', rel(st), parent='Deploy', radius=st['dep']['r'])
b += nd('Gun', 'gun', gn['p'], aim_deg=gn['aim'], reach=gn['reach'], period_frames=gn['period'], phase_seconds=gn['phase'], target='NodePath("../PlanetS")')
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
so = 'res://scenes/objects/space_objects/'; pp = 'res://scenes/objects/planets/'; PS = 'PackedScene'
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PS, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PS, pp+'Planet_Rocky.tscn', 'rock'), (PS, so+'BlueGiant.tscn', 'giant'),
       (PS, so+'Turret_DeployStrong.tscn', 'deps'), (PS, so+'WindBelt_Solar.tscn', 'solar'), (PS, so+'Turret_Deploy.tscn', 'dep'), (PS, so+'PlasmaStorm.tscn', 'storm'), (PS, so+'Turret_Gun.tscn', 'gun'),
       ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'), (PS, so+'StarPickup.tscn', 'star'), (PS, 'res://scenes/ui/HUD.tscn', 'hud')]
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for t, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage137" type="Node2D"]
script = ExtResource("1")
stage_id = "stage137"
display_name = "S137_NAME"
fuel_seconds = {l['fuel']}
world_bounds = Rect2(0, 0, {l['wb'][2]}, {l['wb'][3]})
max_speed = {l['vmax']}
solution_thrust = {thr(SOL)}
launch_frame = {SOL[0]}
star_solution_thrust = {thr(STAR)}
star_launch_frame = {STAR[0]}
item_solution_thrust = {thr(ITEM)}
item_launch_frame = {ITEM[0]}
item_solution_items = {{
"BlueGiant": "ability_off"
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
if 'write' in sys.argv:
    os.makedirs('../../scenes/stages/stage137', exist_ok=True)
    open('../../scenes/stages/stage137/Stage137.tscn', 'w', encoding='utf-8', newline='\n').write(s); print('written')
for n, S_, q in (('base', SOL, l), ('star', STAR, l), ('item', ITEM, it_(l)), ('item without', ITEM, l)): print(n, ab(S_), one(q, S_))
if 'chk' in sys.argv: print('idle', g.idle(l), 'idle item', g.idle(it_(l)))

# T147g: t147g_lay.py → scenes/stages/stage127/Stage127.tscn . 값은 배치에서 그대로.
import os, math, t147g_lay as LY, t147g_g as g
l = LY.base(); SOL = LY.SOL; STAR = [200, 221, 17, 0, 0, 52, 28]; ITEM = [570, 198, 27, 0, 0, 61, 23]; SP = (888.0, 422.0); FL = g.off(l, 'planets', g.FL)
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def thr(s, l=l): L, a, n, _, _, d, k = g.absS(l, s, 1500); return f"PackedInt32Array({L+a}, {L+a+n}, {L+d}, {L+d+k})"
def nd(n, res, pos, **kw): return f'[node name="{n}" parent="." instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
def viz(n): return f'[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n\n'
P = l['planets']; tu = l['turret'][0]; w = l['wind'][0]; b = ''
for n, r, q in zip(('Magnetar', 'FlareMagnetar', 'MagnetPlanet', 'PlanetS'), ('mgr', 'mgf', 'mag', 'rock'), P):
    kw = dict(size_class=q['cls']); kw.update({'spin': q['spin']} if 'spin' in q else {}); kw.update({'sgr_phase': q['phase']} if 'phase' in q else {}); b += nd(n, r, q['p'], **kw) + viz(n)
b += nd('SolarWind', 'solar', w['p'], rotation=round(math.radians(w['ang']), 6), size=v(w['size']))
b += '[node name="Rail" parent="." instance=ExtResource("mw")]\npoints = PackedVector2Array(' + ', '.join(f"{p[0]}, {p[1]}" for p in l['rail'][0]['pts']) + ')\n\n'
b += nd('TurretShell', 'shell', tu['p'], aim_deg=tu['aim'], reach=float(tu['reach']), period_frames=tu['period'], phase_seconds=tu['phase'])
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
so = 'res://scenes/objects/space_objects/'; pl = 'res://scenes/objects/planets/'; PS = 'PackedScene'
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PS, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PS, pl+'Planet_Magnetar.tscn', 'mgr'), (PS, pl+'Planet_MagnetarFlare.tscn', 'mgf'), (PS, pl+'Planet_Magnet.tscn', 'mag'),
       (PS, pl+'Planet_Rocky.tscn', 'rock'), (PS, so+'WindBelt_Solar.tscn', 'solar'), (PS, so+'MilkyWay.tscn', 'mw'), (PS, so+'Turret_Shell.tscn', 'shell'),
       ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'), (PS, so+'StarPickup.tscn', 'star'), (PS, 'res://scenes/ui/HUD.tscn', 'hud')]
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for t, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage127" type="Node2D"]
script = ExtResource("1")
stage_id = "stage127"
display_name = "S127_NAME"
fuel_seconds = {l['fuel']}
world_bounds = Rect2(0, 0, {l['wb'][2]}, {l['wb'][3]})
max_speed = {l['vmax']}
solution_thrust = {thr(SOL)}
launch_frame = {SOL[0]}
star_solution_thrust = {thr(STAR)}
star_launch_frame = {STAR[0]}
item_solution_thrust = {thr(ITEM, FL)}
item_launch_frame = {ITEM[0]}
item_solution_items = {{
"FlareMagnetar": "ability_off"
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
os.makedirs('../../scenes/stages/stage127', exist_ok=True)
open('../../scenes/stages/stage127/Stage127.tscn', 'w', encoding='utf-8', newline='\n').write(s)
for n, S, q in (('base', SOL, l), ('star', STAR, l), ('item', ITEM, FL), ('item without', ITEM, l), ('idle', [270] + [0]*6, l)):
    o = g.go(dict(q, star=SP), S, 1500)[0]; print(n, S, 'res', o['res'], 'frame', o['fr'] + S[0], 'left', (1-o['used']).round(2), 'star', o['got'])

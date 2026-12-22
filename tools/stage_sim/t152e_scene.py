# T152e: t152e_lay.full(t152e_c.json + t152e_rail_1.json[0]) → scenes/stages/stage135/Stage135.tscn (퍼즐 → 웜홀 → 은하수 길이 청색 거성을 감음 → Goal). 값은 배치 그대로.
import os, json, t152e_lay as Y
c = json.load(open('t152e_c.json')); l0, S, R = Y.load(); l = Y.full(l0, R, tuple(c['sun']))
SOL = S; STAR = [236, 19, 18, 142, 13]; SP = (570., 122.); ITEM = [16, 77, 20, 97, 11]
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def thr(s): L, a, n, gp, m = s; A = L + a; return f"PackedInt32Array({A}, {A+n}, {A+n+gp}, {A+n+gp+m})"
def nd(n, res, pos, **kw): return f'[node name="{n}" parent="." instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
def viz(n): return f'[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n\n'
P = l['planets']; TU = l['turret']; W = l['worm']; sm = l['smbh'][0]; su = l['sun'][0]; NP = lambda n: f'NodePath("../{n}")'; Z = 'Vector2(0, 0)'
b = nd('PlanetL', 'rock', P[0]['p'], size_class=P[0]['cls']) + viz('PlanetL') + nd('StrongJet', 'sjet', P[1]['p'], size_class=P[1]['cls'], jet_dir_deg=P[1]['dir']) + viz('StrongJet')
tu = lambda n, r, t, **kw: nd(n, r, t['p'], aim_deg=round(t['aim'] % 360, 2), reach=t['reach'], period_frames=t['period'], phase_seconds=t['phase'], **kw)
b += tu('RapidLaser', 'rapid', TU[0]) + tu('GunRev', 'gunrev', TU[1], target=NP('PlanetL')) + tu('Cryo', 'cryo', TU[2])
b += nd('BlackHoleSm', 'smbh', sm['p'], disk_phase_deg=sm['phase'])
b += nd('WormIn', '4w', W[0]['p'], partner_path=NP('WormOut'), arrival_offset=Z) + nd('WormOut', '4w', W[1]['p'], exit_only='true', arrival_offset=Z)
b += '[node name="FinRail" parent="." instance=ExtResource("mw")]\npoints = PackedVector2Array(' + ', '.join(f"{round(float(p[0]), 2)}, {round(float(p[1]), 2)}" for p in l['rail'][0]['pts']) + ')\n\n'
b += nd('FinaleZone', 'fz', l['fin']['p'], radius=l['fin']['r'], ride='true', ride_max_speed=l['fin']['vmax'], finale_path='Array[NodePath]([' + ', '.join(NP(x) for x in ('FinRail', 'BlueGiant')) + '])')
b += nd('BlueGiant', 'giant', su['p'], phase_seconds=su.get('phase', 0.0))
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
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PS, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PS, pl+'Planet_Rocky.tscn', 'rock'), (PS, pl+'Planet_JetBlueStrong.tscn', 'sjet'),
       (PS, so+'Turret_Rapid.tscn', 'rapid'), (PS, so+'Turret_GunRev.tscn', 'gunrev'), (PS, so+'Turret_Cryo.tscn', 'cryo'), (PS, so+'BlackHole_Sm.tscn', 'smbh'), (PS, so+'WormholeEndpoint.tscn', '4w'),
       (PS, so+'MilkyWay.tscn', 'mw'), (PS, so+'FinaleZone.tscn', 'fz'), (PS, so+'BlueGiant.tscn', 'giant'),
       ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'), (PS, so+'StarPickup.tscn', 'star'), (PS, 'res://scenes/ui/HUD.tscn', 'hud')]
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for t, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage135" type="Node2D"]
script = ExtResource("1")
stage_id = "stage135"
display_name = "S135_NAME"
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
"RapidLaser": "ability_off"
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
os.makedirs('../../scenes/stages/stage135', exist_ok=True)
open('../../scenes/stages/stage135/Stage135.tscn', 'w', encoding='utf-8', newline='\n').write(s); print('wrote', len(s))

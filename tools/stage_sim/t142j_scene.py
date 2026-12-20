# T142j: t142j_lay.py → scenes/stages/stage120/Stage120.tscn
#  퍼즐(반복 FRB·자이언트 제트·캐링턴·초대질량·웜홀) → 피날레(출구 = 진입, 허리케인 → 은하수 길 → 캐링턴 셋 → 행성 S 둘 → Goal).
import os, t142j_lay as LY
l = LY.base()
def v(p): return f"Vector2({round(p[0], 2)}, {round(p[1], 2)})"
def gv(n): return f'\n[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n'
def thr(s): L, a, n, g, n2 = s; A = L + a; return f"PackedInt32Array({A}, {A + n}, {A + n + g}, {A + n + g + n2})"
SOL = LY.SOL; STAR = (432, 110, 42, 74, 6); ITEM = (72, 110, 39, 74, 9)  # 별 = 늦게·길게 밀기 1 · 아이템 = 자이언트 제트 능력 무효(지름길)
frb, jet = l['planets'][0], l['planets'][1]; fP = l['planets'][2:]; car = l['geo'][0]; fC = l['geo'][1:]; sm = l['smbh'][0]
wi, wo = l['worm']; hu = l['storm'][0]; ast = l['ast'][0]
rail = ', '.join(f"{round(p[0], 2)}, {round(p[1], 2)}" for p in l['rail'][0]['pts'])
fpath = ', '.join(['NodePath("../Hurricane")', 'NodePath("../FinRail")'] + [f'NodePath("../FinCarrington{i + 1}")' for i in range(3)]
                  + ['NodePath("../FinPlanetBase")', 'NodePath("../FinPlanetL")', 'NodePath("../FinPlanetR")', 'NodePath("../FinAsteroid")'])
fcar = ''.join(f'''[node name="FinCarrington{i + 1}" parent="." instance=ExtResource("car")]
position = {v(g['p'])}
radius = {g['r']}
flip_seconds = {g['flip']}
phase_seconds = {g['phase']}

''' for i, g in enumerate(fC))
fpl = ''.join(f'''[node name="{nm}" parent="." instance=ExtResource("rocky")]
size_class = {p['cls']}
position = {v(p['p'])}
{gv(nm)}
''' for nm, p in zip(('FinPlanetBase', 'FinPlanetL', 'FinPlanetR'), fP))
HEAD = '''[gd_scene format=3]

[ext_resource type="Script" path="res://scenes/stages/StageBase.gd" id="1"]
[ext_resource type="PackedScene" path="res://scenes/objects/ship/Ship_Player.tscn" id="2"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_FrbRep.tscn" id="frbrep"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_JetGiant.tscn" id="giant"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/GeoStorm_Carrington.tscn" id="car"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/BlackHole_Sm.tscn" id="smbh"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/WormholeEndpoint.tscn" id="4w"]
[ext_resource type="Script" path="res://scenes/objects/space_objects/WormholeLink.gd" id="4l"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/PlasmaHurricane.tscn" id="hurr"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/MilkyWay.tscn" id="mw"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/FinaleZone.tscn" id="fz"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Rocky.tscn" id="rocky"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Obstacle_Asteroid.tscn" id="ast"]
[ext_resource type="Script" path="res://scenes/stages/stage1/GravityViz.gd" id="4"]
[ext_resource type="Texture2D" path="res://assets/svg/ui/goal.svg" id="5"]
[ext_resource type="Material" path="res://materials/starfield_bg.tres" id="6"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/StarPickup.tscn" id="star"]
[ext_resource type="PackedScene" path="res://scenes/ui/HUD.tscn" id="hud"]

[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0
'''
TAIL = '''
[node name="BG" type="CanvasLayer" parent="."]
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
s = HEAD + f'''
[node name="Stage120" type="Node2D"]
script = ExtResource("1")
stage_id = "stage120"
display_name = "S120_NAME"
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
"GiantJet": "ability_off"
}}

[node name="FrbRep" parent="." instance=ExtResource("frbrep")]
size_class = {frb['cls']}
burst_phase = {frb['phase']}
position = {v(frb['p'])}
{gv('FrbRep')}
[node name="GiantJet" parent="." instance=ExtResource("giant")]
size_class = {jet['cls']}
jet_dir_deg = {jet['dir']}
jet_phase = {jet['phase']}
position = {v(jet['p'])}
{gv('GiantJet')}
[node name="CarringtonStorm" parent="." instance=ExtResource("car")]
position = {v(car['p'])}
radius = {car['r']}
flip_seconds = {car['flip']}
phase_seconds = {car['phase']}

[node name="BlackHoleSm" parent="." instance=ExtResource("smbh")]
position = {v(sm['p'])}
disk_phase_deg = {sm['phase']}

[node name="WormIn" parent="." instance=ExtResource("4w")]
position = {v(wi['p'])}
partner_path = NodePath("../WormOut")
arrival_offset = Vector2(0, 0)

[node name="WormOut" parent="." instance=ExtResource("4w")]
position = {v(wo['p'])}
partner_path = NodePath("../WormIn")
arrival_offset = Vector2(0, 0)

[node name="WormLink" type="Node2D" parent="."]
script = ExtResource("4l")
a_path = NodePath("../WormIn")
b_path = NodePath("../WormOut")

[node name="Hurricane" parent="." instance=ExtResource("hurr")]
position = {v(hu['p'])}
spin = {hu['spin']}

[node name="FinRail" parent="." instance=ExtResource("mw")]
points = PackedVector2Array({rail})

[node name="FinaleZone" parent="." instance=ExtResource("fz")]
position = {v(l['fin']['p'])}
radius = {l['fin']['r']}
ride = true
ride_max_speed = {l['fin']['vmax']}
finale_path = Array[NodePath]([{fpath}])

{fcar}{fpl}[node name="FinAsteroid" parent="." instance=ExtResource("ast")]
position = {v(ast['p'])}
drift_velocity = Vector2(0, 0)

[node name="Ship" parent="." instance=ExtResource("2")]
position = {v(l['ship'])}
initial_velocity = {v(l['v0'])}

[node name="Goal" type="Area2D" parent="."]
position = {v(l['G'])}
collision_layer = 0

[node name="Sprite" type="Sprite2D" parent="Goal"]
scale = Vector2(0.59, 0.59)
texture = ExtResource("5")

[node name="GoalShape" type="CollisionShape2D" parent="Goal"]
shape = SubResource("CircleShape2D_1")

[node name="StarPickup" parent="." instance=ExtResource("star")]
position = {v(l['star'])}
''' + TAIL
os.makedirs('../../scenes/stages/stage120', exist_ok=True)
open('../../scenes/stages/stage120/Stage120.tscn', 'w', encoding='utf-8', newline='\n').write(s); print('ok')

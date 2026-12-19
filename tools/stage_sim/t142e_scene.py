# T142e: t142e_lay2.py → scenes/stages/stage115/Stage115.tscn (해법 = t142e_sol.py)
import os, t142e_lay2 as t
from t142e_sol import SOL, STAR, ITEM
l = t.base()
def v(p): return f"Vector2({round(p[0], 2)}, {round(p[1], 2)})"
def gv(n): return f'\n[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n'
def thr(x): return "PackedInt32Array(" + ", ".join(str(a) for a in x) + ")"
gi = l['sun'][0]; sm = l['smbh'][0]; r1, r2 = l['refl']; pS, pF = l['planets']; nb = l['clouds'][0]
def comet(i, c):
    return f'''[node name="FinComet{i}" parent="." instance=ExtResource("cm")]
position = {v(c['p'])}
drift_velocity = {v(c['v'])}
drift_period = {c['period']}
drift_phase = {c['phase']}

'''
cms = ''.join(comet(i + 1, c) for i, c in enumerate(l['comet']))
fpath = ', '.join(['NodePath("../FinRail")', 'NodePath("../FinRefl")', 'NodePath("../FinPlanet")'] + [f'NodePath("../FinComet{i + 1}")' for i in range(len(l['comet']))])
rail = ', '.join(f"{round(p[0], 2)}, {round(p[1], 2)}" for p in l['rail'][0]['pts'])
s = f'''[gd_scene format=3]

[ext_resource type="Script" path="res://scenes/stages/StageBase.gd" id="1"]
[ext_resource type="PackedScene" path="res://scenes/objects/ship/Ship_Player.tscn" id="2"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/BlueGiant.tscn" id="giant"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/BlackHole_Sm.tscn" id="smbh"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Reflector_Boost.tscn" id="refl"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Rocky.tscn" id="rocky"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Toxic.tscn" id="toxic"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/DarkNebula.tscn" id="neb"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/MilkyWay.tscn" id="mw"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Obstacle_Comet.tscn" id="cm"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/FinaleZone.tscn" id="fz"]
[ext_resource type="Script" path="res://scenes/stages/stage1/GravityViz.gd" id="4"]
[ext_resource type="Texture2D" path="res://assets/svg/ui/goal.svg" id="5"]
[ext_resource type="Material" path="res://materials/starfield_bg.tres" id="6"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/StarPickup.tscn" id="star"]
[ext_resource type="PackedScene" path="res://scenes/ui/HUD.tscn" id="hud"]

[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage115" type="Node2D"]
script = ExtResource("1")
stage_id = "stage115"
display_name = "S115_NAME"
fuel_seconds = {l['fuel']}
world_bounds = Rect2(0, 0, {l['wb'][2]}, {l['wb'][3]})
max_speed = {l['vmax']}
solution_thrust = {thr(SOL[1])}
launch_frame = {SOL[0]}
star_solution_thrust = {thr(STAR[1])}
star_launch_frame = {STAR[0]}
item_solution_thrust = {thr(ITEM[1])}
item_launch_frame = {ITEM[0]}
item_solution_items = {{
"BlueGiant": "ability_off"
}}

[node name="DarkNebula" parent="." instance=ExtResource("neb")]
position = {v(nb['p'])}
radius = {nb['r']}
travel = {v(nb['travel'])}
drift_phase = {nb['phase']}

[node name="BlueGiant" parent="." instance=ExtResource("giant")]
position = {v(gi['p'])}
flare_period_seconds = {gi['period']}
flare_on_seconds = {gi['on']}
phase_seconds = {gi['phase']}

[node name="BlackHoleSm" parent="." instance=ExtResource("smbh")]
position = {v(sm['p'])}
disk_phase_deg = {sm['phase']}

[node name="BoostRefl" parent="." instance=ExtResource("refl")]
position = {v(r1['p'])}
rotation = {r1['ang']}
length = {r1['len']}

[node name="PlanetS" parent="." instance=ExtResource("rocky")]
size_class = {pS['cls']}
position = {v(pS['p'])}
{gv('PlanetS')}
[node name="FinRail" parent="." instance=ExtResource("mw")]
points = PackedVector2Array({rail})

[node name="FinaleZone" parent="." instance=ExtResource("fz")]
position = {v(l['fin']['p'])}
radius = {l['fin']['r']}
ride = true
ride_max_speed = {l['fin']['vmax']}
finale_path = Array[NodePath]([{fpath}])

[node name="FinRefl" parent="." instance=ExtResource("refl")]
position = {v(r2['p'])}
rotation = {r2['ang']}
length = {r2['len']}

[node name="FinPlanet" parent="." instance=ExtResource("toxic")]
size_class = {pF['cls']}
position = {v(pF['p'])}
{gv('FinPlanet')}
{cms}[node name="Ship" parent="." instance=ExtResource("2")]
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
os.makedirs('../../scenes/stages/stage115', exist_ok=True); open('../../scenes/stages/stage115/Stage115.tscn', 'w', encoding='utf-8', newline='\n').write(s); print('ok')

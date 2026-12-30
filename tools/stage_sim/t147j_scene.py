# T147j: t147j_lay.base() → scenes/stages/stage130/Stage130.tscn (퍼즐 → 불안정 웜홀 1 → 은하수 길·자기꼬리 셋 → 불안정 웜홀 2 → Goal). 값은 배치에서 그대로.
import os, t147j_lay as LY
l = LY.base(); SOL = [237, 138, 18, 11, 18]; STAR = [233, 106, 12, 101, 18]; ITEM = [492, 136, 16, 20, 18]; SP = (620., 698.)
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def thr(s): L, a, n, gp, m = s; A = L + a; return f"PackedInt32Array({A}, {A+n}, {A+n+gp}, {A+n+gp+m})"
def nd(n, res, pos, **kw): return f'[node name="{n}" parent="." instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
def pl_(n, res, p, **kw): return nd(n, res, p['p'], size_class=p['cls'], **kw) + f'[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n\n'
P = l['planets']; W = l['worm']; NP = lambda n: f'NodePath("../{n}")'; Z = 'Vector2(0, 0)'
b = pl_('StrongTgf', 'stgf', P[0], jet_phase=P[0]['phase']) + pl_('SuperJet', 'super', P[1], jet_dir_deg=P[1]['dir'], jet_phase=P[1]['phase']) + pl_('GiantSprite', 'gsp', P[2], fan_dir_deg=P[2]['fan'])
b += pl_('Magtail', 'tail', P[3], spin=P[3]['spin'], tail_dir_deg=P[3]['tail']) + pl_('FlareMagnetar', 'mgf', P[4], spin=P[4]['spin'], sgr_phase=P[4]['phase'])
b += ''.join(nd(f'Storm{i+1}', 'storm', s['p']) for i, s in enumerate(l['storm']))
b += nd('WormIn', '4w', W[0]['p'], partner_path=NP('WormOut'), arrival_offset=Z) + nd('WormOut', '4w', W[1]['p'], partner_path=NP('WormIn'), arrival_offset=Z)
b += '[node name="WormLink" type="Node2D" parent="."]\nscript = ExtResource("4l")\na_path = NodePath("../WormIn")\nb_path = NodePath("../WormOut")\n\n'
def unst(i, n):   # 불안정 입구 i + 출구 A(청록)·B(마젠타)
    return nd(n, '4w', W[i]['p'], partner_path=NP(n+'ExitA'), arrival_offset=Z, unstable='true', partner_b_path=NP(n+'ExitB'), arrival_offset_b=Z, swap_phase=W[i]['ph']) \
        + nd(n+'ExitA', '4w', W[i+1]['p'], portal_tint='Color(0.36, 0.92, 0.95, 1)', exit_only='true', beat_source=NP(n)) + nd(n+'ExitB', '4w', W[i+2]['p'], portal_tint='Color(3.2, 0.5, 0.86, 1)', exit_only='true', beat_source=NP(n), beat_slot=1)
b += unst(2, 'Unstable') + unst(5, 'FinUnstable')
b += '[node name="FinRail" parent="." instance=ExtResource("mw")]\npoints = PackedVector2Array(' + ', '.join(f"{round(float(p[0]), 2)}, {round(float(p[1]), 2)}" for p in l['rail'][0]['pts']) + ')\n\n'
path = ['FinRail', 'FinMagtail1', 'FinMagtail2', 'FinMagtail3', 'FinUnstable']
b += nd('FinaleZone', 'fz', l['fin']['p'], radius=l['fin']['r'], ride='true', ride_max_speed=l['fin']['vmax'], finale_path='Array[NodePath]([' + ', '.join(NP(x) for x in path) + '])')
b += ''.join(pl_(f'FinMagtail{i}', 'tail', P[4+i], spin=P[4+i]['spin'], tail_dir_deg=P[4+i]['tail']) for i in (1, 2, 3))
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
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PS, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PS, pl+'Planet_TgfStrong.tscn', 'stgf'), (PS, pl+'Planet_JetSuper.tscn', 'super'), (PS, pl+'Planet_SpriteGiant.tscn', 'gsp'),
       (PS, pl+'Planet_Magtail.tscn', 'tail'), (PS, pl+'Planet_MagnetarFlare.tscn', 'mgf'), (PS, so+'PlasmaStorm.tscn', 'storm'), (PS, so+'WormholeEndpoint.tscn', '4w'), ('Script', so+'WormholeLink.gd', '4l'), (PS, so+'MilkyWay.tscn', 'mw'), (PS, so+'FinaleZone.tscn', 'fz'),
       ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'), (PS, so+'StarPickup.tscn', 'star'), (PS, 'res://scenes/ui/HUD.tscn', 'hud')]
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for t, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage130" type="Node2D"]
script = ExtResource("1")
stage_id = "stage130"
display_name = "S130_NAME"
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
"StrongTgf": "ability_off"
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
os.makedirs('../../scenes/stages/stage130', exist_ok=True)
open('../../scenes/stages/stage130/Stage130.tscn', 'w', encoding='utf-8', newline='\n').write(s)

# T156c: t156c_c.json(t156c_w1.json[2] 박자 534f 당김, t156c_fin.py shift) → scenes/stages/stage143/Stage143.tscn + 해법을 sim42(절대 L)로 확인. python t156c_scene.py
# 해법: 기본 = 밀기 2를 7f로 줄여 연료 89%·띠 [12,19,13,19,13] · 별 (468,236) = 138 (D) 방식(_t156c_sl.py, 별 띠 [19,17,6,6,17]) · 아이템 = 거대 플레어 능력 무효(t156c_fin.py star|item).
import os, json, sim42, t152c_g as g
_, l, _ = json.load(open('t156c_c.json'))[0]
SOL = [200, 20, 33, 178, 7]; STAR = [384, 18, 31, 186, 12]; SP = (468.0, 236.0); ITEM = [180, 22, 31, 185, 29]; IT_NODE, IT = 'FlareMagnetar', 'ability_off'
def ab(s): L, a, n, gp, m = s; return L, [L+a, L+a+n, L+a+n+gp, L+a+n+gp+m]
def one(q, s, **kw): L, t = ab(s); o = sim42.run(dict(q, star=SP), [t[0]], [t[1]], A2=[t[2]], B2=[t[3]], L=L, maxf=L + 1500, **kw); return int(o['res'][0]), int(o['fr'][0]), round(float(1 - o['used'][0]), 2), bool(o['got'][0])
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def thr(s): return "PackedInt32Array(" + ", ".join(map(str, ab(s)[1])) + ")"
def nd(n, res, pos, **kw): return f'[node name="{n}" parent="." instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
def gv(n): return f'[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n\n'
fl, pm, tg = l['planets']; tk, bu, gn = l['turret']; sm = l['smbh'][0]; W = l['worm']; NP = lambda n: f'NodePath("../{n}")'
assert fl['ab'] == 'magnetar' and fl['strong'] and 'ab' not in pm and tg['ab'] == 'tgf' and tg['strong'] and tk['kind'] == 'tanker' and bu['kind'] == 'shell' and bu['strong'] and gn['kind'] == 'gun' and not gn['up'] and gn['strong'] and gn['target'] == 1
tu = lambda n, r, t, **kw: nd(n, r, t['p'], aim_deg=round(t['aim'] % 360, 2), reach=float(t['reach']), period_frames=t['period'], phase_seconds=t['phase'], **kw)
b = nd('FlareMagnetar', 'mgf', fl['p'], size_class=fl['cls'], spin=fl['spin'], sgr_phase=fl['phase']) + gv('FlareMagnetar')
b += nd('PlanetM', 'rock', pm['p'], size_class=pm['cls']) + gv('PlanetM')
b += nd('StrongTgf', 'stgf', tg['p'], size_class=tg['cls'], jet_phase=tg['phase']) + gv('StrongTgf')
b += tu('Tanker', 'tanker', tk) + tu('TurretBurst', 'burst', bu) + tu('GunRev', 'gunrev', gn, target=NP('PlanetM'))
b += nd('BlackHoleSm', 'smbh', sm['p'], disk_phase_deg=sm['phase'])
b += nd('Unstable', '4w', W[0]['p'], partner_path=NP('UnstableExitA'), arrival_offset=v(W[0]['off']), unstable='true', partner_b_path=NP('UnstableExitB'), arrival_offset_b=v(W[0]['off_b']), swap_phase=W[0]['ph']) \
    + nd('UnstableExitA', '4w', W[1]['p'], portal_tint='Color(0.36, 0.92, 0.95, 1)', exit_only='true', beat_source=NP('Unstable')) \
    + nd('UnstableExitB', '4w', W[2]['p'], portal_tint='Color(3.2, 0.5, 0.86, 1)', exit_only='true', beat_source=NP('Unstable'), beat_slot=1)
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
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PS, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PS, pl+'Planet_MagnetarFlare.tscn', 'mgf'), (PS, pl+'Planet_Rocky.tscn', 'rock'),
       (PS, pl+'Planet_TgfStrong.tscn', 'stgf'), (PS, so+'Ally_Tanker.tscn', 'tanker'), (PS, so+'Turret_Burst.tscn', 'burst'), (PS, so+'Turret_GunRev.tscn', 'gunrev'), (PS, so+'BlackHole_Sm.tscn', 'smbh'),
       (PS, so+'WormholeEndpoint.tscn', '4w'), ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'),
       (PS, so+'StarPickup.tscn', 'star'), (PS, 'res://scenes/ui/HUD.tscn', 'hud')]
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for t, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage143" type="Node2D"]
script = ExtResource("1")
stage_id = "stage143"
display_name = "S143_NAME"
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
"{IT_NODE}": "{IT}"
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
os.makedirs('../../scenes/stages/stage143', exist_ok=True)
open('../../scenes/stages/stage143/Stage143.tscn', 'w', encoding='utf-8', newline='\n').write(s)
li = g.off(l, ('planets', 0), IT)
for n, S_, q in (('base', SOL, l), ('star', STAR, l), ('item', ITEM, li), ('item without', ITEM, l), ('idle', [200, 0, 0, 0, 0], l), ('no capsule', SOL, g.rm(l, ('turret', 0)))): print(n, ab(S_), one(q, S_))

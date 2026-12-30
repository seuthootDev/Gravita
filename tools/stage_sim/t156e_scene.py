# T156e: t156e_lay.full(t156e_lead.json[0] + t156e_fin_7.json[0]) → scenes/stages/stage145/Stage145.tscn + sim42 직접 확인. python t156e_scene.py [write]
# 세 박자(연사·극저온·역중력건 → 행성 L) → 거대 요정 → 청색 거성 → 혜성 흐름 → 가속 반사판 → 은하수 길 문 → 피날레(초대질량 나선 + 가속 반사판 Z + 자기꼬리) → Goal.
import os, sys, json, math, numpy as np, sim42, t156e_lay as Y, t156e_g as g
l0, S0, R = Y.load(); l = Y.full(l0, R); C = g.full(l)
SOL = json.loads(os.environ.get('SOL', '[171, 80, 17, 79, 11]')); STAR = json.loads(os.environ.get('STAR', '[176, 93, 15, 129, 12]')); SP = tuple(json.loads(os.environ.get('SP', '[912.0, 610.0]')))
ITEM = json.loads(os.environ.get('ITEM', '[128, 85, 13, 235, 8]'))
def ab(s): L, a, n, gp, m = s; return L, [L+a, L+a+n, L+a+n+gp, L+a+n+gp+m]
def one(m, s, **kw): L, t = ab(s); q = sim42.run(dict(m, star=SP), [t[0]], [t[1]], A2=[t[2]], B2=[t[3]], L=L, maxf=L + 1500, **kw); return int(q['res'][0]), int(q['fr'][0]), round(float(1 - q['used'][0]), 3), bool(q['got'][0])
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def thr(s): return "PackedInt32Array(" + ", ".join(map(str, ab(s)[1])) + ")"
def nd(n, res, pos, parent='.', **kw): return f'[node name="{n}" parent="{parent}" instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
viz = lambda n: f'[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n\n'
la, cr, gn = l['turret']; PL, SPR, MT = l['planets']; SU = l['sun'][0]; RF, FB1, FB2 = l['refl']; SM = l['smbh'][0]; NP = lambda n: f'NodePath("../{n}")'
assert la['kind'] == 'laser' and cr['kind'] == 'freeze' and gn['kind'] == 'gun' and not gn['up'] and gn['target'] == 0 and all(t['strong'] for t in l['turret'])
assert PL['cls'] == 2 and SPR['ab'] == 'sprite' and SPR['strong'] and SU['strong'] and MT['ab'] == 'mag' and MT['strong'] and all(r['boost'] for r in l['refl'])
tu = lambda n, r, t, **kw: nd(n, r, t['p'], aim_deg=round(t['aim'] % 360, 2), reach=t['reach'], period_frames=t['period'], phase_seconds=t['phase'], **kw)
b = nd('PlanetL', 'rock', PL['p'], size_class=2) + viz('PlanetL') + nd('GiantSprite', 'gsp', SPR['p'], size_class=SPR['cls'], fan_dir_deg=SPR['fan']) + viz('GiantSprite')
b += tu('RapidLaser', 'rapid', la) + tu('Cryo', 'cryo', cr) + tu('GunRev', 'gunrev', gn, target=NP('PlanetL')) + nd('BlueGiant', 'giant', SU['p'], phase_seconds=SU['phase'])
for k, q in enumerate(C['comet']): b += nd(f'Comet{k+1}', 'comet', q['p'], drift_velocity=f"Vector2({q['v'][0]}, {q['v'][1]})", drift_period=q['period'], drift_phase=q['phase'])
b += nd('BoostReflector', 'boost', RF['p'], rotation=RF['ang'], length=float(RF['len']))
b += '[node name="FinRail" parent="." instance=ExtResource("mw")]\npoints = PackedVector2Array(' + ', '.join(f"{round(float(p[0]), 2)}, {round(float(p[1]), 2)}" for p in l['rail'][0]['pts']) + ')\n\n'
b += nd('BlackHoleSm', 'smbh', SM['p'], disk_phase_deg=SM['phase'])
b += nd('FinBoost1', 'boost', FB1['p'], rotation=FB1['ang'], length=float(FB1['len'])) + nd('FinBoost2', 'boost', FB2['p'], rotation=FB2['ang'], length=float(FB2['len']))
b += nd('FinMagtail', 'tail', MT['p'], size_class=MT['cls'], spin=MT['spin'], tail_dir_deg=MT['tail']) + viz('FinMagtail')
b += nd('FinaleZone', 'fz', l['fin']['p'], radius=l['fin']['r'], ride='true', ride_max_speed=l['fin']['vmax'], finale_path='Array[NodePath]([' + ', '.join(NP(x) for x in ('FinRail', 'BlackHoleSm', 'FinBoost1', 'FinBoost2', 'FinMagtail')) + '])')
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
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PS, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PS, pl+'Planet_Rocky.tscn', 'rock'), (PS, pl+'Planet_SpriteGiant.tscn', 'gsp'),
       (PS, so+'Turret_Rapid.tscn', 'rapid'), (PS, so+'Turret_Cryo.tscn', 'cryo'), (PS, so+'Turret_GunRev.tscn', 'gunrev'), (PS, so+'BlueGiant.tscn', 'giant'), (PS, so+'Obstacle_Comet.tscn', 'comet'),
       (PS, so+'Reflector_Boost.tscn', 'boost'), (PS, so+'MilkyWay.tscn', 'mw'), (PS, so+'BlackHole_Sm.tscn', 'smbh'), (PS, pl+'Planet_Magtail.tscn', 'tail'), (PS, so+'FinaleZone.tscn', 'fz'),
       ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'), (PS, so+'StarPickup.tscn', 'star'), (PS, 'res://scenes/ui/HUD.tscn', 'hud')]
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for t, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage145" type="Node2D"]
script = ExtResource("1")
stage_id = "stage145"
display_name = "S145_NAME"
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
lo = dict(C); lo['turret'] = [dict(la, item='ability_off')] + C['turret'][1:]
print('sol', one(C, SOL), 'star', one(C, STAR), 'item(no item)', one(C, ITEM), 'item(laser off)', one(lo, ITEM))
if 'write' in sys.argv:
    os.makedirs('../../scenes/stages/stage145', exist_ok=True)
    open('../../scenes/stages/stage145/Stage145.tscn', 'w', encoding='utf-8', newline='\n').write(s); print('wrote', len(s))

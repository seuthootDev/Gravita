# T152j: t152j_lay.full(t152j_c.json + t152j_fin_c.json[0]) → scenes/stages/stage140/Stage140.tscn + sim42 직접 확인. python t152j_scene.py [write]
# 퍼즐(연사·확산 봉인탄·강화 설치 태양풍 띠·역중력건 → 행성 L) → 웜홀 → 짧은 은하수 길 → 피날레 행성 L 셋(보기용 아인슈타인 링) → Goal. 링 하나 = 밀기 1 시작 자리(보기만).
import os, sys, json, math, numpy as np, sim42, t152j_lay as Y, t152j_g as f
l0, S, R = Y.load(); l = Y.full(l0, R)
SOL = json.loads(os.environ.get('SOL', '[8, 9, 37, 600, 0]')); STAR = json.loads(os.environ.get('STAR', '[140, 5, 34, 600, 0]')); SP = tuple(json.loads(os.environ.get('SP', '[850.0, 474.0]')))
ITEM = json.loads(os.environ.get('ITEM', '[120, 23, 30, 600, 0]')); RR = float(os.environ.get('RR', 120)); PR = float(os.environ.get('PR', 120))
def ab(s): L, a, n, gp, m = s; return L, [L+a, L+a+n, L+a+n+gp, L+a+n+gp+m]
def one(m, s, **kw): L, t = ab(s); q = sim42.run(dict(m, star=SP), [t[0]], [t[1]], A2=[t[2]], B2=[t[3]], L=L, maxf=L + 1500, **kw); return int(q['res'][0]), int(q['fr'][0]), round(float(1 - q['used'][0]), 2), bool(q['got'][0])
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def thr(s): return "PackedInt32Array(" + ", ".join(map(str, ab(s)[1][:2 if s[4] == 0 else 4])) + ")"  # 밀기 하나 = 두 값
def nd(n, res, pos, parent='.', **kw): return f'[node name="{n}" parent="{parent}" instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
def rel(t): a = math.radians(t['aim']); return (math.cos(a)*t['reach'], math.sin(a)*t['reach'])
la, bu, wd, gn = l['turret']; P = l['planets']; W = l['worm']; NP = lambda n: f'NodePath("../{n}")'; Z = 'Vector2(0, 0)'
assert la['kind'] == 'laser' and la['strong'] and bu['kind'] == 'shell' and bu['strong'] and wd['dep']['kind'] == 'wind' and wd['strong'] and gn['kind'] == 'gun' and not gn['up'] and gn['strong'] and gn['target'] == 0
T = f.xy(l0, SOL)[1]; RP = tuple(T[SOL[1], :2])  # 밀기 1 시작 자리(퍼즐 sim, 출발 뒤 a1 프레임)
viz = lambda n: f'[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n\n'
b = nd('PlanetL', 'rock', P[0]['p'], size_class=2) + viz('PlanetL')
for i in range(3): b += nd(f'FinPlanet{i+1}', 'rock', P[1+i]['p'], size_class=2) + viz(f'FinPlanet{i+1}')
tu = lambda n, r, t, **kw: nd(n, r, t['p'], aim_deg=round(t['aim'] % 360, 2), reach=t['reach'], period_frames=t['period'], phase_seconds=t['phase'], **kw)
b += tu('RapidLaser', 'rapid', la) + tu('TurretBurst', 'burst', bu) + tu('DeployStrong', 'deps', wd)
b += nd('Payload', 'solar', rel(wd), parent='DeployStrong', rotation=round(math.radians(wd['dep']['ang']), 6), size=f"Vector2({wd['dep']['size'][0]}, {wd['dep']['size'][1]})", accel=wd['dep']['acc'])
b += tu('GunRev', 'gunrev', gn, target=NP('PlanetL'))
b += nd('Ring', 'ring', RP, radii=f'Vector2({PR}, {PR})', shift='Vector2(0.0, -48.0)')
for i in range(3): b += nd(f'FinRing{i+1}', 'ring', P[1+i]['p'], radii=f'Vector2({RR}, {RR})', shift='Vector2(0.0, -60.0)')
b += nd('WormIn', '4w', W[0]['p'], partner_path=NP('WormOut'), arrival_offset=Z) + nd('WormOut', '4w', W[1]['p'], exit_only='true', arrival_offset=Z)
b += '[node name="FinRail" parent="." instance=ExtResource("mw")]\npoints = PackedVector2Array(' + ', '.join(f"{round(float(p[0]), 2)}, {round(float(p[1]), 2)}" for p in l['rail'][0]['pts']) + ')\n\n'
b += nd('FinaleZone', 'fz', l['fin']['p'], radius=l['fin']['r'], ride='true', ride_max_speed=l['fin']['vmax'], finale_path='Array[NodePath]([' + ', '.join(NP(x) for x in ('FinRail', 'FinPlanet1', 'FinPlanet2', 'FinPlanet3')) + '])')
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
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PS, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PS, pl+'Planet_Rocky.tscn', 'rock'),
       (PS, so+'Turret_Rapid.tscn', 'rapid'), (PS, so+'Turret_Burst.tscn', 'burst'), (PS, so+'Turret_DeployStrong.tscn', 'deps'), (PS, so+'WindBelt_Solar.tscn', 'solar'), (PS, so+'Turret_GunRev.tscn', 'gunrev'),
       (PS, so+'EinsteinRing.tscn', 'ring'), (PS, so+'WormholeEndpoint.tscn', '4w'), (PS, so+'MilkyWay.tscn', 'mw'), (PS, so+'FinaleZone.tscn', 'fz'),
       ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'), (PS, so+'StarPickup.tscn', 'star'), (PS, 'res://scenes/ui/HUD.tscn', 'hud')]
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for t, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage140" type="Node2D"]
script = ExtResource("1")
stage_id = "stage140"
display_name = "S140_NAME"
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
print('ring at', RP, 'sol', one(l, SOL), 'star', one(l, STAR), 'item(no item)', one(l, ITEM), 'item(laser off)', one(f.g.off(l, ('turret', 0)), ITEM))
if 'write' in sys.argv:
    os.makedirs('../../scenes/stages/stage140', exist_ok=True)
    open('../../scenes/stages/stage140/Stage140.tscn', 'w', encoding='utf-8', newline='\n').write(s); print('wrote', len(s))

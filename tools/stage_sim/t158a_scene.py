# T158a: t158a_D.json(t158a_dbl.py save: 본 맵 D · 층별 해법 sol · 방 답 가운데 cA·cB · 방 들어간 프레임 cf) -> scenes/stages/stage146/Stage146.tscn
# (이중 테서랙트 일반 2 직렬, 틀 = t158b_scene.py + t156a_scene.py 강화판 다섯). python t158a_scene.py [write] [chk]
# 별 = 층 3 기본 해법 길 위 (1067,87.6)(t158a_star8, INBOX 12-26 22:30 ②·22:45: 정석 루트 = 기본 해법 = 별 해법 → 별 해법 export 없음, ReplayRunner가 기본 해법의 별을 잼). 아이템 = 액체질소 능력 무효 (230,85,34)(2026-12-31 lead5, 옛것 = 용암 무효).
import json, os, sys, copy, sim42, sim43
J = json.load(open('t158a_D.json')); D = J['D']; SOLS = J['sol']; cA, cB = J['cA'], J['cB']; CF = J['cf']
SP = tuple(json.loads(os.environ.get('SP146', '[1067.0, 87.6]'))); STAR = None
SOL = tuple(SOLS[2]); ITEM = (230, 85, 34)
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def thr(s): L, a, n = s; return f"PackedInt32Array({L+a}, {L+a+n})"
def nd(n, res, pos, par='.', **kw): return f'[node name="{n}" parent="{par}" instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
def viz(n): return f'[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n\n'
NP = lambda n: f'NodePath("../{n}")'; Z = 'Vector2(0, 0)'
B = D['base']; P = {p.get('ab', 'M'): p for p in B['planets'][:3]}; pu = B['pulsar'][0]; ge = B['geo'][0]; rf = B['refl'][0]
assert P['fire']['strong'] and P['ice']['strong'] and pu['strong'] and ge['strong'] and rf['boost'] and P['M']['cls'] == 1
b = nd('Lava', 'lava', P['fire']['p'], size_class=P['fire']['cls']) + viz('Lava') + nd('Ln2Planet', 'ln2', P['ice']['p'], size_class=P['ice']['cls']) + viz('Ln2Planet')
b += nd('PlanetM', 'rock', P['M']['p'], size_class=1) + viz('PlanetM')
b += nd('PulsarMs', 'ms', pu['p'], on_seconds=pu['on'], off_seconds=pu['off'], phase_seconds=pu['phase'])
b += nd('CarringtonStorm', 'car', ge['p'], radius=float(ge['r']), flip_seconds=ge['flip'], phase_seconds=ge['phase'])
b += nd('BoostReflector', 'boost', rf['p'], rotation=rf['ang'], length=float(rf['len']))
for k, q in enumerate(B['comet']): b += nd(f'Comet{k+1}', 'comet', q['p'], drift_velocity=f"Vector2({q['v'][0]}, {q['v'][1]})", drift_period=q['period'], drift_phase=q['phase'])
b += nd('OrangeHole', 'hole', D['holeA']) + nd('OrangeHoleB', 'hole', D['holeB'], room_id=1)
EA, EB = D['elemsA'], D['elemsB']
def worm(nm, wi, wo, link):
    s = nd(nm + 'In', '4w', wi['p'], partner_path=NP(nm + 'Out'), arrival_offset=Z) + f'[node name="Sprite2D" parent="{nm}In" index="0"]\ntexture = ExtResource("4a")\n\n'
    s += nd(nm + 'Out', '4w', wo['p'], exit_only='true', arrival_offset=Z) + f'[node name="Sprite2D" parent="{nm}Out" index="0"]\ntexture = ExtResource("4a")\n\n'
    return s + f'[node name="{link}" type="Node2D" parent="."]\nscript = ExtResource("4l")\na_path = NodePath("../{nm}In")\nb_path = NodePath("../{nm}Out")\npair_style = 1\n\n'
def wind(nm, w): return nd(nm, 'wind', w['p'], rotation=__import__('math').radians(w['ang']).__round__(6), size=v(w['size']))
# 방 A: ● 웜홀(답) · ▲ 반사판 · ◆ 자기장 / 방 B: ▲ 바람 띠(답) · ● 웜홀 · ◆ 자기장
b += worm('OrangeWorm', *EA[0]['worm'], 'OrangeLink')
ra = EA[1]['refl'][0]; b += nd('OrangeRefl', 'refl', ra['p'], rotation=ra['ang'], length=float(ra['len']))
ma = EA[2]['planets'][0]; b += nd('OrangeMagnet', 'magnet', ma['p'], size_class=ma['cls'], spin=ma['spin']) + viz('OrangeMagnet')
b += wind('OrangeWind', EB[0]['wind'][0]) + worm('OrangeWormB', *EB[1]['worm'], 'OrangeLinkB')
mb = EB[2]['planets'][0]; b += nd('OrangeMagnetB', 'magnet', mb['p'], size_class=mb['cls'], spin=mb['spin']) + viz('OrangeMagnetB')
def room(name, rid, R, pc, pts, els):
    o_ = R['p']; s = f'[node name="{name}" type="Node2D" parent="."]\nposition = {v(o_)}\nscript = ExtResource("room")\nentry_pos = {v(R["entry"])}\nentry_vel = {v(R["vel"])}\n' + (f'room_id = {rid}\n' if rid else '') + '\n'
    s += nd('RoomPlanet', 'rock', (pc['p'][0] - o_[0], pc['p'][1] - o_[1]), name, size_class=pc['cls']) + viz(f'{name}/RoomPlanet')
    for i, (p, (el, lb, extra)) in enumerate(zip(pts, els)):
        s += f'[node name="P{i}" type="Node2D" parent="{name}"]\nposition = {v((p[0] - o_[0], p[1] - o_[1]))}\nscript = ExtResource("pt")\nindex = {i}\nelement = NodePath("../../{el}")\n' + (f'elements = Array[NodePath]([{extra}])\n' if extra else '') + f'label = "{lb}"\n\n'
    return s
RPa, RPb = B['planets'][3], B['planets'][4]
WX = lambda nm, lk: f'NodePath("../../{nm}Out"), NodePath("../../{lk}")'
b += room('Room', 0, D['roomA'], RPa, D['pointsA'], [('OrangeWormIn', 'TESS_LBL_WORMHOLE', WX('OrangeWorm', 'OrangeLink')), ('OrangeRefl', 'TESS_LBL_REFLECTOR', ''), ('OrangeMagnet', 'TESS_LBL_MAGNET', '')])
b += room('RoomB', 1, D['roomB'], RPb, D['pointsB'], [('OrangeWind', 'TESS_LBL_WIND', ''), ('OrangeWormBIn', 'TESS_LBL_WORMHOLE', WX('OrangeWormB', 'OrangeLinkB')), ('OrangeMagnetB', 'TESS_LBL_MAGNET', '')])
b += nd('Ship', '2', B['ship'], initial_velocity=v(B['v0'])) + f'''[node name="Goal" type="Area2D" parent="."]
position = {v(B['G'])}
collision_layer = 0

[node name="Sprite" type="Sprite2D" parent="Goal"]
scale = Vector2(0.59, 0.59)
texture = ExtResource("5")

[node name="GoalShape" type="CollisionShape2D" parent="Goal"]
shape = SubResource("CircleShape2D_1")

''' + nd('StarPickup', 'star', SP)
so = 'res://scenes/objects/space_objects/'; pl = 'res://scenes/objects/planets/'; PSn = 'PackedScene'
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PSn, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PSn, pl+'Planet_Lava.tscn', 'lava'), (PSn, pl+'Planet_Ln2.tscn', 'ln2'),
       (PSn, pl+'Planet_Rocky.tscn', 'rock'), (PSn, pl+'Planet_Magnet.tscn', 'magnet'), (PSn, so+'Pulsar_Ms.tscn', 'ms'), (PSn, so+'GeoStorm_Carrington.tscn', 'car'), (PSn, so+'Reflector_Boost.tscn', 'boost'),
       (PSn, so+'Obstacle_Comet.tscn', 'comet'), (PSn, so+'BlackHole_Orange.tscn', 'hole'), (PSn, so+'Reflector.tscn', 'refl'), (PSn, so+'WindBelt.tscn', 'wind'), (PSn, so+'WormholeEndpoint.tscn', '4w'),
       ('Script', so+'WormholeLink.gd', '4l'), ('Texture2D', 'res://assets/svg/space/wormhole_amber.svg', '4a'), ('Script', so+'TesseractRoom.gd', 'room'), ('Script', so+'TesseractPoint.gd', 'pt'),
       ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'), (PSn, so+'StarPickup.tscn', 'star'), (PSn, 'res://scenes/ui/HUD.tscn', 'hud')]
def tsol(s, rc, cf):  # 본 맵 밀기 + 방 밀기(방 들어간 프레임 cf + 방 답 가운데 A·N) — t158a_dbl.layer와 같은 절대 프레임
    L, a, n = s; return '{"launch_frame": %d, "thrust": [%d, %d, %d, %d]}' % (L, L+a, L+a+n, cf+rc[1], cf+rc[1]+rc[2])
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for t, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage146" type="Node2D"]
script = ExtResource("1")
stage_id = "stage146"
display_name = "S146_NAME"
fuel_seconds = {D['fuel3']}
world_bounds = Rect2(0, 0, {B['wb'][2]}, {B['wb'][3]})
max_speed = {B['vmax']}
solution_thrust = {thr(SOL)}
launch_frame = {SOL[0]}
{'' if STAR is None else f'star_solution_thrust = {thr(STAR)}' + chr(10) + f'star_launch_frame = {STAR[0]}' + chr(10)}item_solution_thrust = {thr(ITEM)}
item_launch_frame = {ITEM[0]}
item_solution_items = {{
"Ln2Planet": "ability_off"
}}
tess_solution = {tsol(SOLS[0], cA, CF[0])}
tess_fuel_seconds = {D['fuel1']}
tess_answer = 0
tess_solution_b = {tsol(SOLS[1], cB, CF[1])}
tess_answer_b = 0
tess_fuel_seconds_b = {D['fuel2']}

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
if 'chk' in sys.argv:
    m3 = sim43.main3(D, 0, 0); m3s = dict(m3, star=SP); li = copy.deepcopy(m3); li['planets'][[k for k, p in enumerate(li['planets']) if p.get('ab') == 'ice'][0]]['item'] = 'ability_off'
    for nm, s_, q_ in (('base', SOL, m3s),) + ((('star', STAR, m3s),) if STAR else ()) + (('item', ITEM, li), ('item without', ITEM, m3), ('idle', (0, 0, 0), m3)):
        L, a, n = s_; r = sim42.run(q_, [L+a], [L+a+n] if n else [L+a], L=L, maxf=3000); print(nm, int(r['res'][0]), 'fuel left %.3f' % r['fuel'][0], 'star', bool(r['got'][0]) if 'got' in r else '-')
if 'write' in sys.argv:
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scenes', 'stages', 'stage146', 'Stage146.tscn')
    os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'w', encoding='utf-8', newline='\n').write(s); print('wrote', os.path.normpath(out))

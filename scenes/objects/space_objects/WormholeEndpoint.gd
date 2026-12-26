extends Area2D

## 짝 `partner_path` 쪽으로 워프(양방향). “인/아웃”이 아니라 서로 짝이 되는 포털 끝.
## T145c 불안정 웜홀: `unstable` 입구는 들어간 순간의 스테이지 frame으로 출구를 고른다 —
## g = posmod(frame + swap_phase, swap_period) < swap_open이면 출구 A(`partner_path`·`arrival_offset`), 아니면 B(`partner_b_path`·`arrival_offset_b`).
## 출구는 `exit_only` 끝점(되돌아 들어가지 않음). 능력 무효(아이템) = 원본(출구 A 고정). 시뮬 sim40 `worm` 항목 alt·ph·per·open·exit.
## T161c 붕괴 웜홀(150 초강화판): `hyper` 입구는 출구 셋이 돌아가며 열린다 — 칸 = mini(g / WORM_HYPER_OPEN, 2): 0 = A · 1 = B · 2 = C(`partner_c_path`).
## hyper 끝점(입구·출구)은 붕괴 블랙홀에 삼켜짐(그룹 collapse_prey) — 삼킨 입구·열린 칸의 삼킨 출구 = 워프 없음. 시뮬 sim44 `worm` hyper·alt2·off_c.

const C_A := Color(0.36, 0.92, 0.95)
const C_B := Color(1.0, 0.42, 0.86)
const C_C := BodyClass.COLLAPSE_ACC
const C_DEAD := Color(0.5, 0.5, 0.55)
const PREY_GROUP := "collapse_prey"  # StageBase.COLLAPSE_PREY_GROUP (T161b)
const HYPER_TEX := preload("res://assets/svg/space/wormhole_collapse.svg")

@export var partner_path: NodePath
@export var arrival_offset := Vector2(48.0, 0.0)
@export var warp_cooldown := 1.3
@export var portal_tint := Color(1.0, 1.0, 1.0, 1.0)
## 스프라이트 회전 속도(rad/s). 물리 프레임마다 돌려서 결정적이다.
@export var spin_speed := 1.6
@export_group("Unstable (T145c)")
## 불안정 입구: 출구 A/B가 swap_period마다 swap_open 프레임씩 번갈아 열린다.
@export var unstable := false
@export var partner_b_path: NodePath
@export var arrival_offset_b := Vector2(48.0, 0.0)
@export var swap_period := BodyClass.WORM_SWAP_PERIOD
@export var swap_open := BodyClass.WORM_SWAP_OPEN
## 프레임 단위 위상(frame 0에 g = swap_phase).
@export var swap_phase := 0
## 출구 전용(들어가도 워프 없음).
@export var exit_only := false
## 출구 그림: 박자를 읽을 불안정 입구, 0 = A · 1 = B · 2 = C(그림만).
@export var beat_source: NodePath
@export var beat_slot := 0
@export_group("Collapse (T161c)")
## 붕괴 웜홀: 입구면 출구 셋(A·B·C, unstable도 켠 것으로 침), 출구면 삼킴 대상. 둘 다 붕괴 블랙홀이 삼킴.
@export var hyper := false
@export var partner_c_path: NodePath
@export var arrival_offset_c := Vector2(48.0, 0.0)

## 능력 무효 아이템(불안정 입구만 대상) — 끄면 원본 웜홀(출구 A 고정).
var ability_on := true:
	set(value):
		ability_on = value
		queue_redraw()
## ItemMark·HUD 클릭 크기.
var body_radius := 26.0

var _cooldown := 0.0
var _sprite: Sprite2D
var _stage: Node


func _ready() -> void:
	collision_layer = 0
	collision_mask = BodyClass.REACH_LAYER  # 우주선 Reach Area를 본다(T15c)
	monitorable = false
	area_entered.connect(_on_area_entered)
	if hyper:
		add_to_group(PREY_GROUP)
		if not exit_only:
			unstable = true
			swap_open = BodyClass.WORM_HYPER_OPEN
	_sprite = get_node_or_null("Sprite2D") as Sprite2D
	if _sprite:
		_sprite.modulate = portal_tint
		if hyper and not exit_only:
			_sprite.texture = HYPER_TEX
		elif unstable:
			_sprite.texture = preload("res://assets/svg/space/wormhole_unstable.svg")
	if unstable:
		add_to_group("item_target")  # StageBase.ITEM_TARGET_GROUP(능력 무효만 맞음)


func is_ability_object() -> bool:
	return unstable


func _physics_process(delta: float) -> void:
	_cooldown = maxf(0.0, _cooldown - delta)
	if _sprite:
		_sprite.rotation += spin_speed * delta
	if unstable or not beat_source.is_empty():
		queue_redraw()


## T161c 붕괴 블랙홀이 삼키는 기준(중심 거리 − 이 값 ≤ 지평선). StageBase가 collapse_prey 그룹만 본다.
func collapse_body() -> float:
	return BodyClass.WORM_HYPER_BODY


## 삼켜졌는가(StageBase._swallow가 그룹을 뺌).
func is_swallowed() -> bool:
	return hyper and not is_in_group(PREY_GROUP)


func set_warp_cooldown(seconds: float) -> void:
	_cooldown = maxf(_cooldown, seconds)


## 이 frame에 열린 출구: 0 = A, 1 = B, 2 = C(붕괴만). 능력 무효면 늘 A.
func open_slot(f: int) -> int:
	if not unstable or not ability_on:
		return 0
	var g := posmod(f + swap_phase, swap_period)
	if hyper:
		return mini(g / swap_open, 2)
	return 0 if g < swap_open else 1


## 칸 k가 열리는 g 구간 (시작, 길이).
func slot_span(k: int) -> Vector2i:
	if hyper:
		return Vector2i(k * swap_open, swap_open if k < 2 else swap_period - 2 * swap_open)
	return Vector2i(0, swap_open) if k == 0 else Vector2i(swap_open, swap_period - swap_open)


func _frame() -> int:
	if _stage == null or not is_instance_valid(_stage):
		_stage = get_tree().get_first_node_in_group("stage")
	return int(_stage.get("frame")) if _stage else 0


func _on_area_entered(area: Area2D) -> void:
	if _cooldown > 0.0 or exit_only or is_swallowed():
		return
	var body := area.get_parent() as Node2D
	if body == null or not body.is_in_group("player"):
		return
	var stage := get_tree().get_first_node_in_group("stage")
	if stage and not stage.get("launched"):
		return  # 준비 단계에는 순간이동하지 않는다(출발 순간 겹쳐 있으면 StageBase.launch()가 다시 알린다).
	var path := partner_path
	var off := arrival_offset
	var slot := open_slot(_frame())
	if slot == 1:
		path = partner_b_path
		off = arrival_offset_b
	elif slot == 2:
		path = partner_c_path
		off = arrival_offset_c
	var partner := get_node_or_null(path) as Node2D
	if partner == null:
		push_warning("Wormhole: partner_path 비어 있거나 잘못됨: %s" % str(path))
		return
	if partner.has_method("is_swallowed") and partner.call("is_swallowed"):
		return  # T161c: 열린 출구가 삼켜졌으면 워프 없이 지나감
	if partner.has_method("set_warp_cooldown"):
		partner.call("set_warp_cooldown", warp_cooldown)
	(body as Node2D).global_position = partner.global_position + off


## 그림만: 불안정 입구 = 열린 출구 색의 흔들리는 테두리, 출구 = 글자 A/B + 남은 박자 호.
func _draw() -> void:
	var f := _frame()
	if unstable:
		var slot := open_slot(f)
		var cols := [C_A, C_B, C_C]
		var col: Color = cols[slot]
		var tgt := get_node_or_null([partner_path, partner_b_path, partner_c_path][slot])
		if tgt != null and tgt.has_method("is_swallowed") and tgt.call("is_swallowed"):
			col = C_DEAD  # T161c: 열린 칸 출구가 삼켜짐 = 이 박자엔 워프 없음(회색)
		if not ability_on:
			draw_arc(Vector2.ZERO, 30.0, 0.0, TAU, 48, Color(C_A, 0.7), 2.0, true)
			return
		var pts := PackedVector2Array()
		for i in 49:
			var a := TAU * i / 48.0
			var r := 30.0 + 2.6 * sin(a * 7.0 + f * 0.21) + 1.6 * sin(a * 3.0 - f * 0.13)
			pts.append(Vector2(cos(a), sin(a)) * r)
		draw_polyline(pts, Color(col, 0.85), 2.4, true)
		# 바뀌기 30f 전부터 다음 출구 색이 바깥에서 깜박인다.
		var g := posmod(f + swap_phase, swap_period)
		var sp := slot_span(slot)
		var left := sp.x + sp.y - g
		var nxt := (slot + 1) % (3 if hyper else 2)
		if left <= 30 and (f / 5) % 2 == 0:
			draw_arc(Vector2.ZERO, 36.0, 0.0, TAU, 48, Color(cols[nxt], 0.7), 2.0, true)
		return
	if beat_source.is_empty():
		return
	var src := get_node_or_null(beat_source)
	if src == null:
		return
	var c: Color = [C_A, C_B, C_C][beat_slot]
	var font := ThemeDB.fallback_font
	draw_string(font, Vector2(-5, -30), ["A", "B", "C"][beat_slot], HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color(c, 0.95))
	if not src.get("ability_on") and beat_slot >= 1:
		draw_arc(Vector2.ZERO, 27.0, 0.0, TAU, 48, Color(0.6, 0.6, 0.65, 0.35), 2.0, true)
		return
	var per: int = src.swap_period
	var gg := posmod(f + int(src.swap_phase), per)
	var is_open: bool = src.open_slot(f) == beat_slot
	# 칸 구간 [start, start + length). 열림: 남은 프레임 비율만큼 밝은 호 / 닫힘: 열릴 때까지 흐린 호가 차오름.
	var span: Vector2i = src.slot_span(beat_slot)
	var start := span.x
	var length := span.y
	var gap := per - length
	if is_open:
		var frac := 1.0 - float(gg - start) / float(length)
		draw_arc(Vector2.ZERO, 27.0, -PI / 2, -PI / 2 + TAU * frac, 48, Color(c, 0.95), 3.5, true)
	else:
		var waited := posmod(gg - (start + length), per)
		var frac2 := float(waited) / float(gap)
		draw_arc(Vector2.ZERO, 27.0, -PI / 2, -PI / 2 + TAU * frac2, 48, Color(c, 0.3), 2.0, true)

@tool
extends "res://scenes/objects/planets/PlanetGravity.gd"

## 능력 행성(T30, 단원 3). 중력·충돌·크기는 보통 행성과 같다(등급 표). 능력은 BodyClass 능력 표 한 곳.
## 판정은 StageBase._apply_abilities()가 출발 뒤 매 프레임 in_zone()으로 한다(Area 지연 없음, 시뮬 sim12와 같은 식).
## 특수 효과(영역 링·얼음 결정·불씨)는 보이기만 하고 sim_tick(t)으로만 움직인다. ability_on=false면 능력도 효과도 꺼진다
## (T36 능력 무효 아이템, ReplayRunner `ability_off`).
## T42: 자기장(MAG) = 영역 안에서 속도 방향만 spin 쪽으로 돈다(StageBase._apply_abilities). 자기력선이 spin 방향으로 돈다.
## T58: 붉은 요정(SPRITE) = fan_dir_deg 쪽 부채꼴(몸체 + 30 ~ 영향권, ±40°) 안이면 연료가 차고 열이 오른다(화염과 같은 게이지).

## T74: 바람(WIND, 금성 초회전) = 고리(몸체 + WIND_MARGIN ~ 영향권 × WIND_OUTER) 안이면 접선 × spin 방향 고정 가속
##   (StageBase가 중력과 같은 자리에서 wind_accel()을 더한다, 연료 안 씀, 상한 그대로). 구름 줄무늬 호가 spin 방향으로 돈다.

## T76a: 전파 돌풍(FRB) = BodyClass.FRB_PERIOD_F 프레임마다 몸체에서 고리 파면이 퍼지고(영향권에서 사라짐), 파면이 우주선을
##   지나는 프레임에 바깥쪽으로 FRB_PUSH를 한 번(파면 하나에 한 번). 영역 능력이 아니라 in_zone은 늘 false.
##   StageBase._frb_accel()이 바람과 같은 자리에서 frb_push()/DT를 더한다. 터지기 FRB_WARN_F 프레임 전부터 몸체 둘레가 차오른다.

## T80: 번개 제트 셋(BodyClass 제트 표, 판정은 우주선 중심, 프레임 정수):
##   BLUE = jet_dir_deg 방향 짧은 빔 안이면 빔 방향 가속(StageBase._wind_accel, 바람 자리).
##   GIANT = 영향권 끝까지 닿는 빔이 주기로 켜짐(jet_phase), 켜진 빔 안 = 실패 JET(StageBase._apply_hazards, 보호막이 막음).
##   TGF = 고리 영역에 주기 섬광, 섬광 때 영역 안이면 추진 잠김(StageBase._apply_tgf). 셋 다 in_zone은 늘 false.

## T91: 마그네타(MAGNETAR, BodyClass 마그네타 표) = 좁은 자기장 영역(몸체 + MGR_MARGIN) 안이면 자기장 행성처럼 속도가 돈다
##   (StageBase._apply_abilities, spin × MGR_TURN) + SGR_PERIOD_F 프레임마다 몸체에서 폭발 링이 퍼져 닿으면 실패 SGR
##   (StageBase._apply_hazards, sgr_hits). 능력 무효면 둘 다 꺼진다. 위상 = sgr_phase(초).

## T136a 강화판 A: strong(ICE·FIRE에만 뜻) = 액체질소·용암. 영역 × STRONG_ZONE, 감속 × LN2_DRAG / 열 오름 × LAVA_HEAT.
##   능력 무효(ability_on=false)면 강화판도 능력이 완전히 꺼진다(원본에 무효를 쓸 때와 같음, INBOX 2026-12-22 09:20 —
##   12-13 "원본 수준까지만"을 뒤집음). 중력·몸체 그림은 그대로.

const GROUP := "ability_planet"
enum Ability { ICE, FIRE, MAG, SPRITE, WIND, FRB, BLUE, GIANT, TGF, MAGNETAR }

@export var ability: Ability = Ability.ICE:
	set(value):
		ability = value
		queue_redraw()

## 자기장 회전 방향(T42): 1 = 화면에서 시계 방향, −1 = 반시계. ICE·FIRE에는 쓰지 않는다.
@export_enum("반시계:-1", "시계:1") var spin := 1:
	set(value):
		spin = value
		queue_redraw()

## 붉은 요정 부채꼴 방향(도, T58): 90 = 화면 아래, 0 = 오른쪽. SPRITE에만 쓴다.
@export var fan_dir_deg := 90.0:
	set(value):
		fan_dir_deg = value
		queue_redraw()

## 전파 돌풍 위상(초, T76a): 프레임 f의 파면 나이 = (f + round(burst_phase·60)) % FRB_PERIOD_F. 0 = 프레임 0에 터짐. FRB에만 쓴다.
@export var burst_phase := 0.0:
	set(value):
		burst_phase = value
		queue_redraw()

## 제트 빔 방향(도, T80): 0 = 오른쪽, 90 = 화면 아래. BLUE·GIANT에 쓴다.
@export var jet_dir_deg := -90.0:
	set(value):
		jet_dir_deg = value
		if is_inside_tree():
			_orient_sprite()
		queue_redraw()

## 제트 위상(초, T80): 프레임 f의 주기 나이 = (f + round(jet_phase·60)) % JET_PERIOD_F. 0 = 프레임 0에 켜짐/섬광. GIANT·TGF.
@export var jet_phase := 0.0:
	set(value):
		jet_phase = value
		queue_redraw()

## SGR 링 위상(초, T91): 프레임 f의 링 나이 = (f + round(sgr_phase·60)) % SGR_PERIOD_F. 0 = 프레임 0에 터짐. MAGNETAR에만 쓴다.
@export var sgr_phase := 0.0:
	set(value):
		sgr_phase = value
		queue_redraw()

## 자기꼬리 방향(도, T145b): 0 = 오른쪽, 90 = 화면 아래. MAG + strong(자기꼬리 행성)에만 쓴다.
@export var tail_dir_deg := 0.0:
	set(value):
		tail_dir_deg = value
		queue_redraw()

## 강화판(T136a): ICE + strong = 액체질소, FIRE + strong = 용암. 프리팹 Planet_Ln2·Planet_Lava.
## T141b: FRB + strong = 반복 FRB(파면 FRB_REPEAT 겹, 무효 = 파면 없음). 프리팹 Planet_FrbRep.
## T145a: BLUE + strong = 강화 블루 제트, GIANT + strong = 초거대 제트, TGF + strong = 강화 TGF(BodyClass 강화판 E 표, 무효 = 능력 꺼짐).
##   프리팹 Planet_JetBlueStrong·Planet_JetSuper·Planet_TgfStrong.
## T145b: SPRITE + strong = 거대 요정, MAGNETAR + strong = 거대 플레어 마그네타, MAG + strong = 자기꼬리 행성(BodyClass 강화판 F 표, 무효 = 능력 꺼짐).
##   프리팹 Planet_SpriteGiant·Planet_MagnetarFlare·Planet_Magtail.
@export var strong := false:
	set(value):
		strong = value
		queue_redraw()

## T161g: SPRITE + strong + hyper = 검은 요정(급유 × BLACK_SPRITE_FUEL, 열 × BLACK_SPRITE_HEAT, 검은 번개 + 주황 외곽선). 프리팹 Planet_SpriteBlack.
## T161b: MAGNETAR + strong + hyper = 붕괴 마그네타(150 초강화판, BodyClass FLARE_HYPER_*). 프리팹 Planet_MagnetarCollapse.
## 거대 링 = 주황 ACC. 무효 = 강화판과 같이 능력 꺼짐. 붕괴 블랙홀에 닿으면 행성 삼킴(collapse_body)으로 링·영역이 함께 꺼짐.
@export var hyper := false:
	set(value):
		hyper = value
		queue_redraw()

var ability_on := true:
	set(value):
		ability_on = value
		queue_redraw()

var _t := 0.0

const C_FROST := Color(0.75, 0.92, 1.0)
const C_HEAT := Color(1.0, 0.55, 0.24)
const C_EMBER_HOT := Color(1.0, 0.86, 0.45)
const C_EMBER_COOL := Color(1.0, 0.33, 0.2)
const C_MAG := Color(1.0, 0.95, 0.48)
const C_SPRITE := Color(1.0, 0.25, 0.3)
const C_SPRITE_HOT := Color(1.0, 0.62, 0.7)
const C_WIND := Color(1.0, 0.86, 0.62)
const C_FRB := Color(0.4, 1.0, 0.85)
const C_FRB_REP := Color(0.55, 0.85, 1.0)  # T141b 반복 FRB 뒤 겹: 더 푸른 청록
## 반복 FRB(능력 켜짐) 색: 짙은 에메랄드 + 뒤 겹 짙은 청록(2026-12-20 사람: 원본과 한눈에 구분). 무효면 원본 색.
const C_FRB_STRONG := Color(0.0, 0.88, 0.5)
const C_FRB_REP_STRONG := Color(0.0, 0.68, 0.72)
const C_BLUE := Color(0.36, 0.66, 1.0)
const C_BLUE_HOT := Color(0.78, 0.9, 1.0)
const C_GIANT := Color(1.0, 0.3, 0.62)
const C_GIANT_HOT := Color(1.0, 0.78, 0.92)
const C_TGF := Color(0.96, 0.97, 1.0)
const C_SUPER := Color(0.9, 0.08, 0.26)  # T145a 초거대 제트 바깥 겹: 진홍
const C_MGR := Color(0.93, 0.9, 1.0)
const C_SGR := Color(1.0, 0.42, 0.86)
const C_SGR_HOT := Color(1.0, 0.86, 0.97)
const C_SPRITE_GIANT := Color(0.86, 0.04, 0.24)  # T145b 거대 요정: 진홍
const C_FLARE := Color(1.0, 0.97, 1.0)  # T145b 거대 링: 흰
const C_AURORA := Color(0.45, 1.0, 0.7)  # T145b 자기꼬리: 오로라 초록
const C_LN2 := Color(0.2, 0.85, 1.0)  # T136a 액체질소: 시안 서리(2026-12-20 사람: 원본 흰 서리와 구분)
const C_LAVA := Color(1.0, 0.3, 0.12)  # T136a 용암: 더 짙은 붉은 열
## 2026-12-20 사람: 강화판은 색으로 한눈에 구분(능력 켜짐일 때만, 무효면 원본 색).
const C_BLUE_S := Color(0.0, 0.85, 1.0)  # 강화 블루 제트: 전기 시안
const C_BLUE_HOT_S := Color(0.75, 1.0, 1.0)
const C_GIANT_S := Color(0.72, 0.0, 0.16)  # 초거대 제트: 검붉은 기둥 + 흰 심
const C_GIANT_HOT_S := Color(1.0, 0.92, 0.92)
const C_TGF_S := Color(0.68, 0.42, 1.0)  # 강화 TGF: 짙은 보라 번개
const C_SPRITE_GIANT_BOLT := Color(1.0, 0.68, 0.12)  # 거대 요정: 주황·금빛 번개
const C_SGR_S := Color(0.92, 0.08, 0.72)  # 거대 플레어 마그네타: 짙은 자홍
const C_MAG_S := Color(0.15, 0.95, 0.85)  # 자기꼬리 행성: 청록 자기장선
const C_MGR_S := Color(1.0, 0.55, 0.92)  # 거대 플레어 마그네타 자기력선: 자홍빛
const C_JET_BLACK := Color(0.03, 0.015, 0.01)  # T161h 장식 제트: 검은 기둥(가장자리·번개 외곽 = COLLAPSE_ACC)
const C_JET_HOT_C := Color(1.0, 0.89, 0.75)  # T161h 장식 제트 심·예고 뿌리: 연주황
const C_SGR_C := Color(0.95, 0.42, 0.1)  # T161b 붕괴 마그네타 SGR 링·거대 링 바깥 겹: 짙은 주황(거대 링 심은 COLLAPSE_ACC)
const SGR_COUNT_W := 5.0  # 마그네타 남은 때 고리 굵기 · 자기장 테두리에서 띄움
const SGR_COUNT_GAP := 7.0
const C_SGR_COUNT := Color(0.68, 0.6, 1.0)
const BOLTS := 7
const CRYSTALS := 8
const EMBERS := 10


func _ready() -> void:
	super._ready()
	_orient_sprite()
	if Engine.is_editor_hint():
		return
	add_to_group(GROUP)


func is_ice() -> bool:
	return ability == Ability.ICE


## 강화가 지금 걸려 있는가(강화판 + 능력 무효 아님). 능력 무효면 능력 자체가 꺼진다.
func strong_active() -> bool:
	return strong and ability_on and (ability == Ability.ICE or ability == Ability.FIRE)


## 서리 감속(1/s): 얼음 ICE_DRAG, 액체질소 × LN2_DRAG.
func ice_drag() -> float:
	return BodyClass.ICE_DRAG * (BodyClass.LN2_DRAG if strong_active() else 1.0)


## 열 오름(1/s): 화염 HEAT_RATE, 용암 × LAVA_HEAT.
func heat_rate() -> float:
	return BodyClass.HEAT_RATE * (BodyClass.LAVA_HEAT if strong_active() else 1.0)


func is_fire() -> bool:
	return ability == Ability.FIRE


func is_mag() -> bool:
	return ability == Ability.MAG


func is_sprite() -> bool:
	return ability == Ability.SPRITE


func is_wind() -> bool:
	return ability == Ability.WIND


## 바람 고리 안이면 접선 가속(px/s²), 밖이거나 능력이 꺼졌으면 0. spin 1 = 화면 시계.
func wind_accel(world_pos: Vector2) -> Vector2:
	if ability != Ability.WIND or not in_zone(world_pos):
		return Vector2.ZERO
	var rel := world_pos - global_position
	return rel.normalized().rotated(PI / 2.0) * float(spin) * BodyClass.WIND_ACCEL


func is_frb() -> bool:
	return ability == Ability.FRB


func _frb_shift() -> int:
	return roundi(burst_phase * 60.0)


## 프레임 f의 파면 반경(몸체에서 출발). 영향권에 닿으면 사라진다 → 살아 있음은 frb_front(f) < gravity_radius.
func frb_front(f: int) -> float:
	var k := posmod(f + _frb_shift(), BodyClass.FRB_PERIOD_F)
	return body_radius + k * BodyClass.FRB_STEP


## 겹마다 마지막으로 민 파면 번호(파면 하나는 한 번만 민다). 원본 = 겹 0만.
var _frb_last_wave := [-2147483648, -2147483648, -2147483648]


## 테서랙트 층을 다시 시작할 때(StageBase._reset_layer) 민 파면 기록을 지운다 — 층마다 새 run(시뮬)과 같게
## (T158b: 층 2가 민 파면 번호를 층 3이 같은 번호라 건너뛰었다).
func reset_frb() -> void:
	_frb_last_wave = [-2147483648, -2147483648, -2147483648]


## 파면 겹 수(T141b): 반복 FRB(strong)이고 능력이 켜졌으면 FRB_REPEAT, 아니면 1(능력 무효면 frb 자체가 꺼짐).
func frb_reps() -> int:
	return BodyClass.FRB_REPEAT if (strong and ability_on and ability == Ability.FRB) else 1


## 파면이 이번 프레임에 우주선을 지났으면 바깥쪽 속도(px/s)를, 아니면 0. 지남 = 직전 프레임 시작 위치(prev)는 그때 파면 밖,
## 이번 프레임 시작 위치(pos)는 지금 파면 안(경계 포함). 능력이 꺼졌으면 0(반복 FRB는 무효여도 원본 한 겹). 시뮬 sim18·sim37과 같은 식.
## 반복 FRB: 겹 i는 FRB_REPEAT_GAP × i 프레임 늦은 같은 파면. 한 프레임에 겹 하나만 민다(겹 0부터).
func frb_push(prev: Vector2, pos: Vector2, f: int) -> Vector2:
	if ability != Ability.FRB or not ability_on:
		return Vector2.ZERO
	var d := pos.distance_to(global_position)
	var dp := prev.distance_to(global_position)
	for i in frb_reps():
		var g := f + _frb_shift() - i * BodyClass.FRB_REPEAT_GAP
		var wave := floori(float(g) / BodyClass.FRB_PERIOD_F)
		if wave == _frb_last_wave[i]:
			continue
		var k := g - wave * BodyClass.FRB_PERIOD_F
		var r_now := body_radius + k * BodyClass.FRB_STEP
		if r_now >= gravity_radius:
			continue
		var r_prev := body_radius + (k - 1) * BodyClass.FRB_STEP
		if d > r_now or dp <= r_prev:
			continue
		_frb_last_wave[i] = wave
		return (pos - global_position).normalized() * BodyClass.FRB_PUSH
	return Vector2.ZERO


## 블루·자이언트 몸체 무늬(SVG에서 위 = −90°)를 빔 방향으로 돌린다(그림만).
func _orient_sprite() -> void:
	var sp := get_node_or_null("Sprite") as Sprite2D
	if sp and (ability == Ability.BLUE or ability == Ability.GIANT):
		sp.rotation = deg_to_rad(jet_dir_deg + 90.0)


func is_blue() -> bool:
	return ability == Ability.BLUE


func is_giant() -> bool:
	return ability == Ability.GIANT


func is_tgf() -> bool:
	return ability == Ability.TGF


## 프레임 f의 제트 주기 나이(0 ~ JET_PERIOD_F − 1).
func jet_age(f: int) -> int:
	return posmod(f + roundi(jet_phase * 60.0), BodyClass.JET_PERIOD_F)


## 강화판 E(T145a)가 걸렸나: 제트 셋 + strong + 능력 켜짐(무효면 능력 자체가 꺼짐).
func jet_strong() -> bool:
	return strong and ability_on and (ability == Ability.BLUE or ability == Ability.GIANT or ability == Ability.TGF)


## 빔 반폭: 원본 JET_HALF_W, 강화 블루 BLUE_STRONG_HALF_W, 초거대 SUPER_JET_HALF_W.
func jet_half_w() -> float:
	if not jet_strong():
		return BodyClass.JET_HALF_W
	return BodyClass.BLUE_STRONG_HALF_W if ability == Ability.BLUE else BodyClass.SUPER_JET_HALF_W


## 빔 끝(행성 중심에서 축 거리): 블루 = 영향권 × BLUE_REACH(강화 BLUE_STRONG_REACH), 자이언트 = 영향권(초거대 × SUPER_JET_REACH).
func beam_end() -> float:
	var st := jet_strong()
	if ability == Ability.BLUE:
		return gravity_radius * (BodyClass.BLUE_STRONG_REACH if st else BodyClass.BLUE_REACH)
	return gravity_radius * BodyClass.SUPER_JET_REACH if st else gravity_radius


## TGF 영역 여유·잠김 프레임(강화 TGF면 강화 값).
func tgf_margin() -> float:
	return BodyClass.TGF_STRONG_MARGIN if jet_strong() else BodyClass.TGF_MARGIN


func tgf_lock_f() -> int:
	return BodyClass.TGF_STRONG_LOCK_F if jet_strong() else BodyClass.TGF_LOCK_F


## 우주선 중심이 빔 직사각형 안인가(켜짐과 무관). 시뮬 sim19와 같은 식.
func in_beam(world_pos: Vector2) -> bool:
	var rel := world_pos - global_position
	var d := Vector2.from_angle(deg_to_rad(jet_dir_deg))
	var along := rel.dot(d)
	return along >= body_radius and along < beam_end() and absf(rel.cross(d)) < jet_half_w()


## 블루 제트: 빔 안이면 빔 방향 가속(px/s²), 아니면 0.
func blue_accel(world_pos: Vector2) -> Vector2:
	if ability != Ability.BLUE or not ability_on or not in_beam(world_pos):
		return Vector2.ZERO
	return Vector2.from_angle(deg_to_rad(jet_dir_deg)) * (BodyClass.BLUE_STRONG_ACCEL if jet_strong() else BodyClass.BLUE_ACCEL)


## 자이언트 제트: 프레임 f에 빔이 켜져 있고 우주선 중심이 빔 안이면 true(실패 JET).
func giant_hits(world_pos: Vector2, f: int) -> bool:
	return ability == Ability.GIANT and ability_on and jet_age(f) < BodyClass.GIANT_ON_F and in_beam(world_pos)


## TGF: 프레임 f가 섬광이고 우주선 중심이 영역 안이면 true(추진 잠김).
func tgf_hits(world_pos: Vector2, f: int) -> bool:
	return ability == Ability.TGF and ability_on and jet_age(f) < BodyClass.TGF_FLASH_F \
		and world_pos.distance_to(global_position) < body_radius + tgf_margin()


func is_magnetar() -> bool:
	return ability == Ability.MAGNETAR


## 강화판 F(T145b)가 걸렸나: 요정·마그네타·자기장 + strong + 능력 켜짐(무효면 능력 자체가 꺼짐).
func f_strong() -> bool:
	return strong and ability_on and (ability == Ability.SPRITE or ability == Ability.MAGNETAR or ability == Ability.MAG)


## 붉은 요정 부채꼴 반각(도). 거대 요정 = GIANT_SPRITE_HALF_ANGLE.
func sprite_half_deg() -> float:
	return BodyClass.GIANT_SPRITE_HALF_ANGLE if f_strong() else BodyClass.SPRITE_HALF_ANGLE


## 붉은 요정 열 오름(초당). 거대 요정 = × GIANT_SPRITE_HEAT. 원본은 옛 식(HEAT_RATE × SPRITE_HEAT) 그대로.
func sprite_heat() -> float:
	if f_strong():
		return BodyClass.HEAT_RATE * BodyClass.SPRITE_HEAT * (BodyClass.BLACK_SPRITE_HEAT if hyper else BodyClass.GIANT_SPRITE_HEAT)
	return BodyClass.HEAT_RATE * BodyClass.SPRITE_HEAT


## 붉은 요정 급유(초/초). T161g 검은 요정(hyper, 능력 켜짐) = × BLACK_SPRITE_FUEL, 나머지는 SPRITE_FUEL 그대로.
func sprite_fuel() -> float:
	if hyper and f_strong():
		return BodyClass.SPRITE_FUEL * BodyClass.BLACK_SPRITE_FUEL
	return BodyClass.SPRITE_FUEL


## T161g 검은 요정이 걸렸나(그림): SPRITE + strong + hyper + 능력 켜짐.
func black_sprite() -> bool:
	return hyper and f_strong() and ability == Ability.SPRITE


## 자기장 회전 배율(자기꼬리 = MAGTAIL_TURN, 원본 1).
func mag_turn_mult() -> float:
	return BodyClass.MAGTAIL_TURN if f_strong() else 1.0


## 프레임 f의 SGR 차례가 거대 링인가(거대 플레어 + 능력 켜짐, 차례 c의 posmod(c, FLARE_EVERY) == FLARE_EVERY − 1).
func flare_cycle(f: int) -> bool:
	if not (f_strong() and ability == Ability.MAGNETAR):
		return false
	var n := f + roundi(sgr_phase * 60.0)
	var c := (n - posmod(n, BodyClass.SGR_PERIOD_F)) / BodyClass.SGR_PERIOD_F
	var ev := flare_every()
	return posmod(c, ev) == ev - 1


## T161b 붕괴 마그네타(hyper)면 초강화 수치. 거대 링 차례 간격·퍼지는 속도·예고 길이.
func flare_every() -> int:
	return BodyClass.FLARE_HYPER_EVERY if hyper else BodyClass.FLARE_EVERY


func flare_step() -> float:
	return BodyClass.FLARE_HYPER_STEP if hyper else BodyClass.FLARE_STEP


func flare_warn_f() -> int:
	return BodyClass.FLARE_HYPER_WARN_F if hyper else BodyClass.FLARE_WARN_F


## 거대 링 반경(나이 k).
func flare_radius(k: int) -> float:
	return body_radius + k * flare_step()


## 거대 링(T145b): sgr_hits와 같은 식에 속도·반폭·끝(영향권 × FLARE_REACH)만 다름. 시뮬 sim39와 같은 식.
func flare_hits(prev: Vector2, pos: Vector2, f: int) -> bool:
	if not flare_cycle(f):
		return false
	var k := sgr_age(f)
	var r1 := flare_radius(k)
	if r1 >= gravity_radius * BodyClass.FLARE_REACH:
		return false
	var s1 := pos.distance_to(global_position) - r1
	if absf(s1) <= BodyClass.FLARE_HALF_W:
		return true
	return k >= 1 and (prev.distance_to(global_position) - (r1 - flare_step())) * s1 < 0.0


## 프레임 f의 SGR 링 나이(0 ~ SGR_PERIOD_F − 1).
func sgr_age(f: int) -> int:
	return posmod(f + roundi(sgr_phase * 60.0), BodyClass.SGR_PERIOD_F)


## 나이 k인 링의 반경. 살아 있음 = 반경 < 영향권.
func sgr_radius(k: int) -> float:
	return body_radius + k * BodyClass.SGR_STEP


## SGR 링: 프레임 f에 살아 있는 링이 우주선 중심(끝 위치 pos)에서 SGR_HALF_W 안이거나, 프레임 시작 위치(prev)와 끝 위치 사이에
## 링이 우주선을 넘어갔으면 true(실패 SGR). 능력이 꺼졌으면 false. 시뮬 sim20과 같은 식.
func sgr_hits(prev: Vector2, pos: Vector2, f: int) -> bool:
	if ability != Ability.MAGNETAR or not ability_on or flare_cycle(f):  # T145b: 거대 링 차례엔 작은 링 없음
		return false
	var k := sgr_age(f)
	var r1 := sgr_radius(k)
	if r1 >= gravity_radius:
		return false
	var s1 := pos.distance_to(global_position) - r1
	if absf(s1) <= BodyClass.SGR_HALF_W:
		return true
	return k >= 1 and (prev.distance_to(global_position) - (r1 - BodyClass.SGR_STEP)) * s1 < 0.0


## 열 게이지를 올리는 능력인가(화염·붉은 요정). StageBase.has_heat_planet이 HUD 열 게이지를 보일지 정한다.
func is_hot() -> bool:
	return ability == Ability.FIRE or ability == Ability.SPRITE


## 능력 무효 아이템 대상 표시(GameState.item_fits). 가스 구름도 같은 메서드를 가진다.
func is_ability_object() -> bool:
	return true


func zone_radius() -> float:
	match ability:
		Ability.ICE:
			return (body_radius + BodyClass.FROST_MARGIN) * (BodyClass.STRONG_ZONE if strong_active() else 1.0)
		Ability.FIRE:
			return (body_radius + BodyClass.HEAT_MARGIN) * (BodyClass.STRONG_ZONE if strong_active() else 1.0)
		Ability.SPRITE:
			return gravity_radius
		Ability.WIND:
			return gravity_radius * BodyClass.WIND_OUTER
		Ability.FRB:
			return gravity_radius
		Ability.GIANT:
			return beam_end()
		Ability.BLUE:
			return beam_end()
		Ability.TGF:
			return body_radius + tgf_margin()
		Ability.MAGNETAR:
			return body_radius + BodyClass.MGR_MARGIN
	return body_radius + BodyClass.MAG_MARGIN


## 붉은 요정 부채꼴·바람 고리 안쪽 반경.
func fan_inner() -> float:
	if ability == Ability.WIND:
		return body_radius + BodyClass.WIND_MARGIN
	return body_radius + BodyClass.SPRITE_MARGIN


## 우주선 중심이 능력 영역 안인가. 능력이 꺼졌으면 늘 false.
func in_zone(world_pos: Vector2) -> bool:
	if not ability_on or (ability >= Ability.FRB and ability != Ability.MAGNETAR):  # FRB·제트 셋은 영역 능력이 아니다(_apply_abilities 밖)
		return false
	var d := world_pos.distance_to(global_position)
	if ability == Ability.WIND:
		return d >= fan_inner() and d < zone_radius()
	if ability == Ability.MAG and f_strong() and d >= zone_radius():
		return in_tail(world_pos)
	if ability != Ability.SPRITE:
		return d < zone_radius()
	if d < fan_inner() or d >= zone_radius():
		return false
	var rel := world_pos - global_position
	return absf(angle_difference(deg_to_rad(fan_dir_deg), rel.angle())) <= deg_to_rad(sprite_half_deg())


## 자기꼬리 물방울(T145b, 원 밖 부분): 가늘어지는 캡슐. 축 = tail_dir_deg, 축 길이 Ls = R + MAGTAIL_LEN − MAGTAIL_END,
## t = clamp(축 성분 / Ls, 0, 1), 반경 = R + (MAGTAIL_END − R)·t. 시뮬 sim39와 같은 식.
func in_tail(world_pos: Vector2) -> bool:
	var rel := world_pos - global_position
	var d := Vector2.from_angle(deg_to_rad(tail_dir_deg))
	var big_r := zone_radius()
	var ls := big_r + BodyClass.MAGTAIL_LEN - BodyClass.MAGTAIL_END
	var t := clampf((rel.x * d.x + rel.y * d.y) / ls, 0.0, 1.0)
	var r := big_r + (BodyClass.MAGTAIL_END - big_r) * t
	return (rel - d * (t * ls)).length() < r


func sim_tick(t: float) -> void:
	super.sim_tick(t)
	var same := ability == Ability.SPRITE and floori(_t * 10.0) == floori(t * 10.0)
	_t = t
	if not same:  # 요정 그림은 0.1초마다만 바뀜(_draw_sprite의 tick) — 그 사이엔 다시 안 그림(렉 2026-12-28)
		queue_redraw()


func _draw() -> void:
	if not ability_on:
		_mag_rings_hide()
		return
	var zr := zone_radius()
	match ability:
		Ability.ICE:
			_draw_frost(zr)
		Ability.FIRE:
			_draw_heat(zr)
		Ability.MAG:
			_draw_mag(zr)
		Ability.SPRITE:
			_draw_sprite(zr)
		Ability.WIND:
			_draw_wind(zr)
		Ability.FRB:
			_draw_frb(zr)
		Ability.BLUE:
			_draw_blue()
		Ability.GIANT:
			_draw_giant()
		Ability.TGF:
			_draw_tgf(zr)
		Ability.MAGNETAR:
			_draw_magnetar(zr)


## 빔 직사각형 꼭짓점(로컬): 축 a0 ~ a1, 반폭 w.
func _beam_poly(a0: float, a1: float, w0: float, w1: float) -> PackedVector2Array:
	var d := Vector2.from_angle(deg_to_rad(jet_dir_deg))
	var n := d.orthogonal()
	return PackedVector2Array([d * a0 + n * w0, d * a1 + n * w1, d * a1 - n * w1, d * a0 - n * w0])


## 블루 제트: 판정 직사각형 = 옅은 파랑 면 + 가장자리 선, 안에서 빔 방향으로 흘러가는 갈매기 화살촉(밀리는 방향),
## 뿌리는 밝은 원뿔(넓어지며 바깥으로). 늘 켜져 있다.
func _draw_blue() -> void:
	var w := jet_half_w()
	var st := jet_strong()
	var cb: Color = C_BLUE_S if st else C_BLUE
	var cbh: Color = C_BLUE_HOT_S if st else C_BLUE_HOT
	var a0 := body_radius
	var a1 := beam_end()
	var d := Vector2.from_angle(deg_to_rad(jet_dir_deg))
	var n := d.orthogonal()
	draw_colored_polygon(_beam_poly(a0, a1, w, w), Color(cb, 0.13))
	draw_colored_polygon(_beam_poly(a0, a0 + (a1 - a0) * 0.55, w * 0.3, w * 0.85), Color(cb, 0.22))
	for e: float in [-1.0, 1.0]:
		draw_line(d * a0 + n * w * e, d * a1 + n * w * e, Color(cb, 0.55), 1.5, true)
	draw_line(d * a1 + n * w, d * a1 - n * w, Color(cb, 0.3), 1.0, true)
	var span := a1 - a0
	for i in 3:
		var u := fposmod(_t * 1.4 + i / 3.0, 1.0)
		var c := d * (a0 + 10.0 + (span - 20.0) * u)
		var alpha := 0.9 * sin(u * PI)
		draw_polyline(PackedVector2Array([c - d * 7.0 + n * 11.0, c, c - d * 7.0 - n * 11.0]), Color(cbh, alpha), 2.5, true)
	draw_circle(d * (a0 + 2.0), 7.0, Color(cbh, 0.55))
	if st:  # T145a 강화: 흰 심(뿌리 → 끝 가늘어짐) + 바깥 겹 테두리 + 화살촉 한 줄 더
		draw_colored_polygon(_beam_poly(a0, a1, w * 0.45, w * 0.15), Color(cbh, 0.22))
		for e: float in [-1.0, 1.0]:
			draw_line(d * a0 + n * (w + 4.0) * e, d * a1 + n * (w + 4.0) * e, Color(cbh, 0.35), 1.0, true)
		for i in 3:
			var u2 := fposmod(_t * 1.4 + i / 3.0 + 1.0 / 6.0, 1.0)
			var c2 := d * (a0 + 10.0 + (span - 20.0) * u2)
			draw_polyline(PackedVector2Array([c2 - d * 7.0 + n * 15.0, c2, c2 - d * 7.0 - n * 15.0]),
				Color(cbh, 0.7 * sin(u2 * PI)), 2.0, true)
		draw_circle(d * (a0 + 2.0), 11.0, Color(cbh, 0.3))


## 자이언트 제트: 꺼짐 = 빔 자리 점선 테두리(어디에 켜질지) / 예고 = 켜지기 JET_WARN_F 전부터 뿌리가 밝아지고 커짐 /
## 켜짐 = 붉은-보라 기둥(옅은 면 + 밝은 심 + 깜빡이는 지그재그 번개). 판정 = 직사각형 전체.
func _draw_giant() -> void:
	var f := roundi(_t * 60.0)
	var k := jet_age(f)
	var w := jet_half_w()
	var st := jet_strong()
	var hy := hyper and st  # T161h 150 장식: 초강화 테마(검은 기둥 + 주황 가장자리), 동작은 초거대 그대로
	var cg: Color = (C_JET_BLACK if hy else C_GIANT_S) if st else C_GIANT
	var cgh: Color = (C_JET_HOT_C if hy else C_GIANT_HOT_S) if st else C_GIANT_HOT
	var csu: Color = BodyClass.COLLAPSE_ACC if hy else C_SUPER
	var a0 := body_radius
	var a1 := beam_end()
	var d := Vector2.from_angle(deg_to_rad(jet_dir_deg))
	var n := d.orthogonal()
	var on := k < BodyClass.GIANT_ON_F
	if on:
		var flick := 0.85 + 0.15 * sin(f * 1.9)
		draw_colored_polygon(_beam_poly(a0, a1, w, w), Color(cg, (0.55 if hy else 0.3) * flick))
		draw_colored_polygon(_beam_poly(a0, a1, w * 0.45, w * 0.3), Color(cg, (0.7 if hy else 0.45) * flick))
		draw_line(d * a0, d * a1, Color(cgh, 0.9), 3.0, true)
		for e: float in [-1.0, 1.0]:
			draw_line(d * a0 + n * w * e, d * a1 + n * w * e, Color(csu if hy else cg, 0.85), 2.0, true)
		var step := f / 4
		var pts := PackedVector2Array()
		for i in 9:
			var zig := (w * 0.6) * (1.0 if (i + step) % 2 == 0 else -1.0)
			pts.append(d * lerpf(a0, a1, i / 8.0) + n * zig * (0.4 + 0.6 * absf(sin(i * 1.7 + step))))
		if hy:  # 주황 외곽선 + 검은 심 번개(검은 요정과 같은 결)
			draw_polyline(pts, Color(csu, 0.85), 4.0, true)
			draw_polyline(pts, Color(cg, 0.95), 1.5, true)
		else:
			draw_polyline(pts, Color(cgh, 0.75), 1.5, true)
		draw_circle(d * a0, 12.0, Color(cgh, 0.7))
		if st:  # T145a 초거대: 바깥 진홍 겹(기둥 두 겹) + 굵은 테두리
			draw_colored_polygon(_beam_poly(a0, a1, w, w), Color(csu, (0.08 if hy else 0.18) * flick))
			for e: float in [-1.0, 1.0]:
				draw_line(d * a0 + n * w * e, d * a1 + n * w * e, Color(csu, 0.95), 3.0, true)
				draw_line(d * a0 + n * w * 0.55 * e, d * a1 + n * w * 0.55 * e, Color(csu if hy else cg, 0.6), 1.5, true)
			draw_circle(d * a0, 18.0, Color(csu, 0.35))
		return
	# 꺼짐: 점선 테두리(켜질 자리).
	var dash := 12.0
	var a := a0
	while a < a1:
		var b := minf(a + dash, a1)
		for e: float in [-1.0, 1.0]:
			draw_line(d * a + n * w * e, d * b + n * w * e, Color(csu if st else cg, 0.5 if st else 0.4), 1.5, true)
		a += dash * 2.0
	draw_line(d * a1 + n * w, d * a1 - n * w, Color(csu if st else cg, 0.5 if st else 0.4), 1.5, true)
	var warn_f := BodyClass.SUPER_JET_WARN_F if st else BodyClass.JET_WARN_F  # T145a 초거대 = 짧은 예고
	var warn_k := BodyClass.JET_PERIOD_F - warn_f
	if k >= warn_k:
		var u := float(k - warn_k) / warn_f  # 0 → 1
		draw_circle(d * a0, 4.0 + 10.0 * u, Color(csu if hy else cg, 0.25 + 0.35 * u))
		draw_circle(d * a0, 2.0 + 5.0 * u, Color(cgh, 0.4 + 0.5 * u))
		if u > 0.05:  # 길이 0인 다각형은 그리지 않는다
			draw_colored_polygon(_beam_poly(a0, a0 + (a1 - a0) * u, w, w), Color(cg, (0.2 + 0.2 * u) if hy else (0.06 + 0.06 * u)))


## TGF: 영역 테두리(옅은 흰 링) / 예고 = 섬광 JET_WARN_F 전부터 영역 바깥 링이 위에서 시계로 하얗게 차오름 /
## 섬광 = 영역 전체가 하얗게 번쩍(면 + 굵은 링). 판정 = 원 전체.
func _draw_tgf(zr: float) -> void:
	var f := roundi(_t * 60.0)
	var k := jet_age(f)
	var ct: Color = C_TGF_S if jet_strong() else C_TGF
	draw_arc(Vector2.ZERO, zr, 0.0, TAU, 96, Color(ct, 0.35), 1.5, true)
	draw_arc(Vector2.ZERO, body_radius + 6.0, 0.0, TAU, 64, Color(ct, 0.18), 1.5, true)
	if jet_strong():  # T145a 강화 TGF: 영역 링 두 겹(안쪽 끊긴 고리가 천천히 돎)
		for i in 12:
			var b := i * TAU / 12.0 + _t * 0.4
			draw_arc(Vector2.ZERO, zr - 9.0, b, b + 0.32, 8, Color(ct, 0.3), 2.0, true)
	if k < BodyClass.TGF_FLASH_F:
		var u := 1.0 - float(k) / BodyClass.TGF_FLASH_F
		draw_circle(Vector2.ZERO, zr, Color(ct, 0.12 + 0.2 * u))
		draw_arc(Vector2.ZERO, zr, 0.0, TAU, 96, Color(ct, 0.95), 4.0, true)
		draw_arc(Vector2.ZERO, zr - 6.0, 0.0, TAU, 96, Color(ct, 0.4 * u), 10.0, true)
		return
	var warn_k := BodyClass.JET_PERIOD_F - BodyClass.JET_WARN_F
	if k >= warn_k:
		var u := float(k - warn_k) / BodyClass.JET_WARN_F
		var a0 := -PI / 2.0
		draw_arc(Vector2.ZERO, zr, a0, a0 + TAU * u, 96, Color(ct, 0.45 + 0.5 * u), 3.0, true)
		draw_arc(Vector2.ZERO, zr - 4.0, a0, a0 + TAU * u, 96, Color(ct, 0.1 + 0.15 * u), 8.0, true)


## 마그네타: 좁은 영역 = 옅은 흰-보라 원판 + 실선 링 + 몸체를 촘촘히 감는 흰 자기력선 호 세 겹(spin 방향으로 빠르게 흐름, 화살촉) /
## 예고 = 터지기 SGR_WARN_F 전부터 몸체 둘레가 흰-자홍으로 부풀어 오름 / 링 = 흰-자홍 반투명 원 두세 겹(판정 = 가운데 선 ± SGR_HALF_W).
func _draw_magnetar(zr: float) -> void:
	var rb := body_radius
	var s := float(spin)
	var cm: Color = (BodyClass.COLLAPSE_ACC if hyper else C_MGR_S) if f_strong() else C_MGR  # T161b 붕괴 마그네타: 주황
	var span := zr - rb
	var specs := []
	for ring in 3:
		specs.append([rb + span * (0.25 + 0.3 * ring), 6 + 2 * ring, 0.5 - 0.08 * ring, ring * 0.4, 2.6 - 0.6 * ring, cm,
			10, 1.8, 0.8 - 0.15 * ring, 0.9 - 0.15 * ring, 5.0, 2.0, 3.5])
	if not Engine.is_editor_hint() and is_inside_tree():
		# 원판·회전 호 = 부모 뒤 자식(2026-12-20 성능), 부모는 그 위의 예고·링만
		if _mgr_disc == null:
			_mgr_disc = ZoneDisc.new()
			_mgr_disc.name = "_MgrDisc"
			_mgr_disc.show_behind_parent = true
			add_child(_mgr_disc, false, Node.INTERNAL_MODE_FRONT)
		var key := [zr, cm]
		if key != _mgr_disc.key:
			_mgr_disc.key = key
			_mgr_disc.r = zr
			_mgr_disc.col = cm
			_mgr_disc.queue_redraw()
		_mgr_disc.visible = true
		_rings_update(specs, s, true)
		_draw_magnetar_front(self)
		return
	draw_circle(Vector2.ZERO, zr, Color(cm, 0.05))
	draw_arc(Vector2.ZERO, zr, 0.0, TAU, 96, Color(cm, 0.5), 2.0, true)
	for ring in 3:
		var r := rb + span * (0.25 + 0.3 * ring)
		var n := 6 + 2 * ring
		var speed := 2.6 - 0.6 * ring  # rad/s(그림만): 안쪽이 빠르다 = "센" 자기장
		var arc_len := 0.5 - 0.08 * ring
		for i in n:
			var a0 := i * TAU / n + s * _t * speed + ring * 0.4
			var a1 := a0 + arc_len
			draw_arc(Vector2.ZERO, r, a0, a1, 10, Color(cm, 0.8 - 0.15 * ring), 1.8, true)
			var tip_a := a1 if s > 0 else a0
			var tip := Vector2.RIGHT.rotated(tip_a) * r
			var fwd := Vector2.RIGHT.rotated(tip_a + s * PI / 2.0)
			var side := Vector2.RIGHT.rotated(tip_a)
			draw_colored_polygon(PackedVector2Array([tip + fwd * 5.0, tip - fwd * 2.0 + side * 3.5, tip - fwd * 2.0 - side * 3.5]),
				Color(cm, 0.9 - 0.15 * ring))
	_draw_magnetar_front(self)


## 마그네타 예고·거대 플레어·SGR 링(ci = 그릴 캔버스: 자기 자신 또는 앞 자식).
func _draw_magnetar_front(ci: CanvasItem) -> void:
	var f := roundi(_t * 60.0)
	var k := sgr_age(f)
	var rb := body_radius
	var csg: Color = (C_SGR_C if hyper else C_SGR_S) if f_strong() else C_SGR  # T161b 붕괴 마그네타: 짙은 주황
	_draw_sgr_countdown(f, k, csg, ci)
	var warn_k := BodyClass.SGR_PERIOD_F - BodyClass.SGR_WARN_F
	if k >= warn_k:
		var u := float(k - warn_k) / BodyClass.SGR_WARN_F  # 0 → 1
		ci.draw_circle(Vector2.ZERO, rb + 4.0 + 10.0 * u, Color(csg, 0.12 + 0.3 * u))
		ci.draw_circle(Vector2.ZERO, rb + 2.0 + 4.0 * u, Color(C_SGR_HOT, 0.1 + 0.35 * u))
		ci.draw_arc(Vector2.ZERO, rb + 4.0 + 10.0 * u, 0.0, TAU, 64, Color(C_SGR_HOT, 0.5 + 0.45 * u), 2.0 + 1.5 * u, true)
	if f_strong():  # T145b 거대 플레어: 거대 링이 닿는 끝(옅은 흰 점선) + 예고(몸체가 부풀고 번쩍임) + 거대 링
		_draw_flare(f, k, rb, ci)
		if flare_cycle(f):
			return
	var r := sgr_radius(k)
	if r < gravity_radius:
		var fade := 1.0 - (r - rb) / (gravity_radius - rb)  # 1 → 0
		if k < 8:
			ci.draw_circle(Vector2.ZERO, rb + 12.0, Color(C_SGR_HOT, 0.45 * (1.0 - k / 8.0)))
		var w := BodyClass.SGR_HALF_W
		ci.draw_arc(Vector2.ZERO, r, 0.0, TAU, 72, Color(csg, 0.18 + 0.12 * fade), w * 2.0, true)
		ci.draw_arc(Vector2.ZERO, r, 0.0, TAU, 72, Color(csg, 0.35 + 0.3 * fade), w, true)
		ci.draw_arc(Vector2.ZERO, r, 0.0, TAU, 72, Color(C_SGR_HOT, 0.6 + 0.35 * fade), 2.5, true)


## 다음 폭풍까지 남은 때(2026-12-30 사람, 펄서 고리와 같은 뜻): 자기장 테두리 바로 바깥 고리가 터진 순간부터 차올라 다 차면 터진다.
## 평소 연보라(폭풍 색이면 고리가 위험해 보임), 터지기 SGR_WARN_F 전부터 폭풍 색. 다음 차례가 거대 링이면 거대 링 색으로 더 굵게. 그림만.
func _draw_sgr_countdown(f: int, k: int, csg: Color, ci: CanvasItem) -> void:
	var big := flare_cycle(f + BodyClass.SGR_PERIOD_F - k)
	var c: Color = (BodyClass.COLLAPSE_ACC if hyper else C_FLARE) if big else (C_JET_HOT_C if hyper else C_SGR_COUNT)
	if k >= BodyClass.SGR_PERIOD_F - BodyClass.SGR_WARN_F and not big:
		c = csg.lightened(0.25)
	var w := SGR_COUNT_W * (1.6 if big else 1.0)
	var r := body_radius + BodyClass.MGR_MARGIN + SGR_COUNT_GAP
	ci.draw_arc(Vector2.ZERO, r, 0.0, TAU, 72, Color(c, 0.16), w, true)
	if k > 0:
		ci.draw_arc(Vector2.ZERO, r, -PI / 2.0, -PI / 2.0 + TAU * k / BodyClass.SGR_PERIOD_F, 72, Color(c, 0.85), w, true)


## 거대 플레어 마그네타(T145b) 그림: 거대 링 끝 점선, 다음 차례가 거대 링이면 FLARE_WARN_F 프레임 전부터 부푸는 몸체 + 번쩍임,
## 거대 링 차례면 흰 굵은 링(반폭 FLARE_HALF_W). 프레임은 sim_time에서(그림만).
func _draw_flare(f: int, k: int, rb: float, ci: CanvasItem) -> void:
	var cfl: Color = BodyClass.COLLAPSE_ACC if hyper else C_FLARE  # T161b 붕괴 마그네타: 주황 거대 링
	var reach := gravity_radius * BodyClass.FLARE_REACH
	var dash := PackedVector2Array()  # 점선 48개를 한 번에(렉 2026-12-28)
	for i in 48:
		var a0 := i * TAU / 48.0
		dash.append(Vector2.from_angle(a0) * reach)
		dash.append(Vector2.from_angle(a0 + TAU / 96.0) * reach)
	ci.draw_multiline(dash, Color(cfl, 0.28), 1.5, true)
	var wf := flare_warn_f()
	var warn_k := BodyClass.SGR_PERIOD_F - wf
	if k >= warn_k and flare_cycle(f + BodyClass.SGR_PERIOD_F - k):
		var u := float(k - warn_k) / wf  # 0 → 1
		var blink := 0.5 + 0.5 * sin(u * 30.0)
		ci.draw_circle(Vector2.ZERO, rb + 6.0 + 18.0 * u, Color(C_SGR_C if hyper else C_SGR_S, 0.1 + 0.25 * u))
		ci.draw_circle(Vector2.ZERO, rb + 3.0 + 8.0 * u, Color(cfl, (0.15 + 0.4 * u) * (0.6 + 0.4 * blink)))
		ci.draw_arc(Vector2.ZERO, rb + 6.0 + 18.0 * u, 0.0, TAU, 64, Color(cfl, 0.5 + 0.45 * u), 2.5 + 2.5 * u, true)
	if not flare_cycle(f):
		return
	var r := flare_radius(k)
	if r >= reach:
		return
	var fade := 1.0 - (r - rb) / (reach - rb)
	if k < 8:
		ci.draw_circle(Vector2.ZERO, rb + 20.0, Color(cfl, 0.6 * (1.0 - k / 8.0)))
	var w := BodyClass.FLARE_HALF_W
	ci.draw_arc(Vector2.ZERO, r, 0.0, TAU, 80, Color(C_SGR_C if hyper else C_SGR_S, 0.2 + 0.15 * fade), w * 2.0, true)
	ci.draw_arc(Vector2.ZERO, r, 0.0, TAU, 80, Color(cfl, 0.35 + 0.35 * fade), w, true)
	ci.draw_arc(Vector2.ZERO, r, 0.0, TAU, 80, Color(cfl, 0.7 + 0.3 * fade), 4.0, true)


## 전파 돌풍: 예고(터지기 FRB_WARN_F 프레임 전부터 몸체 둘레 호가 위에서 시계로 한 바퀴 차오르며 밝아짐) +
## 파면(반경 frb_front 링, 영향권에 가까울수록 옅어짐) + 뒤따르는 옅은 잔물결 링 둘. 프레임은 sim_time에서 계산(그림만).
func _draw_frb(zr: float) -> void:
	var f := roundi(_t * 60.0)
	var k := posmod(f + _frb_shift(), BodyClass.FRB_PERIOD_F)
	var rb := body_radius
	var reps := frb_reps()
	var c0: Color = C_FRB_STRONG if reps > 1 else C_FRB
	var c1: Color = C_FRB_REP_STRONG if reps > 1 else C_FRB_REP
	var wline := 3.5 if reps > 1 else 2.5
	# 늘 보이는 몸체 둘레 얇은 링(어떤 행성인지 알려 줌).
	draw_arc(Vector2.ZERO, rb + 7.0, 0.0, TAU, 64, Color(c0, 0.35 if reps > 1 else 0.22), 2.0, true)
	var warn_k := BodyClass.FRB_PERIOD_F - BodyClass.FRB_WARN_F
	if k >= warn_k:
		var u := float(k - warn_k) / BodyClass.FRB_WARN_F  # 0 → 1
		var a0 := -PI / 2.0
		draw_arc(Vector2.ZERO, rb + 7.0, a0, a0 + TAU * u, 64, Color(c0, 0.5 + 0.45 * u), 4.0, true)
		draw_arc(Vector2.ZERO, rb + 7.0, a0, a0 + TAU * u, 64, Color(c0, 0.12 + 0.18 * u), 12.0, true)
	if reps > 1:  # T141b 반복 FRB: 몸체 둘레 링을 겹 수만큼(늘 보임) — 원본 옆에서 "겹으로 터진다"를 알아보게
		for i in range(1, reps):
			draw_arc(Vector2.ZERO, rb + 7.0 + 5.0 * i, 0.0, TAU, 64, Color(c1, 0.45 - 0.08 * i), 2.0, true)
	for i in reps:
		_draw_frb_wave(posmod(k - i * BodyClass.FRB_REPEAT_GAP, BodyClass.FRB_PERIOD_F), zr, c0 if i == 0 else c1, wline)


## 파면 하나(나이 k): 링 + 뒤따르는 잔물결 둘, 영향권에 가까울수록 옅어짐. 터진 직후 몸체 번쩍임.
func _draw_frb_wave(k: int, zr: float, c: Color, wline := 2.5) -> void:
	var rb := body_radius
	var r := rb + k * BodyClass.FRB_STEP
	if r < zr:
		var fade := 1.0 - (r - rb) / (zr - rb)  # 1 → 0
		if k < 8:
			draw_circle(Vector2.ZERO, rb + 10.0, Color(c, 0.25 * (1.0 - k / 8.0)))
		draw_arc(Vector2.ZERO, r, 0.0, TAU, 96, Color(c, 0.16 * fade + 0.1), 10.0, true)
		draw_arc(Vector2.ZERO, r, 0.0, TAU, 96, Color(c, 0.4 * fade + 0.55), wline, true)
		for j in 2:
			var rr := r - 14.0 * (j + 1)
			if rr > rb + 4.0:
				draw_arc(Vector2.ZERO, rr, 0.0, TAU, 96, Color(c, (0.22 - 0.08 * j) * fade), 1.5, true)


## 바람 고리: 옅은 연노랑 고리 면 + 안·밖 경계 + spin 방향으로 도는 구름 줄무늬 호(세 겹, 안쪽이 빠름) + 화살촉.
func _draw_wind(zr: float) -> void:
	var r0 := fan_inner()
	# 고리 면 = 두 반원 다각형(굵은 draw_arc 한 바퀴는 시작·끝이 겹쳐 가로 이음선이 보였다).
	for half in 2:
		var poly := PackedVector2Array()
		for i in 33:
			poly.append(Vector2.from_angle(PI * (half + i / 32.0)) * zr)
		for i in 33:
			poly.append(Vector2.from_angle(PI * (half + 1.0 - i / 32.0)) * r0)
		draw_colored_polygon(poly, Color(C_WIND, 0.06))
	draw_arc(Vector2.ZERO, zr, 0.0, TAU, 96, Color(C_WIND, 0.5), 2.0, true)
	draw_arc(Vector2.ZERO, r0, 0.0, TAU, 64, Color(C_WIND, 0.3), 1.5, true)
	var s := float(spin)
	var span := zr - r0
	for band in 3:
		var r := r0 + span * (0.22 + 0.28 * band)
		var n := 4 + band
		var speed := 0.9 - 0.2 * band  # rad/s(그림만): 안쪽이 빠르게 돈다
		var arc_len := 0.7 - 0.1 * band
		for i in n:
			var a0 := i * TAU / n + s * _t * speed + band * 0.5
			var a1 := a0 + arc_len
			# 구름 줄: 굵고 옅은 호 위에 가는 밝은 호(뭉게뭉게 보이게).
			draw_arc(Vector2.ZERO, r, a0, a1, 16, Color(C_WIND, 0.16), 9.0, true)
			draw_arc(Vector2.ZERO, r, a0 + 0.05, a1 - 0.05, 16, Color(C_WIND, 0.6), 2.0, true)
			var tip_a := a1 if s > 0 else a0
			var tip := Vector2.RIGHT.rotated(tip_a) * r
			var fwd := Vector2.RIGHT.rotated(tip_a + s * PI / 2.0)
			var side := Vector2.RIGHT.rotated(tip_a)
			draw_colored_polygon(PackedVector2Array([tip + fwd * 7.0, tip - fwd * 2.0 + side * 5.0, tip - fwd * 2.0 - side * 5.0]),
				Color(C_WIND, 0.9))


## 서리 영역: 옅은 원판 + 실선 링 + 영역 안을 천천히 도는 얼음 결정(4각 별).
func _draw_frost(zr: float) -> void:
	var st := strong_active()
	var cf := C_LN2 if st else C_FROST
	draw_circle(Vector2.ZERO, zr, Color(cf, 0.11 if st else 0.07))
	draw_arc(Vector2.ZERO, zr, 0.0, TAU, 96, Color(cf, 0.7 if st else 0.55), 2.5 if st else 2.0, true)
	draw_arc(Vector2.ZERO, zr - 5.0, 0.0, TAU, 96, Color(cf, 0.18), 1.0, true)
	if st:
		_draw_strong_mark(zr, cf)
	var span := zr - body_radius
	for i in CRYSTALS:
		var a := i * TAU / CRYSTALS + _t * 0.18
		var r := body_radius + span * (0.45 + 0.3 * sin(_t * 0.9 + i * 1.7))
		var c := Vector2.RIGHT.rotated(a) * r
		var s := 4.5 + 1.5 * sin(_t * 1.3 + i)
		var rot := _t * 0.8 + i
		var pts := PackedVector2Array()
		for k in 8:
			var rr := s if k % 2 == 0 else s * 0.35
			pts.append(c + Vector2.RIGHT.rotated(rot + k * TAU / 8.0) * rr)
		draw_colored_polygon(pts, Color(1, 1, 1, 0.85))


## 열 영역: 옅은 주황 원판 + 맥동하는 링 + 도는 열기 호 + 표면에서 밖으로 올라가며 식는 불씨.
func _draw_heat(zr: float) -> void:
	var st := strong_active()
	var ch := C_LAVA if st else C_HEAT
	draw_circle(Vector2.ZERO, zr, Color(ch, 0.1 if st else 0.07))
	# 일렁임: 둥근 링(밝기 맥동) + 안쪽에서 도는 짧은 호들. 링 자체는 둥글게 둬서 판정 경계가 흔들려 보이지 않게 한다.
	# 용암(T136a)은 링이 굵고 맥동·불씨가 두 배 빠르다(열 오름 × 2가 보이게).
	var sp := 2.0 if st else 1.0
	draw_arc(Vector2.ZERO, zr, 0.0, TAU, 96, Color(ch, 0.5 + 0.15 * sin(_t * 4.0 * sp)), 2.5 if st else 2.0, true)
	if st:
		_draw_strong_mark(zr, ch)
	for i in 12:
		var a0 := i * TAU / 12.0 + _t * 0.5 * sp
		var rr := zr - 6.0 - 3.0 * sin(_t * 3.0 + i * 1.3)
		draw_arc(Vector2.ZERO, rr, a0, a0 + 0.28, 8, Color(C_EMBER_HOT, 0.4), 1.5, true)
	var span := zr - body_radius
	for i in EMBERS:
		var u := fposmod(_t * 0.45 * sp + i * 0.37, 1.0)
		var a := i * TAU / EMBERS + 0.35 * sin(_t * 0.7 + i)
		var c := Vector2.RIGHT.rotated(a) * (body_radius + span * u * 0.95)
		var col := C_EMBER_HOT.lerp(C_EMBER_COOL, u)
		col.a = 0.9 * (1.0 - u)
		draw_circle(c, 1.5 + 3.0 * (1.0 - u), col)


## 강화판 표시(T136a): 판정 링 바깥 6px에 끊긴 바깥 링(점선 호 16개) — "같은 기믹, 더 셈"을 원본 옆에서 알아보게.
func _draw_strong_mark(zr: float, c: Color) -> void:
	for i in 16:
		var a0 := i * TAU / 16.0
		draw_arc(Vector2.ZERO, zr + 6.0, a0, a0 + TAU / 32.0, 6, Color(c, 0.6), 2.0, true)


## 자기장 영역: 옅은 원판 + 링 + spin 방향으로 도는 자기력선 호(화살촉) 두 겹. 도는 방향 = 우주선이 꺾이는 방향.
func _draw_mag(zr: float) -> void:
	if f_strong():
		_draw_magtail(zr)
	else:
		_tail_hide()
	var cmg: Color = C_MAG_S if f_strong() else C_MAG
	draw_circle(Vector2.ZERO, zr, Color(cmg, 0.06))
	draw_arc(Vector2.ZERO, zr, 0.0, TAU, 96, Color(cmg, 0.55), 2.0, true)
	var s := float(spin)
	var span := zr - body_radius
	if _mag_rings_update(zr, cmg, s, span):
		return  # 호·화살촉은 회전하는 자식 MagRing이 그림(2026-12-20 성능)
	for ring in 2:
		var r := body_radius + span * (0.42 if ring == 0 else 0.78)
		var n := 5 if ring == 0 else 7
		var speed := 0.9 if ring == 0 else 0.6
		var arc_len := 0.55 if ring == 0 else 0.42
		for i in n:
			var a0 := i * TAU / n + s * _t * speed + ring * 0.3
			var a1 := a0 + arc_len
			draw_arc(Vector2.ZERO, r, a0, a1, 12, Color(cmg, 0.75), 2.0, true)
			# 화살촉: 호의 앞쪽 끝(spin 방향)에.
			var tip_a := a1 if s > 0 else a0
			var tip := Vector2.RIGHT.rotated(tip_a) * r
			var fwd := Vector2.RIGHT.rotated(tip_a + s * PI / 2.0)
			var side := Vector2.RIGHT.rotated(tip_a)
			draw_colored_polygon(PackedVector2Array([tip + fwd * 6.0, tip - fwd * 2.0 + side * 4.5, tip - fwd * 2.0 - side * 4.5]),
				Color(cmg, 0.9))


## 자기장 회전 호(2026-12-20 성능): 매 프레임 호·화살촉 수십 개를 다시 그리던 것을, 무늬(_t = 0 모양)를 자식 노드에
## 한 번 그려 두고 rotation = spin·_t·speed로 돌린다 — 원래 각 a0 + spin·_t·speed와 같은 그림. 무늬 값이 바뀔 때만 다시 그림.
## 내부 자식(INTERNAL_MODE_FRONT)이라 get_children()에 안 나오고 몸체 Sprite보다 먼저(아래) 그려진다. 에디터에선 만들지 않고 직접 그림.
class MagRing extends Node2D:
	var r := 0.0
	var n := 0
	var arc_len := 0.0
	var phase := 0.0
	var s := 1.0
	var col := Color.WHITE
	var seg := 12
	var width := 2.0
	var a_line := 0.75
	var a_arrow := 0.9
	var af := 6.0  # 화살촉 앞 길이
	var ab := 2.0  # 화살촉 뒤 길이
	var aw := 4.5  # 화살촉 반폭
	var key := []

	func _draw() -> void:
		for i in n:
			var a0 := i * TAU / n + phase
			var a1 := a0 + arc_len
			draw_arc(Vector2.ZERO, r, a0, a1, seg, Color(col, a_line), width, true)
			# 화살촉: 호의 앞쪽 끝(spin 방향)에.
			var tip_a := a1 if s > 0 else a0
			var tip := Vector2.RIGHT.rotated(tip_a) * r
			var fwd := Vector2.RIGHT.rotated(tip_a + s * PI / 2.0)
			var side := Vector2.RIGHT.rotated(tip_a)
			draw_colored_polygon(PackedVector2Array([tip + fwd * af, tip - fwd * ab + side * aw, tip - fwd * ab - side * aw]),
				Color(col, a_arrow))


## 마그네타 영역 원판 + 테두리(회전 호보다 아래).
class ZoneDisc extends Node2D:
	var r := 0.0
	var col := Color.WHITE
	var key := []

	func _draw() -> void:
		draw_circle(Vector2.ZERO, r, Color(col, 0.05))
		draw_arc(Vector2.ZERO, r, 0.0, TAU, 96, Color(col, 0.5), 2.0, true)


var _mag_rings: Array[MagRing] = []


## 회전 호 노드를 맞춘다. specs = 링마다 [r, n, arc_len, phase, speed, col, seg, width, a_line, a_arrow, af, ab, aw].
## 만들 수 없으면(에디터·트리 밖) false → 원래대로 직접 그림.
func _rings_update(specs: Array, s: float, behind := false) -> bool:
	if Engine.is_editor_hint() or not is_inside_tree():
		return false
	while _mag_rings.size() < specs.size():
		var m := MagRing.new()
		m.name = "_MagRing%d" % _mag_rings.size()
		m.show_behind_parent = behind
		add_child(m, false, Node.INTERNAL_MODE_FRONT)
		_mag_rings.append(m)
	for i in specs.size():
		var sp: Array = specs[i]
		var m := _mag_rings[i]
		var key := sp.duplicate()
		key.append(s)
		if key != m.key:
			m.key = key
			m.r = sp[0]
			m.n = sp[1]
			m.arc_len = sp[2]
			m.phase = sp[3]
			m.col = sp[5]
			m.seg = sp[6]
			m.width = sp[7]
			m.a_line = sp[8]
			m.a_arrow = sp[9]
			m.af = sp[10]
			m.ab = sp[11]
			m.aw = sp[12]
			m.s = s
			m.queue_redraw()
		m.rotation = s * _t * float(sp[4])
		m.visible = true
	return true


## 자기장: 링 둘.
func _mag_rings_update(zr: float, col: Color, s: float, span: float) -> bool:
	var specs := []
	for ring in 2:
		specs.append([body_radius + span * (0.42 if ring == 0 else 0.78), 5 if ring == 0 else 7, 0.55 if ring == 0 else 0.42,
			ring * 0.3, 0.9 if ring == 0 else 0.6, col, 12, 2.0, 0.75, 0.9, 6.0, 2.0, 4.5])
	return _rings_update(specs, s)


## 마그네타: 원판·테두리(_mgr_disc)와 회전 호를 부모 뒤(show_behind_parent)에 두고, 부모는 예고·거대 플레어·SGR 링만 그린다
## → 원래 순서(원판 → 테두리 → 호 → 예고·링 → 몸체) 그대로.
var _mgr_disc: ZoneDisc = null


func _mag_rings_hide() -> void:
	for m in _mag_rings:
		m.visible = false
	if _mgr_disc:
		_mgr_disc.visible = false
	_tail_hide()


## 자기꼬리(T145b): 물방울 꼬리 면(오로라 초록) + 테두리 + 꼬리 따라 흘러가는 오로라 가닥 + 원 바깥 끊긴 링 + 자기력선 한 겹 더.
## 경계는 in_tail과 같은 식(가늘어지는 캡슐의 바깥 윤곽 근사: 원 R과 끝 원 MAGTAIL_END의 공통 접선).
func _draw_magtail(zr: float) -> void:
	var d := Vector2.from_angle(deg_to_rad(tail_dir_deg))
	var nrm := Vector2(-d.y, d.x)
	var ls := zr + BodyClass.MAGTAIL_LEN - BodyClass.MAGTAIL_END
	var r3 := body_radius + (zr - body_radius) * 0.6
	if not Engine.is_editor_hint() and is_inside_tree():
		# 2026-12-22 성능(Stage 130 자기꼬리 넷): 꼬리 면·테두리는 한 번만, 끊긴 링·자기력선은 무늬를 한 번 그려 돌리고,
		# 가닥만 매 프레임. 넷 다 부모 뒤(show_behind_parent) 자식이라 원래 순서(면 → 가닥 → 링 → 자기력선 → 원판) 그대로.
		if _tail_nodes.is_empty():
			for i in 4:
				var nd: Node2D = TailShape.new() if i == 0 else (TailStrands.new() if i == 1 else DashRing.new())
				nd.name = "_Tail%d" % i
				nd.show_behind_parent = true
				add_child(nd, false, Node.INTERNAL_MODE_FRONT)
				_tail_nodes.append(nd)
		var shape: TailShape = _tail_nodes[0]
		var key := [d, zr]
		if key != shape.key:
			shape.key = key
			shape.poly = _tail_poly(d, nrm, ls, zr)
			shape.queue_redraw()
		var st: TailStrands = _tail_nodes[1]
		st.d = d
		st.nrm = nrm
		st.ls = ls
		st.zr = zr
		st.t = _t
		st.queue_redraw()
		var specs := [[zr + 8.0, 24, TAU / 48.0, 0.0, 6, Color(C_AURORA, 0.6), 2.0, float(spin) * _t * 0.3],
			[r3, 9, 0.35, 0.15, 10, Color(C_MAG_S, 0.6), 1.5, float(spin) * _t * 0.9 * BodyClass.MAGTAIL_TURN]]
		for k in 2:
			var sp: Array = specs[k]
			var dr: DashRing = _tail_nodes[2 + k]
			var dk := sp.slice(0, 7)
			if dk != dr.key:
				dr.key = dk
				dr.r = sp[0]
				dr.n = sp[1]
				dr.arc_len = sp[2]
				dr.phase = sp[3]
				dr.seg = sp[4]
				dr.col = sp[5]
				dr.width = sp[6]
				dr.queue_redraw()
			dr.rotation = sp[7]
		for nd in _tail_nodes:
			nd.visible = true
		return
	var poly := _tail_poly(d, nrm, ls, zr)
	draw_colored_polygon(poly, Color(C_AURORA, 0.07))
	draw_polyline(poly, Color(C_AURORA, 0.5), 2.0, true)
	_tail_strands_draw(self, d, nrm, ls, zr, _t)
	for i in 24:  # 바깥 끊긴 링
		var a0 := i * TAU / 24.0 + float(spin) * _t * 0.3
		draw_arc(Vector2.ZERO, zr + 8.0, a0, a0 + TAU / 48.0, 6, Color(C_AURORA, 0.6), 2.0, true)
	for i in 9:  # 자기력선 한 겹 더(1.25배 빠르게)
		var a0 := i * TAU / 9.0 + float(spin) * _t * 0.9 * BodyClass.MAGTAIL_TURN + 0.15
		draw_arc(Vector2.ZERO, r3, a0, a0 + 0.35, 10, Color(C_MAG_S, 0.6), 1.5, true)


## 꼬리 물방울 윤곽(뿌리 원 R → 끝 원 MAGTAIL_END).
static func _tail_poly(d: Vector2, nrm: Vector2, ls: float, zr: float) -> PackedVector2Array:
	var poly := PackedVector2Array()
	for i in 33:  # 한쪽 옆선(뿌리 → 끝)
		var t := float(i) / 32.0
		poly.append(d * (t * ls) + nrm * lerpf(zr, BodyClass.MAGTAIL_END, t))
	for i in 17:  # 끝 반원
		poly.append(d * ls + Vector2.from_angle(d.angle() + PI / 2.0 - PI * i / 16.0) * BodyClass.MAGTAIL_END)
	for i in 33:
		var t := 1.0 - float(i) / 32.0
		poly.append(d * (t * ls) - nrm * lerpf(zr, BodyClass.MAGTAIL_END, t))
	return poly


## 오로라 가닥: 뿌리에서 끝으로 흘러감(spin 무관, 꼬리 방향).
static func _tail_strands_draw(ci: CanvasItem, d: Vector2, nrm: Vector2, ls: float, zr: float, tt: float) -> void:
	for j in 5:
		var off := (float(j) / 4.0 - 0.5) * 1.4
		var u0 := fposmod(tt * 0.35 + j * 0.21, 1.0)
		var pts := PackedVector2Array()
		for i in 9:
			var t := clampf(u0 * 0.7 + i * 0.04, 0.0, 1.0)
			var wv := sin(tt * 2.0 + j * 1.7 + i * 0.8) * 0.15
			pts.append(d * (t * ls) + nrm * (lerpf(zr, BodyClass.MAGTAIL_END, t) * (off * 0.5 + wv)))
		ci.draw_polyline(pts, Color(C_AURORA, 0.55), 2.0, true)


var _tail_nodes: Array[Node2D] = []


func _tail_hide() -> void:
	for nd in _tail_nodes:
		nd.visible = false


class TailShape extends Node2D:
	var poly := PackedVector2Array()
	var key := []

	func _draw() -> void:
		draw_colored_polygon(poly, Color(C_AURORA, 0.07))
		draw_polyline(poly, Color(C_AURORA, 0.5), 2.0, true)


class TailStrands extends Node2D:
	var d := Vector2.RIGHT
	var nrm := Vector2.DOWN
	var ls := 0.0
	var zr := 0.0
	var t := 0.0

	func _draw() -> void:
		get_parent()._tail_strands_draw(self, d, nrm, ls, zr, t)


## 끊긴 호 n개(화살촉 없음): 무늬를 한 번 그리고 rotation으로 돌린다.
class DashRing extends Node2D:
	var r := 0.0
	var n := 0
	var arc_len := 0.0
	var phase := 0.0
	var seg := 6
	var col := Color.WHITE
	var width := 2.0
	var key := []

	func _draw() -> void:
		for i in n:
			var a0 := i * TAU / n + phase
			draw_arc(Vector2.ZERO, r, a0, a0 + arc_len, seg, col, width, true)


## 붉은 요정 영역: 옅은 붉은 부채꼴 + 가장자리 선 + 행성에서 아래로 갈라져 내려오는 깜빡이는 번개 + 위쪽 희미한 헤일로.
## 번개 모양은 sim_time을 0.1초 칸으로 나눈 값으로 정한다(결정적, 판정과 무관).
func _draw_sprite(zr: float) -> void:
	var c := deg_to_rad(fan_dir_deg)
	var half := deg_to_rad(sprite_half_deg())
	var r0 := fan_inner()
	var giant := f_strong()  # T145b 거대 요정: 진홍 + 번개 가닥 두 배 + 바깥 테두리 두 겹
	var black := black_sprite()  # T161g 검은 요정: 검은 부채꼴 면 + 주황 ACC 경계, 번개 = 주황 외곽선 + 검은 심
	var cs: Color = BodyClass.COLLAPSE_ACC if black else (C_SPRITE_GIANT if giant else C_SPRITE)
	var nb := BOLTS * 2 if giant else BOLTS
	# 헤일로: 부채꼴 반대쪽(위)에 반투명 호 두 겹.
	draw_arc(Vector2.ZERO, body_radius + 10.0, c + PI - 1.1, c + PI + 1.1, 32, Color(cs, 0.22), 6.0, true)
	draw_arc(Vector2.ZERO, body_radius + 18.0, c + PI - 0.8, c + PI + 0.8, 32, Color(cs, 0.1), 8.0, true)
	# 부채꼴 면과 테두리(판정 경계).
	var poly := PackedVector2Array()
	for i in 25:
		poly.append(Vector2.from_angle(c - half + 2.0 * half * i / 24.0) * zr)
	for i in 25:
		poly.append(Vector2.from_angle(c + half - 2.0 * half * i / 24.0) * r0)
	if black:
		draw_colored_polygon(poly, Color(0.0, 0.0, 0.0, 0.42))
	draw_colored_polygon(poly, Color(cs, 0.08))
	draw_arc(Vector2.ZERO, zr, c - half, c + half, 32, Color(cs, 0.55), 2.0, true)
	draw_arc(Vector2.ZERO, r0, c - half, c + half, 16, Color(cs, 0.35), 1.5, true)
	if black:
		draw_arc(Vector2.ZERO, zr + 6.0, c - half, c + half, 48, Color(cs, 0.85), 2.5, true)
	elif giant:
		draw_arc(Vector2.ZERO, zr + 6.0, c - half, c + half, 48, Color(C_SPRITE_GIANT_BOLT, 0.6), 2.0, true)
	for e: float in [-1.0, 1.0]:
		var a: float = c + e * half
		draw_line(Vector2.from_angle(a) * r0, Vector2.from_angle(a) * zr, Color(cs, 0.4), 1.5, true)
	# 번개: 몸체 가장자리에서 바깥으로 갈라지는 지그재그 선(해파리 촉수).
	var tick := int(floor(_t * 10.0))
	for i in nb:
		var flick := sin(tick * 1.7 + i * 2.3)
		if flick < -0.35:
			continue
		var base_a := c - half * 0.85 + 1.7 * half * (i + 0.5) / nb
		var pts := PackedVector2Array([Vector2.from_angle(base_a) * (body_radius + 4.0)])
		var a := base_a
		var steps := 6
		for k in range(1, steps + 1):
			a += 0.09 * sin(tick * 0.9 + i * 3.1 + k * 1.9)
			a = clampf(a, c - half, c + half)
			var rr := lerpf(body_radius + 4.0, zr * (0.75 + 0.2 * absf(sin(i * 1.3 + tick * 0.3))), float(k) / steps)
			pts.append(Vector2.from_angle(a) * rr)
		var alpha := 0.45 + 0.4 * flick
		if black:
			draw_polyline(pts, Color(cs, 0.55 + 0.4 * flick), 5.0, true)
			draw_polyline(pts, Color(0.02, 0.01, 0.0, 0.95), 2.5, true)
			continue
		draw_polyline(pts, Color(cs, alpha * 0.45), 4.0, true)
		draw_polyline(pts, Color(C_SPRITE_GIANT_BOLT if giant else C_SPRITE_HOT, alpha), 1.5, true)

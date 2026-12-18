extends "res://scenes/objects/space_objects/Pulsar.gd"

## 밀리초 펄서(T136b, 펄서의 강화판): 켜짐·꺼짐 프레임 = 원본 ÷ BodyClass.MS_PULSAR_DIV(반올림), 위상 프레임 그대로.
## 세기·영향권·코어는 펄서와 같다. 능력 무효 아이템(is_ability_object)이 걸리면 원본 박자(÷2 없음)와 원본 그림.
## 시뮬 sim35 `pulsar` 항목 strong=True와 같은 식.

const C_MS := Color(1.0, 0.45, 0.88)  # 자홍(2026-12-17 INBOX 15:35 그림과 같은 색)
const TEX_MS := preload("res://assets/svg/space/pulsar_ms.svg")
const TEX_BASE := preload("res://assets/svg/space/pulsar.svg")

var ability_on := true:
	set(value):
		ability_on = value
		_tint()
		_update(_last_frame)

var _last_frame := 0


func _ready() -> void:
	super._ready()
	_tint()


func is_ability_object() -> bool:
	return true


func on_frames() -> int:
	var f := frames_of(on_seconds)
	return roundi(f / BodyClass.MS_PULSAR_DIV) if ability_on else f


func off_frames() -> int:
	var f := frames_of(off_seconds)
	return roundi(f / BodyClass.MS_PULSAR_DIV) if ability_on else f


func _update(frame: int) -> void:
	_last_frame = frame
	super._update(frame)
	# 빛줄기가 원본보다 빨리 돈다(박자가 빨라진 게 보이게).
	if _sprite and ability_on:
		_sprite.rotation = frame * 0.15


## 영향권 링도 자홍(2026-12-18 사람). 능력 무효면 원본 파랑.
func _ring_color() -> Color:
	return C_MS if ability_on else super._ring_color()


## 강화 표시: 영향권 링 바깥 끊긴 링(용암·액체질소와 같은 말투). 켜짐이면 밝게.
func _draw_extra(r: float, _c: Color) -> void:
	if not ability_on:
		return
	for i in 16:
		var a0 := i * TAU / 16.0
		draw_arc(Vector2.ZERO, r + 6.0, a0, a0 + TAU / 32.0, 6, Color(C_MS, 0.65 if is_on else 0.3), 2.0, true)


## 능력 무효면 원본 펄서 그림으로 바꾼다(그림만).
func _tint() -> void:
	var sp := get_node_or_null("Sprite2D") as Sprite2D
	if sp:
		sp.texture = TEX_MS if ability_on else TEX_BASE

class_name ThrustInput
extends RefCounted

## 우주선 추진 입력. 키보드 모드 또는 리플레이 모드.
## 리플레이 형식: [start, end, start, end, ...] (start 포함, end 제외, 스테이지 물리 프레임 번호).

enum Mode { KEYBOARD, REPLAY }

var mode := Mode.KEYBOARD
var solution := PackedInt32Array()


static func keyboard() -> ThrustInput:
	return ThrustInput.new()


static func replay(sol: PackedInt32Array) -> ThrustInput:
	var t := ThrustInput.new()
	t.mode = Mode.REPLAY
	t.solution = sol
	return t


func is_thrusting(frame: int) -> bool:
	if mode == Mode.KEYBOARD:
		return Input.is_key_pressed(KEY_SPACE)
	var i := 0
	while i + 1 < solution.size():
		if frame >= solution[i] and frame < solution[i + 1]:
			return true
		i += 2
	return false

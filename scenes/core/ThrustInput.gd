class_name ThrustInput
extends RefCounted

## 우주선 추진 입력. 키보드 모드(추진 키(Keys "thrust", 처음 Space) 또는 마우스 왼쪽 버튼 누르고 있기) 또는 리플레이 모드.
## 리플레이 형식: [start, end, start, end, ...] (start 포함, end 제외, 스테이지 로드부터 센 절대 물리 프레임).
## 리플레이는 출발 프레임(launch_frame)도 갖는다. StageBase가 그 프레임에 자동으로 launch()한다.

enum Mode { KEYBOARD, REPLAY }

var mode := Mode.KEYBOARD
var solution := PackedInt32Array()
var launch_frame := 0


static func keyboard() -> ThrustInput:
	return ThrustInput.new()


static func replay(sol: PackedInt32Array, launch_at := 0) -> ThrustInput:
	var t := ThrustInput.new()
	t.mode = Mode.REPLAY
	t.solution = sol
	t.launch_frame = launch_at
	return t


## 리플레이 모드에서 이 프레임에 출발해야 하면 true. 키보드 모드는 항상 false(Enter/버튼으로 출발).
func should_launch(frame: int) -> bool:
	return mode == Mode.REPLAY and frame >= launch_frame


func is_thrusting(frame: int) -> bool:
	if mode == Mode.KEYBOARD:
		return Keys.down("thrust") or Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)
	var i := 0
	while i + 1 < solution.size():
		if frame >= solution[i] and frame < solution[i + 1]:
			return true
		i += 2
	return false

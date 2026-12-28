class_name VolumeBar
extends BrushBar

## 음량 막대(설정 화면): 붓 막대 + 손잡이. ←→ = 5%씩, 마우스 클릭·끌기.

signal changed(v: float)

const STEP := 0.05
const PAD := 12.0  ## 손잡이가 막대 끝에서 잘리지 않게

var _drag := false


func _init(w := 240.0) -> void:
	super(w)
	custom_minimum_size.y = 34
	mouse_filter = Control.MOUSE_FILTER_STOP
	focus_mode = Control.FOCUS_ALL
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	focus_entered.connect(queue_redraw)
	focus_exited.connect(queue_redraw)


func _point(t: float) -> Vector2:
	return Vector2(PAD + t * (size.x - PAD * 2.0), size.y * 0.5 - sin(t * TAU * 0.9) * 2.2 + sin(t * 9.0) * 0.6)


func _set_user(v: float) -> void:
	v = clampf(snappedf(v, STEP), 0.0, 1.0)
	if not is_equal_approx(v, value):
		value = v
		changed.emit(value)


func _gui_input(event: InputEvent) -> void:
	var mb := event as InputEventMouseButton
	if mb and mb.button_index == MOUSE_BUTTON_LEFT:
		_drag = mb.pressed
		if mb.pressed:
			grab_focus()
			_set_user((mb.position.x - PAD) / (size.x - PAD * 2.0))
		accept_event()
	elif event is InputEventMouseMotion and _drag:
		_set_user(((event as InputEventMouseMotion).position.x - PAD) / (size.x - PAD * 2.0))
	elif event.is_action_pressed("ui_left", true):
		_set_user(value - STEP)
		accept_event()
	elif event.is_action_pressed("ui_right", true):
		_set_user(value + STEP)
		accept_event()


func _draw() -> void:
	super()
	var p := _point(value)
	draw_circle(p, 10.0 if has_focus() else 8.0, UiKit.C_SEL if has_focus() else UiKit.C_TEXT, true, -1.0, true)

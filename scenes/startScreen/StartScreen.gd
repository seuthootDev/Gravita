extends Control

@onready var start_button: Button = %StartButton
@onready var quit_button: Button = %QuitButton
@onready var planet_large_preview: Node2D = $PlanetLargePreview
@onready var ship_preview_off: Node2D = $ShipPreviewOff
@onready var ship_preview_on: Node2D = $ShipPreviewOn


func _ready() -> void:
	start_button.pressed.connect(_on_start_pressed)
	quit_button.pressed.connect(_on_quit_pressed)
	for b: Button in [start_button, quit_button]:
		UiKit.style_button(b, 22)
		b.mouse_entered.connect(b.grab_focus)

	start_button.grab_focus()
	_position_previews()

func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED:
		_position_previews()

func _process(_delta: float) -> void:
	# Subtle floating motion to keep the screen alive.
	if is_instance_valid(planet_large_preview):
		var base := _planet_base_position()
		planet_large_preview.global_position = base + Vector2(0.0, 10.0 * sin(Time.get_ticks_msec() * 0.0012))

	if is_instance_valid(ship_preview_off) and is_instance_valid(ship_preview_on):
		var ship_base := _ship_base_position()
		var t := Time.get_ticks_msec() * 0.001
		ship_preview_off.global_position = ship_base + Vector2(0.0, 8.0 * sin(t * 1.1))
		ship_preview_on.global_position = ship_preview_off.global_position

		# Blink booster on/off.
		var booster_on := int(floor(t * 3.2)) % 2 == 1
		ship_preview_on.visible = booster_on
		ship_preview_off.visible = not booster_on

func _on_start_pressed() -> void:
	GameState.goto_stage_select()

func _on_quit_pressed() -> void:
	get_tree().quit()

func _planet_base_position() -> Vector2:
	var size := get_viewport_rect().size
	# T9: 로고 오른쪽 끝에 붙어 보이던 (0.82, 0.30)에서 오른쪽 아래로 옮겨 왼쪽 아래 우주선과 대각선 균형을 맞춘다.
	return Vector2(size.x * 0.84, size.y * 0.66)

func _ship_base_position() -> Vector2:
	var size := get_viewport_rect().size
	# Matches the old shader left planet roughly (0.18, 0.70 of screen).
	return Vector2(size.x * 0.18, size.y * 0.70)

func _position_previews() -> void:
	if is_instance_valid(planet_large_preview):
		planet_large_preview.global_position = _planet_base_position()
	if is_instance_valid(ship_preview_off):
		ship_preview_off.global_position = _ship_base_position()
	if is_instance_valid(ship_preview_on):
		ship_preview_on.global_position = _ship_base_position()

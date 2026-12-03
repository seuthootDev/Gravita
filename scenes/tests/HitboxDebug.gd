extends Node2D
## T15c: 스테이지를 띄우고 판정 원을 그린다. 빨강 = 위험(층 2), 초록 = 유리(Goal·별·웜홀·Reach), 노랑 = 우주선 선체.
@export var stage_path := "res://scenes/stages/sandbox/Sandbox.tscn"
var _stage: Node

func _ready() -> void:
	_stage = load(stage_path).instantiate()
	add_child(_stage)
	var ov := Node2D.new()
	ov.z_index = 100
	ov.set_script(preload("res://scenes/tests/HitboxOverlay.gd"))
	_stage.add_child(ov)

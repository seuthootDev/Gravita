extends Node2D

## RewardRunner용 가짜 빙결탄 포대(그룹 turret): 늘 맞는다.


func _ready() -> void:
	add_to_group("turret")


func fires_shot() -> bool:
	return true


func shell_hits(_p: Vector2, _f: int) -> bool:
	return true


func burst_hits(_p: Vector2, _f: int) -> bool:
	return false


func is_tanker() -> bool:
	return false


func is_freeze() -> bool:
	return true


func freeze_f() -> int:
	return 30


func leaves_frost() -> bool:
	return false

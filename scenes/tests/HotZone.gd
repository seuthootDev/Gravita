extends Node2D

## RewardRunner용 가짜 화염 영역(그룹 ability_planet). inside로 켜고 끈다.
var inside := true


func _ready() -> void:
	add_to_group("ability_planet")


func in_zone(_p: Vector2) -> bool:
	return inside


func is_ice() -> bool:
	return false


func is_fire() -> bool:
	return true


func heat_rate() -> float:
	return 0.6


func is_giant() -> bool:
	return false


func is_magnetar() -> bool:
	return false

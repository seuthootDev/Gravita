extends Area2D

## hazard: 플레이어가 닿으면 스테이지 game_over(death_reason).
## death_reason은 docs/ARCHITECTURE.md 실패 사유 코드표의 값만 쓴다.

@export var death_reason := "HAZARD"


func _ready() -> void:
	add_to_group("hazard")
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node) -> void:
	if not body.is_in_group("player"):
		return
	var stage := get_tree().get_first_node_in_group("stage")
	if stage:
		stage.game_over(death_reason)

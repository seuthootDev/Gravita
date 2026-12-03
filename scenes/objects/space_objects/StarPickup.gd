extends Area2D

## 스테이지마다 1개 두는 별. 물리 영향 없음(중력·충돌 없음). 비행 중 우주선이 닿으면 먹은 상태가 되고 사라진다.
## 먹은 채로 Goal에 닿아야 별이 기록된다(StageBase.win). 출발 전에는 StageBase.collect_star()가 무시한다.
## 연출(회전·맥동)은 sim_tick(t)으로만 움직인다(결정성 규칙).

@onready var _sprite: Sprite2D = $Sprite2D
var _base_scale := Vector2.ONE


func _ready() -> void:
	add_to_group("sim_mover")
	_base_scale = _sprite.scale
	collision_mask = BodyClass.REACH_LAYER  # 우주선 Reach Area를 본다(T15c)
	area_entered.connect(_on_area_entered)


func sim_tick(t: float) -> void:
	_sprite.rotation = t * 0.3
	_sprite.scale = _base_scale * (1.0 + 0.06 * sin(t * 2.0))


func _on_area_entered(area: Area2D) -> void:
	var stage := get_tree().get_first_node_in_group("stage")
	if stage and area == stage.ship.reach and stage.collect_star():
		_sprite.visible = false
		set_deferred("monitoring", false)

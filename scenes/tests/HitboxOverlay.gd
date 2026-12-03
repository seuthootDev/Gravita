extends Node2D

func _physics_process(_d: float) -> void:
	queue_redraw()

func _draw() -> void:
	for n in get_parent().find_children("*", "CollisionShape2D", true, false):
		var col := n as CollisionShape2D
		var c := col.shape as CircleShape2D
		if c == null or c.radius > 100.0:
			continue
		var owner_obj := col.get_parent() as CollisionObject2D
		var color := Color(0.2, 1.0, 0.3)
		if owner_obj is CharacterBody2D:
			color = Color(1.0, 0.9, 0.1)
		elif owner_obj and owner_obj.collision_layer == 2:
			color = Color(1.0, 0.15, 0.15)
		var p := to_local(col.global_position)
		draw_arc(p, c.radius * col.global_scale.x, 0, TAU, 48, color, 1.5)

class_name Gravity
extends RefCounted

## 중력 공식 한 곳: a = dir * strength / max(dist, min_dist)^2, 영향권(radius) 밖은 0.

const GROUP := "gravity_source"


static func accel(source_pos: Vector2, world_pos: Vector2, strength: float, radius: float, min_dist: float) -> Vector2:
	var d := source_pos - world_pos
	var raw := d.length()
	if raw > radius or raw <= 0.0001:
		return Vector2.ZERO
	var dist := maxf(raw, min_dist)
	return (d / raw) * (strength / (dist * dist))

extends Node

## T122 인공위성 배치 도구(엔진 쪽). 헤드리스로 띄운다:
##   <console exe> --headless --fixed-fps 60 --path . res://scenes/tests/SatDump.tscn -- <stage_id> <N> <out.json> [seed]
## 저장 해법(기본·별·아이템)과 그 주변 입력 N개(출발 ±60·밀기 경계 ±20)를 돌려, 판마다 win과 우주선 자리(프레임마다)를 쓴다.
## 함께 쓰는 것: 움직이지 않는 gravity_source(자리·몸체 반경), 움직이는 것(sim_mover)의 자리(10프레임마다, 기본 판), Goal·별·맵.
## 프레임 f 줄 = 그 물리 프레임에서 위성이 sim_time f·DT 자리에 있을 때 우주선이 간 자리(StageBase 순서). place.py가 읽는다.

const MAX_FRAMES := 4000
var _out := {}


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var sid: String = args[0]
	var n := int(args[1]) if args.size() > 1 else 60
	var out_path: String = args[2] if args.size() > 2 else "user://satdump.json"
	seed(int(args[3]) if args.size() > 3 else 122)
	GameState.replay_mode = true
	var path: String = GameState.STAGES[GameState.stage_index(sid)].path
	var probe: Node = load(path).instantiate()
	var seeds := [{"kind": "base", "thrust": probe.solution_thrust, "launch": probe.launch_frame, "items": {}}]
	if probe.star_solution_thrust.size() > 0:
		seeds.append({"kind": "star", "thrust": probe.star_solution_thrust, "launch": probe.star_launch_frame, "items": {}})
	if probe.item_solution_thrust.size() > 0:
		seeds.append({"kind": "item", "thrust": probe.item_solution_thrust, "launch": probe.item_launch_frame, "items": probe.item_solution_items})
	probe.free()
	var runs := []
	for s in seeds:
		runs.append(await _run(path, s.thrust, s.launch, s.items, s.kind, s.kind == "base"))
	for i in n:
		var s: Dictionary = seeds[i % seeds.size()]
		var dl := randi_range(-60, 60)
		var th := PackedInt32Array()
		for v in s.thrust:
			th.append(max(0, v + dl + randi_range(-20, 20)))
		for j in range(0, th.size() - 1, 2):  # 구간이 뒤집히지 않게
			if th[j + 1] < th[j]:
				th[j + 1] = th[j]
		runs.append(await _run(path, th, max(0, s.launch + dl), s.items, "near_" + s.kind, false))
	_out["stage"] = sid
	_out["runs"] = runs
	var f := FileAccess.open(out_path, FileAccess.WRITE)
	f.store_string(JSON.stringify(_out))
	f.close()
	var wins := 0
	for r in runs:
		wins += 1 if r.win else 0
	print("SATDUMP %s runs %d wins %d -> %s" % [sid, runs.size(), wins, out_path])
	get_tree().quit()


func _run(path: String, thrust: PackedInt32Array, launch: int, items: Dictionary, kind: String, meta: bool) -> Dictionary:
	var stage: Node = load(path).instantiate()
	stage.solution_thrust = thrust
	stage.launch_frame = launch
	if not items.is_empty():
		stage.items = items
	var res := {"kind": kind, "win": false, "reason": "", "launch": launch, "thrust": Array(thrust), "path": []}
	var done := [false]
	stage.stage_cleared.connect(func(_s: bool, _f: float) -> void:
		res.win = true
		done[0] = true)
	stage.stage_failed.connect(func(reason: String) -> void:
		res.reason = reason
		done[0] = true)
	add_child(stage)
	if meta:
		_dump_meta(stage)
	var movers := []
	while not done[0] and stage.frame < MAX_FRAMES:
		await get_tree().physics_frame
		var ship: Node2D = stage.ship
		res.path.append([stage.frame - 1, snappedf(ship.global_position.x, 0.1), snappedf(ship.global_position.y, 0.1)])
		if meta and stage.frame % 10 == 0:
			var row := [stage.frame]
			for m in get_tree().get_nodes_in_group("sim_mover"):
				if m is Node2D and m != stage:
					row.append([str(stage.get_path_to(m)), snappedf(m.global_position.x, 0.1), snappedf(m.global_position.y, 0.1)])
			movers.append(row)
	if meta:
		_out["movers"] = movers
		# 움직이지 않는 몸체만 위성 중심 후보(행성도 sim_mover 그룹이라 자리로 가린다)
		var still := []
		for b in _out.bodies:
			var node := stage.get_node_or_null(NodePath(b.name)) as Node2D
			if node and node.global_position.distance_to(Vector2(b.x, b.y)) < 0.5:
				still.append(b)
		_out["bodies"] = still
	stage.queue_free()
	await get_tree().process_frame
	return res


func _dump_meta(stage: Node) -> void:
	var bodies := []
	for g in get_tree().get_nodes_in_group("gravity_source"):
		if g is Node2D:
			var br = g.get("body_radius")
			bodies.append({"name": str(stage.get_path_to(g)), "x": g.global_position.x, "y": g.global_position.y,
				"r": float(br) if br != null else 30.0})
	_out["bodies"] = bodies
	_out["goal"] = [stage.goal.global_position.x, stage.goal.global_position.y]
	var stars := []
	for n in stage.find_children("*", "", true, false):
		if n is Node2D and n.scene_file_path.ends_with("StarPickup.tscn"):
			stars.append([n.global_position.x, n.global_position.y])
	_out["stars"] = stars
	var wb: Rect2 = stage.world_bounds
	_out["wb"] = [wb.position.x, wb.position.y, wb.size.x, wb.size.y]
	var hz := []
	for n in stage.find_children("*", "Area2D", true, false):
		if n.is_in_group("hazard"):
			hz.append(str(stage.get_path_to(n)))
	_out["hazards"] = hz

extends "res://scenes/tests/ReplayRunner.gd"
## 후보 해법 묶음 엔진 실행: 사용자 인자 = json 파일(res://). {"path", "max", "cands":[{L, thrust, props?}]}
func _ready() -> void:
	GameState.replay_mode = true
	hold_frames = 0
	var f: String = OS.get_cmdline_user_args()[0]
	var job: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(f))
	max_frames = int(job.get("max", 3000))
	var i := 0
	for c in job.cands:
		var test := {"thrust": PackedInt32Array(c.thrust), "launch_frame": int(c.L)}
		if c.has("props"):
			var pr := {}
			for k in c.props:
				pr[k] = {}
				for p in c.props[k]:
					var v = c.props[k][p]
					pr[k][p] = Vector2(v[0], v[1]) if v is Array and v.size() == 2 else v
			test["props"] = pr
		var o := await _run(job.path, false, test)
		print("[TRY] %d %s %s %s %d" % [i, "W" if o.win else "-", "S" if o.star else "-", o.reason, o.frames])
		i += 1
	print("[TRY] DONE")
	get_tree().quit()

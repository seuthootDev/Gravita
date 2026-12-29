extends Node

## 사운드(2026-12-13 사람 결정 — 곡·효과음 표 = docs/feedback/INBOX "배경음악 역할 확정"·"효과음 장면별 확정", 출처 = assets/audio/CREDITS.md).
## 배경음악: 메뉴(게임 밖 화면 전체, 화면을 오가도 이어서) / 스테이지(먹먹한 우주 배경) / 테서랙트 방 / 마지막 150.
## 효과음: sfx(key) 한 번 재생, 추진은 thrust(on) 반복. 게임 상태는 읽기만 한다(물리·리플레이 결정성과 무관 — StageAudio가 듣는다).
## 소리 크기 = "Music"·"SFX" 버스(여기서 만든다).

const MUSIC := {
	"menu": ["res://assets/audio/music/menu_quiet.ogg"],  # 조용한 건반(사람 2026-12-29, 직접 합성)
	"stage": ["res://assets/audio/music/stage_quiet.ogg"],  # 먹먹한 건반 화음 드문드문(사람 2026-12-29, 직접 합성 — 낮게 깔리는 바탕은 게임에서 안 들려 뺌)
	"tess": ["res://assets/audio/music/tess_ludum_dare_32_05.ogg"],
	"final": ["res://assets/audio/music/hard_pondering_the_cosmos.mp3"],  # 150 전용(사람 2026-12-29: 141~149는 일반 곡)
	"credits": ["res://assets/audio/music/credits_rise.ogg"],  # 조용히 시작해 끝에 웅장(사람 2026-12-29, 직접 합성 — 절정 = 카드, Credits.gd 시간에 맞춤)
}
const CREDITS_SCENE := "res://scenes/ui/Credits.tscn"
const SFX := {
	"launch": "res://assets/audio/sfx/ui_confirm.wav",  # 출발 = 버튼음(사람 결정)
	"swingby": "res://assets/audio/sfx/swingby.ogg",
	"crash": "res://assets/audio/sfx/crash.ogg",
	"fail_soft": "res://assets/audio/sfx/fail_soft.ogg",
	"clear": "res://assets/audio/sfx/clear.wav",
	"star": "res://assets/audio/sfx/star.ogg",
	"refuel": "res://assets/audio/sfx/refuel.wav",
	"wormhole": "res://assets/audio/sfx/wormhole.ogg",
	"tess_in": "res://assets/audio/sfx/tess_in.ogg",
	"tess_out": "res://assets/audio/sfx/tess_out.ogg",
	"laser": "res://assets/audio/sfx/laser.ogg",
	"shell": "res://assets/audio/sfx/shell.ogg",
	"shield": "res://assets/audio/sfx/shield.ogg",
	"freeze": "res://assets/audio/sfx/freeze.wav",
	"seal": "res://assets/audio/sfx/seal.wav",
	"ui_move": "res://assets/audio/sfx/ui_move.ogg",
	"ui_confirm": "res://assets/audio/sfx/ui_confirm.wav",
	"ui_back": "res://assets/audio/sfx/ui_back.ogg",
	"item": "res://assets/audio/sfx/item.ogg",
	# 기믹 효과(2026-12-13 사람 선택)
	"reflect": "res://assets/audio/sfx/reflect.wav",
	"road_in": "res://assets/audio/sfx/road_in.ogg",
	"road_out": "res://assets/audio/sfx/road_out.ogg",
	"capsule": "res://assets/audio/sfx/capsule.ogg",
	"tgf": "res://assets/audio/sfx/shield.ogg",  # TGF 잠김 = forceField_000(보호막과 같은 파일)
	"jet": "res://assets/audio/sfx/jet.wav",
	"frb": "res://assets/audio/sfx/frb.wav",
	"deploy": "res://assets/audio/sfx/deploy.wav",
	# 붕괴 블랙홀(150, 2026-12-30 사람 선택): 기믹이 빨려 듦 / 급격 팽창
	"bh_swallow": "res://assets/audio/sfx/bh_swallow.wav",
	"bh_surge": "res://assets/audio/sfx/bh_surge.wav",
}
## 영역 안에 있는 동안 반복(zone(key, 0~1)로 크기를 정하면 서서히 따라간다).
const ZONES := {
	"mag": "res://assets/audio/sfx/zone_mag.wav",
	"wind": "res://assets/audio/sfx/zone_wind.wav",
	"frost": "res://assets/audio/sfx/zone_frost.wav",
	"heat": "res://assets/audio/sfx/zone_heat.wav",
	"cloud": "res://assets/audio/sfx/zone_cloud.wav",
	"gun": "res://assets/audio/sfx/zone_gun.wav",
}
## 영역 소리 최대 크기(dB, ≈ −34 LUFS — 배경에 깔리는 정도).
const ZONE_DB := {"mag": -11.0, "wind": -17.0, "frost": -20.0, "heat": -12.0, "cloud": -18.0, "gun": -20.0}
const ZONE_FADE_PER_SEC := 3.0
const STAGE_AUDIO := preload("res://scenes/core/StageAudio.gd")
## 메뉴 곡이 나오는 화면(게임 밖 화면 전체). 테스트·도구 씬은 곡을 바꾸지 않는다.
const MENU_SCENES := ["res://scenes/startScreen/", "res://scenes/ui/"]
const THRUST := "res://assets/audio/sfx/thrust.ogg"
## 효과음별 크기(dB) — 파일 소리 크기(LUFS·피크)를 재서 맞춘 값(2026-12-13 "너무 정신없다" → 자주 나는 소리는 낮게).
## 한 번씩 나는 사건(클리어·충돌·빙결·봉인·테서랙트) ≈ −22~−26 LUFS, 자주 나는 소리(추진·스윙바이·포대·UI 이동) ≈ −32 LUFS.
const SFX_DB := {
	"clear": -6.0, "crash": -7.0, "fail_soft": -6.0, "star": -4.0, "refuel": -14.0, "wormhole": -7.0,
	"tess_in": -3.0, "tess_out": -3.5, "freeze": 2.0, "seal": -9.5, "shield": -15.0,
	"laser": -13.0, "shell": -11.0, "swingby": -13.0,
	"launch": -10.0, "ui_confirm": -10.0, "ui_move": -16.0, "ui_back": -12.0, "item": -12.0,
	"reflect": -8.0, "road_in": -3.5, "road_out": -3.0, "capsule": -4.0, "tgf": -15.0, "jet": -13.0, "frb": -6.0, "deploy": -6.0,
	"bh_swallow": -7.0, "bh_surge": -2.0,
}
## 곡별 크기(dB, 곡마다 소리 크기가 달라 ≈ −26 LUFS로 맞춤).
const MUSIC_TRACK_DB := {
	"res://assets/audio/music/menu_quiet.ogg": -3.0,
	"res://assets/audio/music/credits_rise.ogg": -2.0,
	"res://assets/audio/music/stage_quiet.ogg": 0.0,
	"res://assets/audio/music/tess_ludum_dare_32_05.ogg": -11.0,
	"res://assets/audio/music/hard_pondering_the_cosmos.mp3": -8.0,
}
const THRUST_DB := -12.0
const FADE := 0.8
## 다른 곡에 갔다 오면 멈춘 자리부터 잇는 곡(사람 2026-12-30: 테서랙트 방·메뉴에 갔다 와도 스테이지 곡이 처음부터 나오지 않게).
const RESUME: Array[String] = ["stage"]
## 같은 효과음은 이 프레임 수 안에 한 번만(시계 대신 프레임 수 — checks.sh 결정성 규칙).
const SAME_SFX_GAP_F := 4
const FOCUS_QUIET_F := 15
const POOL := 10

var _music_key := ""
var _music_idx := 0
var _music: Array[AudioStreamPlayer] = []
var _music_cur := 0
var _music_pos := {}  # RESUME 곡이 멈춘 자리(초)
var _fades := {}  # 플레이어 → 진행 중인 페이드
var _pool: Array[AudioStreamPlayer] = []
var _pool_i := 0
var _thrust: AudioStreamPlayer
var _thrust_on := false
var _cache := {}
var _last_f := {}
var _scene: Node
var _focus_quiet_until := 0
var _focus_silent := false
var _zone_p := {}
var _zone_amt := {}
var _zone_target := {}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_ensure_bus("Music")
	_ensure_bus("SFX")
	for bus in BUSES:
		_apply_volume(bus)
	for i in 2:
		var p := AudioStreamPlayer.new()
		p.bus = "Music"
		p.volume_db = -80.0
		p.finished.connect(_on_music_finished.bind(p))
		add_child(p)
		_music.append(p)
	for i in POOL:
		var p := AudioStreamPlayer.new()
		p.bus = "SFX"
		add_child(p)
		_pool.append(p)
	_thrust = AudioStreamPlayer.new()
	_thrust.bus = "SFX"
	_thrust.volume_db = -80.0
	_thrust.stream = _load(THRUST, true)
	add_child(_thrust)
	for z in ZONES:
		var zp := AudioStreamPlayer.new()
		zp.bus = "SFX"
		zp.volume_db = -80.0
		zp.stream = _load(ZONES[z], true)
		add_child(zp)
		_zone_p[z] = zp
		_zone_amt[z] = 0.0
		_zone_target[z] = 0.0
	get_viewport().gui_focus_changed.connect(_on_focus_changed)
	get_tree().node_added.connect(_on_node_added)


## 음량 설정(설정 화면): 저장 키 "vol_<버스>" 0~1, 1 = 맞춰 둔 크기 그대로. 처음 값 = DEFAULT_VOLUME(배경음은 조금 작게, 사람 2026-12-29). 귀에 고르게 들리게 제곱으로 줄인다.
const BUSES: Array[String] = ["Master", "Music", "SFX"]
const DEFAULT_VOLUME := {"Music": 0.7}  # 없는 버스 = 1


func volume(bus: String) -> float:
	return clampf(float(GameState.get_pref("vol_" + bus, DEFAULT_VOLUME.get(bus, 1.0))), 0.0, 1.0)


func set_volume(bus: String, v: float) -> void:
	GameState.set_pref("vol_" + bus, clampf(v, 0.0, 1.0))
	_apply_volume(bus)


func _apply_volume(bus: String) -> void:
	var v := volume(bus)
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index(bus), linear_to_db(v * v) if v > 0.0 else -80.0)


func _ensure_bus(name: String) -> void:
	if AudioServer.get_bus_index(name) >= 0:
		return
	AudioServer.add_bus()
	var i := AudioServer.bus_count - 1
	AudioServer.set_bus_name(i, name)
	AudioServer.set_bus_send(i, "Master")


func _load(path: String, loop := false) -> AudioStream:
	var key := path + ("#loop" if loop else "")
	if _cache.has(key):
		return _cache[key]
	var s: AudioStream = load(path)
	if s == null:
		return null
	if loop:
		s = s.duplicate()
		if "loop" in s:
			s.loop = true
	_cache[key] = s
	return s


# ---------- 배경음악 ----------

## 같은 곡 묶음이 이미 나오고 있으면 그대로 둔다(메뉴 화면끼리 오가도 끊기지 않게).
func play_music(key: String) -> void:
	if key == _music_key or not MUSIC.has(key):
		return
	_keep_music_pos()
	_music_key = key
	_music_idx = 0
	_crossfade(MUSIC[key][0], MUSIC[key].size() == 1, float(_music_pos.get(key, 0.0)))


func _keep_music_pos() -> void:
	if _music_key in RESUME and _music[_music_cur].playing:
		_music_pos[_music_key] = _music[_music_cur].get_playback_position()


func stop_music() -> void:
	_keep_music_pos()
	_music_key = ""
	for p in _music:
		_fade(p, -80.0, FADE, true)


func _crossfade(path: String, loop: bool, from := 0.0) -> void:
	var old := _music[_music_cur]
	_music_cur = 1 - _music_cur
	var p := _music[_music_cur]
	p.stream = _load(path, loop)
	p.volume_db = -40.0
	p.play(from)
	_fade(p, float(MUSIC_TRACK_DB.get(path, -12.0)), FADE, false)
	if old.playing:
		_fade(old, -80.0, FADE, true)


func _fade(p: AudioStreamPlayer, db: float, sec: float, stop_after: bool) -> void:
	# 앞 페이드를 끊는다: 0.8초 안에 곡이 다시 바뀌면 옛 페이드 끝의 stop이 새 곡을 꺼 버린다.
	if _fades.has(p) and _fades[p].is_valid():
		_fades[p].kill()
	var tw := create_tween()
	_fades[p] = tw
	tw.tween_property(p, "volume_db", db, sec)
	if stop_after:
		tw.tween_callback(p.stop)


## 곡이 여러 판이면 끝날 때 다음 판으로 넘어간다(한 판이면 루프라 끝나지 않는다).
func _on_music_finished(p: AudioStreamPlayer) -> void:
	if p != _music[_music_cur] or _music_key == "":
		return
	var list: Array = MUSIC[_music_key]
	if list.size() < 2:
		p.play()
		return
	_music_idx = (_music_idx + 1) % list.size()
	p.stream = _load(list[_music_idx], false)
	p.volume_db = float(MUSIC_TRACK_DB.get(list[_music_idx], -12.0))
	p.play()


## 화면에 맞는 곡: 스테이지 씬이면 스테이지(150이면 final), 그 밖은 메뉴. 테서랙트 방은 StageAudio가 바꾼다.
func _process(delta: float) -> void:
	_update_zones(delta)
	var sc := get_tree().current_scene
	if sc == _scene:
		return
	_scene = sc
	_focus_quiet_until = Engine.get_process_frames() + FOCUS_QUIET_F  # 새 화면의 첫 포커스는 소리 없이
	thrust(false)
	zones_off()
	if sc == null:
		return
	if sc.is_in_group("stage"):
		return  # 스테이지 곡은 StageAudio가 고른다
	if sc.scene_file_path == CREDITS_SCENE:
		play_music("credits")
		return
	for pre in MENU_SCENES:
		if sc.scene_file_path.begins_with(pre):
			play_music("menu")
			return


## StageBase._ready가 부른다: 스테이지마다 효과음 듣개(StageAudio)를 붙인다(현재 씬이든 리플레이·영상 도구 안이든).
func attach_stage(stage: Node) -> void:
	var sa := Node.new()
	sa.name = "StageAudio"
	sa.set_script(STAGE_AUDIO)
	stage.add_child(sa)


func stage_music_key(stage_id: String) -> String:
	return "final" if GameState.is_final_stage(stage_id) else "stage"


# ---------- 효과음 ----------

## from = 파일의 이 자리(초)부터. 돌려주는 값 = 그 소리를 내는 플레이어(안 냈으면 null).
func sfx(key: String, db := 0.0, from := 0.0) -> AudioStreamPlayer:
	if not SFX.has(key):
		return null
	var now := Engine.get_process_frames()
	var path: String = SFX[key]
	if now - int(_last_f.get(path, -1000)) < SAME_SFX_GAP_F:
		return null
	_last_f[path] = now
	var p := _pool[_pool_i]
	_pool_i = (_pool_i + 1) % POOL
	p.stream = _load(path)
	p.volume_db = float(SFX_DB.get(key, 0.0)) + db
	p.play(from)
	return p


## 추진(누르는 동안): 켜면 반복 재생을 올리고, 끄면 짧게 내린다.
func thrust(on: bool) -> void:
	if on == _thrust_on:
		return
	_thrust_on = on
	if on:
		if not _thrust.playing:
			_thrust.play()
		_fade(_thrust, THRUST_DB, 0.05, false)
	else:
		_fade(_thrust, -80.0, 0.12, true)


## 영역 소리 크기 목표(0 = 끔, 1 = 최대). 매 프레임 StageAudio가 부른다.
func zone(key: String, amount: float) -> void:
	if _zone_target.has(key):
		_zone_target[key] = clampf(amount, 0.0, 1.0)


func zones_off() -> void:
	for z in _zone_target:
		_zone_target[z] = 0.0


func _update_zones(delta: float) -> void:
	for z in _zone_p:
		var a: float = move_toward(_zone_amt[z], _zone_target[z], ZONE_FADE_PER_SEC * delta)
		_zone_amt[z] = a
		var p: AudioStreamPlayer = _zone_p[z]
		if a <= 0.001:
			if p.playing:
				p.stop()
			continue
		if not p.playing:
			p.play()
		p.volume_db = float(ZONE_DB[z]) + linear_to_db(a)


# ---------- UI ----------

## 고르는 소리는 사람이 옮길 때만(사람 2026-12-28). 게임이 스스로 고르는 버튼(화면을 열 때·단원을 넘길 때·결과 쪽지)은 이걸로 소리 없이.
func grab_quietly(c: Control) -> void:
	_focus_silent = true
	c.grab_focus()
	_focus_silent = false
	# 새로 보인 버튼이 멈춰 있는 마우스 아래면 곧바로 또 골라진다 — 그 소리도 없이.
	_focus_quiet_until = maxi(_focus_quiet_until, Engine.get_process_frames() + 3)


func _on_focus_changed(_c: Control) -> void:
	# 새 화면의 _ready는 _process가 화면 바뀜을 알아채기 전에 돈다.
	if _focus_silent or get_tree().current_scene != _scene or Engine.get_process_frames() < _focus_quiet_until:
		return
	sfx("ui_move")


## 버튼을 누르면 확인음(스테이지 화면의 출발 버튼은 출발음과 같은 소리라 겹쳐도 한 번).
func _on_node_added(n: Node) -> void:
	if n is BaseButton:
		(n as BaseButton).pressed.connect(sfx.bind("ui_confirm"))


func _input(event: InputEvent) -> void:
	var k := event as InputEventKey
	if k == null or not k.pressed or k.echo:
		return
	if k.keycode == KEY_ESCAPE:
		sfx("ui_back")

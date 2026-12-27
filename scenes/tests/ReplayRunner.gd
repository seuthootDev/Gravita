extends Node

## GameState.STAGES의 모든 스테이지를 리플레이 모드로 실행해 해법을 검증한다.
## 스테이지마다: 해법 리플레이 2회(결정성) + 무추진 1회(방치하면 실패해야 함).
## 출력: [REPLAY] <id> WIN frames=<n> fuel_left=<0.00> star=<bool> | [REPLAY] <id> FAIL(<reason>) frames=<n>
## 별 해법 두 개 형식(T22, Stage 11~): 씬에 star_solution_thrust가 있으면 기본 해법 ×2(별을 먹지 않아야 함)
## + 별 해법 ×2(줄 머리 `<id> STAR`, 별을 먹어야 함)를 돈다. 없으면(1~10) 기본 해법이 별을 먹어야 한다.
## 구조 칸(Rescues.LIST)은 캡슐을 끌고 깨는 해법(RescueRuns.gd) ×2 — `<id> RESCUE`, WIN이면서 rescued여야 함(all_win·deterministic에 넣는다). 해법이 표에 없으면 실패.
## 마지막 줄: [REPLAY] DONE all_win= deterministic= idle_fails= all_star=(별을 증명하는 해법이 모든 스테이지에서 별을 먹었는가)
##   base_no_star=(두 해법 스테이지의 기본 해법이 별을 지나지 않았는가)
## 실행: project_run(mode="custom", scene="res://scenes/tests/ReplayRunner.tscn") 후 logs_read(source="game").

## 아이템 테스트 리플레이(T19, 테스트 전용). 같은 입력을 아이템 없이 / 아이템 걸고 ×2 돌린다.
## 줄: [REPLAY] ITEM <stage> <items> base=<결과> item=<결과> | 마지막 DONE 줄의 items_deterministic= items_effect=(기대 결과와 같은가).
## Stage 10에서 행성 중력 약화 + 0.83초 추진: 아이템 없으면 MAP_OUT(덜 휘어 지나침), 걸면 파랑 웜홀로 WIN.
const ITEM_TESTS: Array[Dictionary] = [
	{"stage": "stage10", "items": {"Planet": "gravity_down"}, "thrust": [0, 50], "launch_frame": 0,
		"expect_base": "FAIL(MAP_OUT)", "expect_item": "WIN"},
	# T29: 기본 해법(WIN)에 걸면 길이 무너진다 — 펄서 제거(늘 꺼짐) / 행성 역중력 / 펄서 역중력.
	# (거친 후보 58개 중 "걸어야 WIN"은 없었다: 11 펄서·12 행성·15 행성, 바로 출발 후 추진 0~110프레임.)
	{"stage": "stage11", "items": {"Pulsar": "gravity_off"}, "thrust": [160, 216], "launch_frame": 160,
		"expect_base": "WIN", "expect_item": "FAIL(MAP_OUT)"},
	{"stage": "stage12", "items": {"Planet": "gravity_invert"}, "thrust": [30, 94], "launch_frame": 30,
		"expect_base": "WIN", "expect_item": "FAIL(MAP_OUT)"},
	{"stage": "stage14", "items": {"Pulsar": "gravity_invert"}, "thrust": [140, 218], "launch_frame": 140,
		"expect_base": "WIN", "expect_item": "FAIL(MAP_OUT)"},
	# T36 능력 무효(sim12, tools/stage_sim): 얼음 무효 = 서리 제동이 사라져 기본 해법이 맵 밖(T132s 배치 298) /
	# 화염 무효 = 늦게 밀기 [179,219](T132s, 옛 [178,224])가 과열(206) 대신 Goal(엔진 434) — 무효가 길을 여는 예.
	{"stage": "stage20", "items": {"IcePlanet": "ability_off"}, "thrust": [37, 76], "launch_frame": 30,
		"expect_base": "WIN", "expect_item": "FAIL(MAP_OUT)"},
	{"stage": "stage20", "items": {"Planet": "ability_off"}, "thrust": [179, 219], "launch_frame": 30,
		"expect_base": "FAIL(HEAT)", "expect_item": "WIN"},
]

## 오브젝트 테스트 씬(T23). 씬의 해법을 그대로(또는 launch_frame/remove로 바꿔) 두 번 돌려 결과·프레임이 기대(= 파이썬 시뮬
## tools/stage_sim/t23.py)와 같은지 본다. remove = 넣기 전에 지울 노드(메커니즘 끄기). 줄: [REPLAY] OBJ <이름> <결과> frames=<n> expect=<결과>@<n>.
## 마지막 DONE 줄의 objects_ok=(모두 기대와 같고 두 번 같은가).
const RescueRuns := preload("res://scenes/tests/RescueRuns.gd")
const Rescues := preload("res://scenes/core/Rescues.gd")
const OBJ_DIR := "res://scenes/tests/objects/"
const OBJECT_TESTS: Array[Dictionary] = [
	{"name": "pulsar_off_window", "scene": "T23_Pulsar.tscn", "expect": "WIN", "frames": 445},
	{"name": "pulsar_on_bends", "scene": "T23_Pulsar.tscn", "launch_frame": 0, "expect": "FAIL(MAP_OUT)", "frames": 336},
	{"name": "pulsar_removed", "scene": "T23_Pulsar.tscn", "launch_frame": 0, "remove": "Pulsar", "expect": "WIN", "frames": 325},
	{"name": "reflector_bounce", "scene": "T23_Reflector.tscn", "expect": "WIN", "frames": 270},
	{"name": "reflector_removed", "scene": "T23_Reflector.tscn", "remove": "Reflector", "expect": "FAIL(MAP_OUT)", "frames": 375},
	{"name": "charger_refuel", "scene": "T23_Charger.tscn", "expect": "WIN", "frames": 208},
	{"name": "charger_removed", "scene": "T23_Charger.tscn", "remove": "ChargeStation", "expect": "FAIL(MAP_OUT)", "frames": 282},
	# T30 능력 행성(tools/stage_sim/t30.py). ability_off = 그 노드의 능력만 끈다(중력 그대로).
	{"name": "ice_drag_captures", "scene": "T30_Ice.tscn", "expect": "FAIL(PLANET_COLLISION)", "frames": 235},
	{"name": "ice_ability_off", "scene": "T30_Ice.tscn", "ability_off": "Planet", "expect": "WIN", "frames": 209},
	{"name": "fire_orbit_heat", "scene": "T30_Fire.tscn", "expect": "FAIL(HEAT)", "frames": 187},
	{"name": "fire_ability_off", "scene": "T30_Fire.tscn", "ability_off": "Planet", "expect": "FAIL(TIMEOUT)", "frames": 7200},
	{"name": "fire_fast_pass", "scene": "T30_Fire.tscn", "thrust": [0, 90], "expect": "WIN", "frames": 121},
	# T42 자기장·가스 구름(tools/stage_sim/t42.py). props = 노드 속성 덮어쓰기, items = 아이템 경로(능력 무효),
	# hidden = 기대 cloud_frames(구름에 숨은 프레임).
	{"name": "mag_cw_uturn", "scene": "T42_Magnet.tscn", "expect": "WIN", "frames": 240},
	{"name": "mag_ccw_out", "scene": "T42_Magnet.tscn", "props": {"Planet": {"spin": -1}}, "expect": "FAIL(MAP_OUT)", "frames": 336},
	{"name": "mag_item_ability_off", "scene": "T42_Magnet.tscn", "items": {"Planet": "ability_off"}, "expect": "FAIL(MAP_OUT)", "frames": 325},
	{"name": "cloud_hides", "scene": "T42_Cloud.tscn", "expect": "WIN", "frames": 217, "hidden": 51},
	{"name": "cloud_item_ability_off", "scene": "T42_Cloud.tscn", "items": {"Cloud": "ability_off"}, "expect": "WIN", "frames": 217, "hidden": 0},
	# T56 우주선 아이템(tools/stage_sim/t56.py, sim13). 키 "@<id>" = 우주선 아이템(GameState.ship_key).
	{"name": "fuel_base_falls_back", "scene": "T56_Fuel.tscn", "expect": "FAIL(PLANET_COLLISION)", "frames": 191},
	{"name": "fuel_boost_escapes", "scene": "T56_Fuel.tscn", "items": {"@fuel_boost": "fuel_boost"}, "expect": "WIN", "frames": 348},
	{"name": "shield_none_graze_crash", "scene": "T56_Shield.tscn", "expect": "FAIL(PLANET_COLLISION)", "frames": 87},
	{"name": "shield_graze_pass", "scene": "T56_Shield.tscn", "items": {"@shield": "shield"}, "expect": "WIN", "frames": 166},
	{"name": "shield_head_on_recrash", "scene": "T56_Shield.tscn", "items": {"@shield": "shield"},
		"props": {"Ship": {"position": Vector2(726, 324), "initial_velocity": Vector2(-20, 0)}}, "expect": "FAIL(PLANET_COLLISION)", "frames": 192},
	{"name": "shield_black_hole", "scene": "T56_BlackHole.tscn", "items": {"@shield": "shield"}, "expect": "FAIL(BLACK_HOLE)", "frames": 100},
	# 천체 배율 아이템도 sim13과 일치(StageBase._item_mult).
	{"name": "fuel_planet_gravity_down", "scene": "T56_Fuel.tscn", "items": {"Planet": "gravity_down"}, "expect": "WIN", "frames": 179},
	{"name": "graze_planet_gravity_off", "scene": "T56_Shield.tscn", "items": {"Planet": "gravity_off"}, "expect": "FAIL(MAP_OUT)", "frames": 240},
	{"name": "graze_planet_invert", "scene": "T56_Shield.tscn", "items": {"Planet": "gravity_invert"}, "expect": "FAIL(MAP_OUT)", "frames": 204},
	# T58 단원 6(tools/stage_sim/t58.py, sim14). 태양: 잔잔할 때 통과 / 근점이 플레어면 CORONA / 보호막·플레어 끔이면 통과.
	{"name": "sun_calm_pass", "scene": "T58_Sun.tscn", "expect": "WIN", "frames": 174},
	{"name": "sun_flare_corona", "scene": "T58_Sun.tscn", "launch_frame": 160, "expect": "FAIL(CORONA)", "frames": 257},
	{"name": "sun_flare_shield", "scene": "T58_Sun.tscn", "launch_frame": 160, "items": {"@shield": "shield"}, "expect": "WIN", "frames": 334},
	{"name": "sun_no_flare", "scene": "T58_Sun.tscn", "launch_frame": 160, "props": {"Sun": {"flare_period_seconds": 0.0}}, "expect": "WIN", "frames": 334},
	{"name": "sun_gravity_down", "scene": "T58_Sun.tscn", "items": {"Sun": "gravity_down"}, "expect": "FAIL(MAP_OUT)", "frames": 272},
	# 붉은 요정: 다 쓴 뒤 부채꼴에서 급유 → 다시 밀어 WIN / 능력 무효(급유도 꺼짐) = 맵 밖 / 원점이 부채꼴인 궤도 = HEAT.
	{"name": "sprite_refuel", "scene": "T58_Sprite.tscn", "expect": "WIN", "frames": 281},
	{"name": "sprite_item_ability_off", "scene": "T58_Sprite.tscn", "items": {"Planet": "ability_off"}, "expect": "FAIL(MAP_OUT)", "frames": 524},
	{"name": "sprite_linger_heat", "scene": "T58_Sprite.tscn", "thrust": [],
		"props": {"Ship": {"position": Vector2(576, 420), "initial_velocity": Vector2(135, 0)}}, "expect": "FAIL(HEAT)", "frames": 501},
	{"name": "sprite_linger_ability_off", "scene": "T58_Sprite.tscn", "thrust": [], "ability_off": "Planet",
		"props": {"Ship": {"position": Vector2(576, 420), "initial_velocity": Vector2(135, 0)}}, "expect": "FAIL(TIMEOUT)", "frames": 7200},
	# 플라즈마 폭풍: 공전(바로 출발 = 근점에서 만남 / 3초 기다리면 통과), 고정(직진 충돌 / 보호막 통과 / 없애면 통과).
	{"name": "storm_orbit_hit", "scene": "T58_StormOrbit.tscn", "expect": "FAIL(STORM)", "frames": 105},
	{"name": "storm_orbit_gap", "scene": "T58_StormOrbit.tscn", "launch_frame": 180, "expect": "WIN", "frames": 378},
	{"name": "storm_fixed_hit", "scene": "T58_StormFixed.tscn", "expect": "FAIL(STORM)", "frames": 101},
	{"name": "storm_fixed_shield", "scene": "T58_StormFixed.tscn", "items": {"@shield": "shield"}, "expect": "WIN", "frames": 204},
	{"name": "storm_fixed_removed", "scene": "T58_StormFixed.tscn", "remove": "Storm", "expect": "WIN", "frames": 204},
	# T64 은하수 길(tools/stage_sim/t64.py, sim15). 그대로 타면 길 위 소행성과 만남 / 길 위에서 밀면 먼저 지나 출구 접선 방향 Goal /
	# 늦게 출발하면 소행성이 지난 뒤 / 보호막 통과 / 레일·소행성 없애면 길 안쪽 행성 중력에 휘어 맵 밖(길 위는 중력 없음).
	{"name": "rail_coast_asteroid", "scene": "T64_Rail.tscn", "thrust": [], "expect": "FAIL(HAZARD)", "frames": 250},
	{"name": "rail_thrust_ahead", "scene": "T64_Rail.tscn", "expect": "WIN", "frames": 281},
	{"name": "rail_late_launch", "scene": "T64_Rail.tscn", "thrust": [], "launch_frame": 120, "expect": "WIN", "frames": 593},
	{"name": "rail_shield_pass", "scene": "T64_Rail.tscn", "thrust": [], "items": {"@shield": "shield"}, "expect": "WIN", "frames": 473},
	{"name": "rail_removed", "scene": "T64_Rail.tscn", "thrust": [], "remove": ["MilkyWay", "Asteroid"], "expect": "FAIL(MAP_OUT)", "frames": 403},
	{"name": "rail_no_asteroid", "scene": "T64_Rail.tscn", "thrust": [], "remove": "Asteroid", "expect": "WIN", "frames": 473},
	# T65 지자기 폭풍(tools/stage_sim/t65.py, sim16). 초록(시계) 위상 = 아래로 휘어 Goal / 보라(반시계) = 위로 맵 밖 /
	# 한 주기 늦게 = 초록과 같은 길 / 통과 중 뒤집힘 / 능력 무효·폭풍 없앰 = 직진(장식 오로라는 물리 없음) 맵 밖.
	{"name": "geo_green_cw", "scene": "T65_GeoStorm.tscn", "expect": "WIN", "frames": 123},
	{"name": "geo_purple_ccw", "scene": "T65_GeoStorm.tscn", "launch_frame": 180, "expect": "FAIL(MAP_OUT)", "frames": 424},
	{"name": "geo_one_period_later", "scene": "T65_GeoStorm.tscn", "launch_frame": 360, "expect": "WIN", "frames": 483},
	{"name": "geo_flip_inside", "scene": "T65_GeoStorm.tscn", "launch_frame": 100, "expect": "FAIL(MAP_OUT)", "frames": 460},
	{"name": "geo_item_ability_off", "scene": "T65_GeoStorm.tscn", "items": {"GeoStorm": "ability_off"}, "expect": "FAIL(MAP_OUT)", "frames": 343},
	{"name": "geo_removed", "scene": "T65_GeoStorm.tscn", "remove": "GeoStorm", "expect": "FAIL(MAP_OUT)", "frames": 343},
	# T74 바람(tools/stage_sim/t74.py, sim17). 띠: 순풍 = 빨라져 일찍 / 맞바람 = 밀려 되돌아가 맵 밖 / 상한 200 = 늦게 / 옆바람(60°) = 오른쪽 아래로 맵 밖 /
	# 능력 무효 = 150 그대로. 금성: 시계(순풍) = 한 바퀴 실려 돈 뒤 Goal / 반시계·능력 무효 = 충돌 / 중력 제거 = 바람만 받아 먼저 Goal.
	{"name": "wind_belt_tail", "scene": "T74_Belt.tscn", "expect": "WIN", "frames": 183},
	{"name": "wind_belt_head", "scene": "T74_Belt.tscn", "props": {"WindBelt": {"rotation_degrees": 180.0}}, "expect": "FAIL(MAP_OUT)", "frames": 385},
	{"name": "wind_belt_cap", "scene": "T74_Belt.tscn", "props": {".": {"max_speed": 200.0}}, "expect": "WIN", "frames": 219},
	{"name": "wind_belt_cross", "scene": "T74_Belt.tscn", "props": {"WindBelt": {"rotation_degrees": 60.0}}, "expect": "FAIL(MAP_OUT)", "frames": 383},
	{"name": "wind_belt_ability_off", "scene": "T74_Belt.tscn", "items": {"WindBelt": "ability_off"}, "expect": "WIN", "frames": 267},
	{"name": "venus_cw", "scene": "T74_Venus.tscn", "expect": "WIN", "frames": 320},
	{"name": "venus_ccw", "scene": "T74_Venus.tscn", "props": {"Planet": {"spin": -1}}, "expect": "FAIL(PLANET_COLLISION)", "frames": 136},
	{"name": "venus_ability_off", "scene": "T74_Venus.tscn", "items": {"Planet": "ability_off"}, "expect": "FAIL(PLANET_COLLISION)", "frames": 138},
	{"name": "venus_gravity_off", "scene": "T74_Venus.tscn", "items": {"Planet": "gravity_off"}, "expect": "WIN", "frames": 218},
	# T76a 전파 돌풍(tools/stage_sim/t76a.py, sim18). pushes = 밀린 횟수. 출발 60 = 파면이 행성 오른쪽 위에서 잡아 위로 밀어 Goal /
	# 출발 120 = 파면이 비켜 가 아래 맵 밖 / 능력 무효 = 같은 아래 / 중력 제거(출발 90) = 직진하다 밀려 위로 맵 밖 / 상한 210 = 늦게 WIN /
	# 한 번만: 파면보다 빨리 달아나다 밀린 뒤 같은 파면에 또 따라잡혀도 안 밀려 되돌아와 충돌(기억이 없으면 두 번 밀려 맵 밖).
	{"name": "frb_push", "scene": "T76a_Frb.tscn", "expect": "WIN", "frames": 307, "pushes": 1},
	{"name": "frb_miss", "scene": "T76a_Frb.tscn", "launch_frame": 120, "expect": "FAIL(MAP_OUT)", "frames": 488, "pushes": 0},
	{"name": "frb_ability_off", "scene": "T76a_Frb.tscn", "items": {"Planet": "ability_off"}, "expect": "FAIL(MAP_OUT)", "frames": 428, "pushes": 0},
	{"name": "frb_gravity_off", "scene": "T76a_Frb.tscn", "launch_frame": 90, "items": {"Planet": "gravity_off"}, "expect": "FAIL(MAP_OUT)", "frames": 354, "pushes": 1},
	{"name": "frb_cap", "scene": "T76a_Frb.tscn", "props": {".": {"max_speed": 210.0}}, "expect": "WIN", "frames": 327, "pushes": 1},
	{"name": "frb_once", "scene": "T76a_Frb.tscn", "launch_frame": 4,
		"props": {"Ship": {"position": Vector2(646, 324), "initial_velocity": Vector2(300, 0)}}, "expect": "FAIL(PLANET_COLLISION)", "frames": 173, "pushes": 1},
	# T80 번개 제트 셋(tools/stage_sim/t80.py, sim19). jetf = 블루 빔 안 프레임(StageBase.jet_frames), locked = TGF 잠김 프레임.
	# 블루: 빔을 따라 바깥으로 → 밀려 영향권 탈출 Goal / 능력 무효·빔 반대쪽 = 되떨어져 충돌 / 중력 강화 = 빔을 받아도 충돌.
	{"name": "blue_push", "scene": "T80_Blue.tscn", "expect": "WIN", "frames": 270, "jetf": 19},
	{"name": "blue_ability_off", "scene": "T80_Blue.tscn", "items": {"Planet": "ability_off"}, "expect": "FAIL(PLANET_COLLISION)", "frames": 140, "jetf": 0},
	{"name": "blue_dir_back", "scene": "T80_Blue.tscn", "props": {"Planet": {"jet_dir_deg": 180.0}}, "expect": "FAIL(PLANET_COLLISION)", "frames": 140, "jetf": 0},
	{"name": "blue_gravity_up", "scene": "T80_Blue.tscn", "items": {"Planet": "gravity_up"}, "expect": "FAIL(PLANET_COLLISION)", "frames": 113},  # jetf 엔진 53 · 시뮬 52(빔 경계 float 차, 결과·프레임은 같음)
	# 자이언트: 출발 60 = 꺼진 빔 통과 / 120 = 켜진 빔 JET / 보호막·능력 무효 = 통과.
	{"name": "giant_off_pass", "scene": "T80_Giant.tscn", "expect": "WIN", "frames": 303},
	{"name": "giant_on_fail", "scene": "T80_Giant.tscn", "launch_frame": 120, "expect": "FAIL(JET)", "frames": 253},
	{"name": "giant_shield", "scene": "T80_Giant.tscn", "launch_frame": 120, "items": {"@shield": "shield"}, "expect": "WIN", "frames": 363},
	{"name": "giant_ability_off", "scene": "T80_Giant.tscn", "launch_frame": 120, "items": {"Planet": "ability_off"}, "expect": "WIN", "frames": 363},
	# TGF: 출발 60 = 섬광 전에 영역을 빠져나감 / 출발 0 = 섬광에 잠겨(71프레임) 되떨어짐 / 능력 무효 = WIN.
	{"name": "tgf_clear", "scene": "T80_Tgf.tscn", "expect": "WIN", "frames": 232, "locked": 0},
	{"name": "tgf_lock", "scene": "T80_Tgf.tscn", "launch_frame": 0, "thrust": [0, 400], "expect": "FAIL(PLANET_COLLISION)", "frames": 90, "locked": 71},
	{"name": "tgf_ability_off", "scene": "T80_Tgf.tscn", "launch_frame": 0, "thrust": [0, 400], "items": {"Planet": "ability_off"}, "expect": "WIN", "frames": 172, "locked": 0},
	# T85 피날레 구간(시뮬 없음, 직선 접근이라 손 계산: 진입 x > 472 → 방치 116·꾹 95, 지우면 행성에 조금 휜 직선 → 맵 밖): 진입 프레임 = WIN, 진입 뒤 경로 위 별은 안 먹음(star = 기대 별).
	# 꾹 + 행성을 경로 위로 옮겨도 같은 진입 WIN(입력·충돌 무시), 피날레 노드를 지우면 직선으로 맵 밖.
	{"name": "finale_entry_win", "scene": "T85_Finale.tscn", "expect": "WIN", "frames": 116, "star": false},
	{"name": "finale_ignores_input_hazard", "scene": "T85_Finale.tscn", "thrust": [30, 2000],
		"props": {"Planet": {"position": Vector2(920, 300)}}, "expect": "WIN", "frames": 95, "star": false},
	{"name": "finale_removed", "scene": "T85_Finale.tscn", "remove": "FinaleZone", "expect": "FAIL(MAP_OUT)", "frames": 354},
	# T91 마그네타(tools/stage_sim/t91.py, sim20). mgrf = 마그네타 영역 프레임(StageBase.mgr_frames), arrived = 피날레 Goal 도착.
	{"name": "mgr_ccw_bend", "scene": "T91_Magnetar.tscn", "expect": "WIN", "frames": 163, "mgrf": 22},
	{"name": "mgr_cw_crash", "scene": "T91_Magnetar.tscn", "props": {"Planet": {"spin": 1}}, "expect": "FAIL(PLANET_COLLISION)", "frames": 131, "mgrf": 10},  # mgrf 시뮬 9 + 1(몸 충돌은 엔진이 한 프레임 늦음 = 영역 한 프레임 더)
	{"name": "mgr_ability_off", "scene": "T91_Magnetar.tscn", "items": {"Planet": "ability_off"}, "expect": "FAIL(PLANET_COLLISION)", "frames": 134, "mgrf": 0},
	{"name": "mgr_gravity_up", "scene": "T91_Magnetar.tscn", "items": {"Planet": "gravity_up"}, "expect": "WIN", "frames": 169, "mgrf": 23},
	{"name": "mgr_gravity_off", "scene": "T91_Magnetar.tscn", "items": {"Planet": "gravity_off"}, "expect": "FAIL(MAP_OUT)", "frames": 226, "mgrf": 20},
	{"name": "sgr_between", "scene": "T91_Ring.tscn", "expect": "WIN", "frames": 270},
	{"name": "sgr_hit", "scene": "T91_Ring.tscn", "launch_frame": 240, "expect": "FAIL(SGR)", "frames": 316},
	{"name": "sgr_shield", "scene": "T91_Ring.tscn", "launch_frame": 240, "items": {"@shield": "shield"}, "expect": "WIN", "frames": 390},
	{"name": "sgr_ability_off", "scene": "T91_Ring.tscn", "launch_frame": 240, "items": {"Planet": "ability_off"}, "expect": "WIN", "frames": 390},
	# T96g 피날레 = 평소 구간(시뮬 sim24 표 tools/stage_sim/t96g.py obj): 진입은 속도 상한만 풀고 입력·실패·Goal은 평소대로(승리는 Goal에서만).
	# finage = 진입 프레임부터 결과까지. 마그네타 반대 돌기 = 피날레 안 행성 충돌(실패), 진입 뒤 추진이 먹힘(더 빨리 Goal, 연료 씀).
	{"name": "fin_mag_arrive", "scene": "T91_FinaleMag.tscn", "expect": "WIN", "frames": 156, "arrived": true, "finage": 85},
	{"name": "fin_mag_flip", "scene": "T91_FinaleMag.tscn", "props": {"Booster": {"spin": -1}}, "expect": "FAIL(PLANET_COLLISION)", "frames": 129, "arrived": false, "finage": 58},
	{"name": "fin_mag_thrust", "scene": "T91_FinaleMag.tscn", "thrust": [90, 150], "expect": "WIN", "frames": 146, "arrived": true, "finage": 75},
	# 피날레 길의 마그네타 SGR 링이 피날레 안에서 우주선을 지나면 실패(SGR, 피날레를 지워도 같은 프레임), 링 끄면(능력 무효) 서리가 돌며 Goal.
	{"name": "fin_ride_ring", "scene": "T96c_FinaleRide.tscn", "expect": "FAIL(SGR)", "frames": 108, "arrived": false, "finage": 37},
	{"name": "fin_ride_ring_off", "scene": "T96c_FinaleRide.tscn", "items": {"Mag": "ability_off"}, "expect": "WIN", "frames": 217, "arrived": true, "finage": 146},
	{"name": "fin_ride_removed", "scene": "T96c_FinaleRide.tscn", "remove": "FinaleZone", "expect": "FAIL(SGR)", "frames": 108},
	# T97 중력 렌즈(보이기만, 시뮬 없음): 렌즈가 있어도 지워도 결과·프레임이 같다(= T42 구름 테스트와 같은 길 217).
	# lensf = 그림이 어긋난 프레임(weight > 0), lensfull = 다 어긋난 프레임(weight = 1). 보이는 그림의 길 위 Goal은 안 닿는다(판정 = 실제 자리).
	{"name": "lens_same_path", "scene": "T97_Lens.tscn", "expect": "WIN", "frames": 217, "lensf": 65, "lensfull": 56},
	{"name": "lens_removed", "scene": "T97_Lens.tscn", "remove": "Lens", "expect": "WIN", "frames": 217},
	{"name": "lens_seen_goal_miss", "scene": "T97_Lens.tscn", "props": {"Goal": {"position": Vector2(650, 264)}}, "expect": "FAIL(MAP_OUT)", "frames": 294, "lensf": 65},
	{"name": "lens_seen_goal_removed", "scene": "T97_Lens.tscn", "remove": "Lens", "props": {"Goal": {"position": Vector2(650, 264)}}, "expect": "FAIL(MAP_OUT)", "frames": 294},
	# T96j 서리·열 상쇄(tools/stage_sim/t96j.py obj, sim25). 얼음 M·화염 M 가운데 선을 곧게 지남: 겹친 곳에서 둘 다 효과 없음 → WIN
	# (규칙 없는 sim24 = HEAT@430). steamf = 상쇄 프레임(StageBase.steam_frames). 화염 끔 = 서리에 붙잡혀 TIMEOUT.
	{"name": "steam_cancel", "scene": "T96j_Steam.tscn", "expect": "WIN", "frames": 283, "steamf": 13},
	{"name": "steam_ice_off", "scene": "T96j_Steam.tscn", "ability_off": "IcePlanet", "expect": "WIN", "frames": 283, "steamf": 0},
	{"name": "steam_fire_off", "scene": "T96j_Steam.tscn", "ability_off": "Planet", "expect": "FAIL(TIMEOUT)", "frames": 7200, "steamf": 0},
	# T136a 강화판 A(tools/stage_sim/t136a.py obj, sim34). T30_Fire·T30_Ice·T23_Reflector 배치에서 원본 → 강화판만 바꿈.
	# 능력 무효 = 원본 수준(T30·T23 줄과 같은 값: 187·235·270). 용암은 화염이 살려 보내던 빠른 통과(T30 121 WIN)도 HEAT.
	# 가속 반사판 상한: 스테이지 max_speed 250, 출발 밀기 60f면 튕긴 뒤 × 1.2가 250에서 잘림(peak 250).
	{"name": "lava_orbit_heat", "scene": "T136a_Lava.tscn", "expect": "FAIL(HEAT)", "frames": 127},
	{"name": "lava_ability_off", "scene": "T136a_Lava.tscn", "items": {"Planet": "ability_off"}, "expect": "FAIL(TIMEOUT)", "frames": 7200},  # INBOX 2026-12-22 09:20: 강화판 무효 = 능력 꺼짐
	{"name": "lava_fast_pass", "scene": "T136a_Lava.tscn", "thrust": [0, 90], "expect": "FAIL(HEAT)", "frames": 111},
	{"name": "ln2_drag", "scene": "T136a_Ln2.tscn", "expect": "FAIL(PLANET_COLLISION)", "frames": 161},
	{"name": "ln2_ability_off", "scene": "T136a_Ln2.tscn", "ability_off": "Planet", "expect": "WIN", "frames": 209},  # INBOX 2026-12-22 09:20: 강화판 무효 = 능력 꺼짐
	{"name": "boost_bounce", "scene": "T136a_Boost.tscn", "expect": "WIN", "frames": 245},
	{"name": "boost_ability_off", "scene": "T136a_Boost.tscn", "items": {"Reflector": "ability_off"}, "expect": "WIN", "frames": 270},
	{"name": "boost_cap", "scene": "T136a_Boost.tscn", "thrust": [0, 60], "expect": "WIN", "frames": 197},
	# T136b 강화판 B(tools/stage_sim/t136b.py obj, sim35). T23_Pulsar·T74_Belt·T58_Sun 배치에서 원본 → 강화판만 바꿈(노드 이름 그대로).
	{"name": "ms_pulsar_window", "scene": "T136b_MsPulsar.tscn", "expect": "FAIL(MAP_OUT)", "frames": 353},
	{"name": "ms_pulsar_launch0", "scene": "T136b_MsPulsar.tscn", "launch_frame": 0, "expect": "FAIL(MAP_OUT)", "frames": 493},
	{"name": "ms_pulsar_ability_off", "scene": "T136b_MsPulsar.tscn", "items": {"Pulsar": "ability_off"}, "expect": "WIN", "frames": 445},
	{"name": "solar_tail", "scene": "T136b_Solar.tscn", "expect": "WIN", "frames": 159},
	{"name": "solar_ability_off", "scene": "T136b_Solar.tscn", "items": {"WindBelt": "ability_off"}, "expect": "WIN", "frames": 267},  # INBOX 2026-12-22 09:20: 강화판 무효 = 능력 꺼짐
	{"name": "solar_cap", "scene": "T136b_Solar.tscn", "props": {".": {"max_speed": 200.0}}, "expect": "WIN", "frames": 218},
	{"name": "blue_giant_calm", "scene": "T136b_Giant.tscn", "expect": "FAIL(CORONA)", "frames": 64},
	{"name": "blue_giant_ability_off", "scene": "T136b_Giant.tscn", "items": {"Sun": "ability_off"}, "expect": "WIN", "frames": 174},
	{"name": "blue_giant_flare", "scene": "T136b_Giant.tscn", "launch_frame": 160, "expect": "FAIL(CORONA)", "frames": 241},
	# T141a 강화판 C(tools/stage_sim/t141a.py obj, sim36). 혜성 = 몸통 위를 지나는 꼬리, 초대질량 = 상한 600·틈 통과, 암흑 성운 = T42_Cloud 배치.
	{"name": "comet_tail", "scene": "T141a_Comet.tscn", "expect": "FAIL(COMET)", "frames": 130},
	{"name": "comet_late", "scene": "T141a_Comet.tscn", "launch_frame": 180, "expect": "WIN", "frames": 422},
	{"name": "comet_ability_off", "scene": "T141a_Comet.tscn", "items": {"Comet": "ability_off"}, "expect": "WIN", "frames": 242},
	{"name": "smbh_disk", "scene": "T141a_Smbh.tscn", "launch_frame": 0, "expect": "FAIL(DISK)", "frames": 82},
	{"name": "smbh_gap", "scene": "T141a_Smbh.tscn", "expect": "WIN", "frames": 181},
	{"name": "smbh_ability_off", "scene": "T141a_Smbh.tscn", "items": {"BlackHole": "ability_off"}, "expect": "FAIL(MAP_OUT)", "frames": 294},
	{"name": "nebula_hides", "scene": "T141a_Nebula.tscn", "expect": "WIN", "frames": 217, "hidden": 80},
	{"name": "nebula_late", "scene": "T141a_Nebula.tscn", "launch_frame": 120, "expect": "WIN", "frames": 309, "hidden": 67},
	{"name": "nebula_ability_off", "scene": "T141a_Nebula.tscn", "items": {"Cloud": "ability_off"}, "expect": "WIN", "frames": 217, "hidden": 0},  # INBOX 2026-12-22 09:20: 강화판 무효 = 능력 꺼짐(숨김 없음)
	# T141b 강화판 D(tools/stage_sim/t141b.py obj, sim37). 반복 FRB = T76a 배치, 캐링턴 = T65 배치, 허리케인 = 고정 r 40(우주선 y 390 / 290).
	{"name": "frb_rep_push", "scene": "T141b_FrbRep.tscn", "launch_frame": 60, "expect": "WIN", "frames": 307, "pushes": 1},
	{"name": "frb_rep_second", "scene": "T141b_FrbRep.tscn", "launch_frame": 140, "expect": "FAIL(MAP_OUT)", "frames": 415, "pushes": 1},
	{"name": "frb_rep_ability_off", "scene": "T141b_FrbRep.tscn", "launch_frame": 140, "items": {"Planet": "ability_off"}, "expect": "FAIL(MAP_OUT)", "frames": 508, "pushes": 0},
	{"name": "carrington_flip", "scene": "T141b_Carrington.tscn", "expect": "FAIL(MAP_OUT)", "frames": 360},
	{"name": "carrington_window", "scene": "T141b_Carrington.tscn", "launch_frame": 110, "expect": "WIN", "frames": 246},
	{"name": "carrington_ability_off", "scene": "T141b_Carrington.tscn", "items": {"GeoStorm": "ability_off"}, "expect": "FAIL(MAP_OUT)", "frames": 343},  # INBOX 2026-12-22 09:20: 강화판 무효 = 능력 꺼짐
	{"name": "hurricane_hit", "scene": "T141b_Hurricane.tscn", "expect": "FAIL(STORM)", "frames": 137},
	{"name": "hurricane_ring", "scene": "T141b_Hurricane.tscn", "props": {"Ship": {"position": Vector2(110, 290)}}, "expect": "FAIL(MAP_OUT)", "frames": 273},
	{"name": "hurricane_cw", "scene": "T141b_Hurricane.tscn", "props": {"Hurricane": {"spin": 1}}, "expect": "FAIL(MAP_OUT)", "frames": 313},
	{"name": "hurricane_ability_off", "scene": "T141b_Hurricane.tscn", "items": {"Hurricane": "ability_off"}, "expect": "FAIL(MAP_OUT)", "frames": 360},
	# T145a 강화판 E(tools/stage_sim/t145a.py obj, sim38). T80 배치 + strong. 블루: v0 300(원본은 되떨어져 충돌) · y 347(원본 빔 밖, 강화 반폭 26 안).
	# 초거대: 출발 60 = 꺼진 기둥 통과(원본과 같음) / y 170 출발 120 = 원본 빔 끝 위지만 × 1.3 기둥에 JET. TGF: 출발 216 = 원본 영역 밖, 넓은 영역에 잠겨 충돌.
	{"name": "blue_strong_push", "scene": "T145a_BlueStrong.tscn", "expect": "WIN", "frames": 197, "jetf": 50},
	{"name": "blue_strong_wide", "scene": "T145a_BlueStrong.tscn", "props": {"Ship": {"position": Vector2(460, 347)}}, "expect": "FAIL(MAP_OUT)", "frames": 262, "jetf": 43},
	{"name": "blue_strong_ability_off", "scene": "T145a_BlueStrong.tscn", "items": {"Planet": "ability_off"}, "expect": "FAIL(PLANET_COLLISION)", "frames": 95, "jetf": 0},  # INBOX 2026-12-22 09:20: 강화판 무효 = 능력 꺼짐
	{"name": "super_off_pass", "scene": "T145a_Super.tscn", "expect": "WIN", "frames": 303},
	{"name": "super_reach", "scene": "T145a_Super.tscn", "launch_frame": 120, "props": {"Ship": {"position": Vector2(110, 170)}}, "expect": "FAIL(JET)", "frames": 250},
	{"name": "super_shield", "scene": "T145a_Super.tscn", "launch_frame": 120, "props": {"Ship": {"position": Vector2(110, 170)}}, "items": {"@shield": "shield"}, "expect": "FAIL(MAP_OUT)", "frames": 480},
	{"name": "super_ability_off", "scene": "T145a_Super.tscn", "launch_frame": 120, "props": {"Ship": {"position": Vector2(110, 170)}}, "items": {"Planet": "ability_off"}, "expect": "FAIL(MAP_OUT)", "frames": 480},
	{"name": "tgf_strong_lock", "scene": "T145a_TgfStrong.tscn", "launch_frame": 0, "thrust": [0, 400], "expect": "FAIL(PLANET_COLLISION)", "frames": 91, "locked": 91},  # 충돌 프레임까지 잠김(시뮬 90)
	{"name": "tgf_strong_wide", "scene": "T145a_TgfStrong.tscn", "launch_frame": 216, "thrust": [216, 616], "expect": "FAIL(PLANET_COLLISION)", "frames": 366, "locked": 126},  # 같은 이유(시뮬 125)
	{"name": "tgf_strong_ability_off", "scene": "T145a_TgfStrong.tscn", "launch_frame": 216, "thrust": [216, 616], "items": {"Planet": "ability_off"}, "expect": "WIN", "frames": 388, "locked": 0},
	# T145b 강화판 F(tools/stage_sim/t145b.py obj, sim39). 거대 요정 = T58 배치(열 × 2 → 원본 해법이 HEAT, 머무르면 넓은 부채꼴에 일찍 HEAT),
	# 거대 플레어 = T91 Ring 배치 + 위상 10초(출발 무렵이 셋째 차례 = 거대 링 FLARE, 출발 120 = 지나간 뒤), 자기꼬리 = T42 배치 + 꼬리 −90°(y 200: 원 밖을 꼬리가 감아 충돌).
	{"name": "sprite_giant_refuel", "scene": "T145b_SpriteGiant.tscn", "expect": "FAIL(HEAT)", "frames": 187},
	{"name": "sprite_giant_linger", "scene": "T145b_SpriteGiant.tscn", "thrust": [],
		"props": {"Ship": {"position": Vector2(576, 420), "initial_velocity": Vector2(135, 0)}}, "expect": "FAIL(HEAT)", "frames": 62},
	{"name": "sprite_giant_ability_off", "scene": "T145b_SpriteGiant.tscn", "items": {"Planet": "ability_off"}, "expect": "FAIL(MAP_OUT)", "frames": 524},  # INBOX 2026-12-22 09:20: 강화판 무효 = 능력 꺼짐
	{"name": "flare_hit", "scene": "T145b_Flare.tscn", "expect": "FAIL(FLARE)", "frames": 25},
	{"name": "flare_after", "scene": "T145b_Flare.tscn", "launch_frame": 120, "expect": "WIN", "frames": 270},
	{"name": "flare_shield", "scene": "T145b_Flare.tscn", "items": {"@shield": "shield"}, "expect": "WIN", "frames": 150},
	{"name": "flare_ability_off", "scene": "T145b_Flare.tscn", "items": {"Planet": "ability_off"}, "expect": "WIN", "frames": 150},
	{"name": "magtail_catch", "scene": "T145b_Magtail.tscn", "expect": "FAIL(PLANET_COLLISION)", "frames": 165},
	{"name": "magtail_ability_off", "scene": "T145b_Magtail.tscn", "items": {"Planet": "ability_off"}, "expect": "FAIL(MAP_OUT)", "frames": 359},
	{"name": "magtail_side", "scene": "T145b_Magtail.tscn", "props": {"Ship": {"position": Vector2(110, 250)}, "Planet": {"tail_dir_deg": 0.0}}, "expect": "WIN", "frames": 235},
	# T145c 강화판 G(tools/stage_sim/t145c.py obj, sim40). 불안정 웜홀 = 중력원 없는 직선: 입구(400,324) → 출구 A(700,150) = Goal / B(700,500) = 맵 밖.
	# 출발 0 = A 차례, 60 = B 차례, 능력 무효 = A 고정, 44·45 = 바뀌는 경계(엔진 frame = 시뮬 f + WSEL 0 — 경계가 시뮬과 같음; 결과 프레임은 다섯 줄 모두 시뮬 − 1, 갈래와 무관). 강화 테서랙트 = T126a 줄 + Room.strong(칠만 — 결과 같아야).
	{"name": "unstable_a", "scene": "T145c_Unstable.tscn", "expect": "WIN", "frames": 132},
	{"name": "unstable_b", "scene": "T145c_Unstable.tscn", "launch_frame": 60, "expect": "FAIL(MAP_OUT)", "frames": 304},
	{"name": "unstable_ability_off", "scene": "T145c_Unstable.tscn", "launch_frame": 60, "items": {"In": "ability_off"}, "expect": "WIN", "frames": 192},
	{"name": "unstable_edge_a", "scene": "T145c_Unstable.tscn", "launch_frame": 44, "expect": "WIN", "frames": 176},
	{"name": "unstable_edge_b", "scene": "T145c_Unstable.tscn", "launch_frame": 45, "expect": "FAIL(MAP_OUT)", "frames": 289},
	{"name": "tess_strong_answer", "scene": "T126a_Tess.tscn", "props": {"Room": {"strong": true}}, "expect": "WIN", "frames": 179, "point": 0},
	{"name": "tess_strong_p1", "scene": "T126a_Tess.tscn", "props": {"Room": {"strong": true}}, "tess": {"launch_frame": 0, "thrust": [254, 264]}, "expect": "FAIL(MAP_OUT)", "frames": 313, "point": 1},
	{"name": "tess_strong_force_p2", "scene": "T126a_Tess.tscn", "props": {"Room": {"strong": true}}, "force_point": 2, "expect": "FAIL(MAP_OUT)", "frames": 350, "point": 2},
	# T151b 강화판 I(tools/stage_sim/t151b.py obj, sim42). 확산 봉인탄 = T110a 배치, 사거리 끝 (448,480)이 길에서 60px(원본이면 안 맞음). 출발 60 = 터진 뒤 지나감.
	# 강화 설치탄 = T118b 배치(착탄 점 (576,400)): 자기꼬리(꼬리 60°)·태양풍 띠·허리케인. storm_ring = 고리(88)만 스침. 능력 무효 = 원본 설치물.
	# 아인슈타인 링 = T97 배치(물리는 그대로 217): ringf = 상이 둘이던 프레임.
	{"name": "burst_hit", "scene": "T151b_Burst.tscn", "expect": "WIN", "frames": 189, "seals": 1, "locked": 90},
	{"name": "burst_late", "scene": "T151b_Burst.tscn", "launch_frame": 60, "thrust": [60, 460], "expect": "WIN", "frames": 224, "seals": 0, "locked": 0},
	{"name": "burst_shield", "scene": "T151b_Burst.tscn", "items": {"@shield": "shield"}, "expect": "WIN", "frames": 164, "seals": 0, "locked": 0},
	{"name": "burst_ability_off", "scene": "T151b_Burst.tscn", "items": {"Turret": "ability_off"}, "expect": "WIN", "frames": 164, "seals": 0, "locked": 0},
	{"name": "burst_direct", "scene": "T151b_Burst.tscn", "props": {"Turret": {"reach": 400.0}}, "expect": "WIN", "frames": 183, "seals": 1, "locked": 90},
	{"name": "burst_direct_off", "scene": "T151b_Burst.tscn", "props": {"Turret": {"reach": 400.0}}, "items": {"Turret": "ability_off"}, "expect": "WIN", "frames": 164, "seals": 0, "locked": 0},  # INBOX 2026-12-22 09:20: 강화판 무효 = 능력 꺼짐
	{"name": "depS_mag_on", "scene": "T151b_DepMag.tscn", "expect": "WIN", "frames": 150},
	{"name": "depS_mag_late", "scene": "T151b_DepMag.tscn", "launch_frame": 300, "expect": "FAIL(MAP_OUT)", "frames": 590},
	{"name": "depS_mag_ability_off", "scene": "T151b_DepMag.tscn", "items": {"Turret": "ability_off"}, "expect": "FAIL(MAP_OUT)", "frames": 290},  # INBOX 2026-12-22 09:20: 강화판 무효 = 능력 꺼짐
	{"name": "depS_wind_on", "scene": "T151b_DepWind.tscn", "expect": "WIN", "frames": 202},
	{"name": "depS_wind_late", "scene": "T151b_DepWind.tscn", "launch_frame": 300, "expect": "FAIL(MAP_OUT)", "frames": 590},
	{"name": "depS_wind_ability_off", "scene": "T151b_DepWind.tscn", "items": {"Turret": "ability_off"}, "expect": "FAIL(MAP_OUT)", "frames": 290},
	{"name": "depS_storm_on", "scene": "T151b_DepStorm.tscn", "expect": "FAIL(STORM)", "frames": 93},
	{"name": "depS_storm_late", "scene": "T151b_DepStorm.tscn", "launch_frame": 300, "expect": "WIN", "frames": 515},
	{"name": "depS_storm_ability_off", "scene": "T151b_DepStorm.tscn", "items": {"Turret": "ability_off"}, "expect": "WIN", "frames": 215},  # INBOX 2026-12-22 09:20: 강화판 무효 = 능력 꺼짐
	{"name": "depS_storm_shield", "scene": "T151b_DepStorm.tscn", "items": {"@shield": "shield"}, "expect": "FAIL(MAP_OUT)", "frames": 239},
	{"name": "depS_storm_ring", "scene": "T151b_DepStorm.tscn", "props": {"Ship": {"position": Vector2(150, 320)}}, "expect": "FAIL(MAP_OUT)", "frames": 306},
	{"name": "depS_storm_ring_off", "scene": "T151b_DepStorm.tscn", "props": {"Ship": {"position": Vector2(150, 320)}}, "items": {"Turret": "ability_off"}, "expect": "FAIL(MAP_OUT)", "frames": 290},
	{"name": "depS_mag_ends_inside", "scene": "T151b_DepMag.tscn", "launch_frame": 210, "expect": "FAIL(MAP_OUT)", "frames": 524},
	{"name": "ring_two", "scene": "T151b_Ring.tscn", "expect": "WIN", "frames": 217, "lensf": 63, "lensfull": 53, "ringf": 63},
	{"name": "ring_ability_off", "scene": "T151b_Ring.tscn", "items": {"Lens": "ability_off"}, "expect": "WIN", "frames": 217, "lensf": 63, "lensfull": 53, "ringf": 0},
	# T151a 강화판 H(tools/stage_sim/t151a.py obj, sim41). 연사 = T110a 레이저 배치(발사 60~79·100~119·140~159): 출발 0 = 첫 틈, 20 = 둘째 발, 60 = 셋째 발, 90 = 셋째 발 뒤,
	# 능력 무효 = 원본 30f 한 번(20 통과·0 걸림). 역중력건 = T118a 배치(×−0.8 = 밀려 올라가 Goal, 무효 = 원본 ×0.5 = gun_down 줄과 같은 291). 극저온 = T110b 배치(멈춤 45 + 서리로 느려짐,
	# 무효 = freeze_hit 줄과 같은 302, 용암 열과 겹친 서리 = 김 15프레임).
	{"name": "rapid_gap_pass", "scene": "T151a_Rapid.tscn", "expect": "WIN", "frames": 197},
	{"name": "rapid_second", "scene": "T151a_Rapid.tscn", "launch_frame": 20, "expect": "FAIL(LASER)", "frames": 106},
	{"name": "rapid_third", "scene": "T151a_Rapid.tscn", "launch_frame": 60, "expect": "FAIL(LASER)", "frames": 146},
	{"name": "rapid_after", "scene": "T151a_Rapid.tscn", "launch_frame": 90, "expect": "WIN", "frames": 287},
	{"name": "rapid_shield", "scene": "T151a_Rapid.tscn", "launch_frame": 20, "items": {"@shield": "shield"}, "expect": "WIN", "frames": 217},
	{"name": "rapid_ability_off", "scene": "T151a_Rapid.tscn", "launch_frame": 20, "items": {"Turret": "ability_off"}, "expect": "WIN", "frames": 217},
	{"name": "rapid_off_first", "scene": "T151a_Rapid.tscn", "items": {"Turret": "ability_off"}, "expect": "WIN", "frames": 197},  # INBOX 2026-12-22 09:20: 강화판 무효 = 능력 꺼짐
	{"name": "gunrev_push", "scene": "T151a_GunRev.tscn", "expect": "WIN", "frames": 190, "gunf": 120},
	{"name": "gunrev_ability_off", "scene": "T151a_GunRev.tscn", "items": {"Turret": "ability_off"}, "expect": "FAIL(MAP_OUT)", "frames": 303, "gunf": 0},  # INBOX 2026-12-22 09:20: 강화판 무효 = 능력 꺼짐
	{"name": "gunrev_missed", "scene": "T151a_GunRev.tscn", "launch_frame": 240, "expect": "FAIL(MAP_OUT)", "frames": 543, "gunf": 10},
	{"name": "gunrev_item", "scene": "T151a_GunRev.tscn", "items": {"Planet": "gravity_invert"}, "expect": "FAIL(MAP_OUT)", "frames": 296, "gunf": 180},
	{"name": "cryo_hit", "scene": "T151a_Cryo.tscn", "remove": "Lava", "launch_frame": 30, "expect": "WIN", "frames": 370, "freezes": 1, "frozen": 45},
	{"name": "cryo_dodge", "scene": "T151a_Cryo.tscn", "remove": "Lava", "expect": "WIN", "frames": 242, "freezes": 0, "frozen": 0},
	{"name": "cryo_shield", "scene": "T151a_Cryo.tscn", "remove": "Lava", "launch_frame": 30, "items": {"@shield": "shield"}, "expect": "WIN", "frames": 272, "freezes": 0, "frozen": 0},
	{"name": "cryo_ability_off", "scene": "T151a_Cryo.tscn", "remove": "Lava", "launch_frame": 30, "items": {"Turret": "ability_off"}, "expect": "WIN", "frames": 272, "freezes": 0, "frozen": 0},  # INBOX 2026-12-22 09:20: 강화판 무효 = 능력 꺼짐
	{"name": "cryo_steam", "scene": "T151a_Cryo.tscn", "launch_frame": 30, "expect": "FAIL(HEAT)", "frames": 204, "freezes": 1, "frozen": 45, "steamf": 15},
	# T110a 레이저 포대·추진 봉인탄(tools/stage_sim/t110a.py obj, sim28). 레이저: 빔 x=500 위상 0(발사 60~89), 출발 60 = 꺼진 뒤 지남, 0 = 켜진 빔 LASER,
	# 보호막·능력 무효 = 통과, 포대를 길 위로 = 몸체 HAZARD, 씬의 FinaleZone(빔 앞) = 진입 뒤 포대가 멈춰 통과(나머지 줄은 FinaleZone을 지움).
	# 봉인탄: 출발 0 = 탄에 맞아 60프레임 잠김(늦게 Goal), 100 = 탄이 먼저 지나감, 보호막 = 보호막이 대신 깨짐, 능력 무효 = 안 쏨. seals = StageBase.seal_hits.
	{"name": "laser_off_pass", "scene": "T110a_Laser.tscn", "remove": "FinaleZone", "expect": "WIN", "frames": 257},
	{"name": "laser_on_fail", "scene": "T110a_Laser.tscn", "remove": "FinaleZone", "launch_frame": 0, "expect": "FAIL(LASER)", "frames": 86},
	{"name": "laser_shield", "scene": "T110a_Laser.tscn", "remove": "FinaleZone", "launch_frame": 0, "items": {"@shield": "shield"}, "expect": "WIN", "frames": 197},
	{"name": "laser_ability_off", "scene": "T110a_Laser.tscn", "remove": "FinaleZone", "launch_frame": 0, "items": {"Turret": "ability_off"}, "expect": "WIN", "frames": 197},
	{"name": "laser_body_hit", "scene": "T110a_Laser.tscn", "remove": "FinaleZone", "props": {"Turret": {"position": Vector2(500, 330)}}, "expect": "FAIL(HAZARD)", "frames": 140},
	{"name": "laser_finale_stops", "scene": "T110a_Laser.tscn", "launch_frame": 0, "expect": "WIN", "frames": 197, "arrived": true},
	{"name": "shell_hit_lock", "scene": "T110a_Shell.tscn", "launch_frame": 0, "expect": "WIN", "frames": 178, "locked": 60, "seals": 1},
	{"name": "shell_dodge", "scene": "T110a_Shell.tscn", "launch_frame": 100, "thrust": [100, 500], "expect": "WIN", "frames": 264, "locked": 0, "seals": 0},
	{"name": "shell_shield", "scene": "T110a_Shell.tscn", "launch_frame": 0, "items": {"@shield": "shield"}, "expect": "WIN", "frames": 164, "locked": 0, "seals": 0},
	{"name": "shell_ability_off", "scene": "T110a_Shell.tscn", "launch_frame": 0, "items": {"Turret": "ability_off"}, "expect": "WIN", "frames": 164, "locked": 0, "seals": 0},
	# T110b 빙결탄·아군 급유선(tools/stage_sim/t110b.py obj, sim29). 빙결: 출발 30 = 탄에 맞아 30프레임 멈춤(늦게 Goal), 0 = 먼저 지나감,
	# 보호막 = 대신 깨짐, 능력 무효 = 안 쏨. Laser(위상 70f)를 두면 맞아 늦은 쪽만 빔에 걸림. 급유: 출발 20 = 캡슐을 잡아 연료 +0.25초 더 밀어 출발 뒤 185프레임에 Goal, 0 = 놓쳐 198프레임.
	{"name": "freeze_hit", "scene": "T110b_Freeze.tscn", "remove": "Laser", "launch_frame": 30, "expect": "WIN", "frames": 302, "freezes": 1, "frozen": 30},
	{"name": "freeze_dodge", "scene": "T110b_Freeze.tscn", "remove": "Laser", "expect": "WIN", "frames": 242, "freezes": 0, "frozen": 0},
	{"name": "freeze_shield", "scene": "T110b_Freeze.tscn", "remove": "Laser", "launch_frame": 30, "items": {"@shield": "shield"}, "expect": "WIN", "frames": 272, "freezes": 0, "frozen": 0},
	{"name": "freeze_ability_off", "scene": "T110b_Freeze.tscn", "remove": "Laser", "launch_frame": 30, "items": {"Turret": "ability_off"}, "expect": "WIN", "frames": 272, "freezes": 0, "frozen": 0},
	{"name": "freeze_late_laser", "scene": "T110b_Freeze.tscn", "launch_frame": 30, "expect": "FAIL(LASER)", "frames": 236, "freezes": 1, "frozen": 30},
	{"name": "freeze_dodge_laser", "scene": "T110b_Freeze.tscn", "expect": "WIN", "frames": 242, "freezes": 0, "frozen": 0},
	{"name": "cap_catch", "scene": "T110b_Tanker.tscn", "expect": "WIN", "frames": 205, "caps": 1},
	{"name": "cap_miss", "scene": "T110b_Tanker.tscn", "launch_frame": 0, "thrust": [0, 400], "expect": "WIN", "frames": 198, "caps": 0},
	# T118a 구조 캡슐·중력건(tools/stage_sim/t118a.py obj, sim30). 구조: 출발 0 = 프레임 91에 잡아 끌며(추진 ×0.75) Goal(rescued),
	# 120 = 늦게 잡음, 200 = 캡슐이 이미 아래로 지나감, drift_len 10 = 프레임 50에 잃음. towf = 잡은 프레임(StageBase.tow_frame).
	{"name": "rescue_pick", "scene": "T118a_Rescue.tscn", "expect": "WIN", "frames": 179, "towf": 91, "rescued": true},
	{"name": "rescue_late_pick", "scene": "T118a_Rescue.tscn", "launch_frame": 120, "thrust": [120, 520], "expect": "WIN", "frames": 299, "towf": 212, "rescued": true},
	{"name": "rescue_miss", "scene": "T118a_Rescue.tscn", "launch_frame": 200, "thrust": [200, 600], "expect": "WIN", "frames": 376, "towf": -1, "rescued": false},
	{"name": "rescue_lost", "scene": "T118a_Rescue.tscn", "props": {"Capsule": {"drift_len": 10.0}}, "expect": "WIN", "frames": 176, "towf": -1, "rescued": false},
	# 중력건: 출발 0 = 강화 창 안에 지나 더 휘어 Goal / 능력 무효·약화(gun_up false)·출발 240(창 밖)·행성 약화 아이템(×0.5 × 건 ×1.5 = ×0.75) = 맵 밖. gunf = 건 효과 중 중력 프레임.
	{"name": "gun_up_bend", "scene": "T118a_Gun.tscn", "expect": "WIN", "frames": 211, "gunf": 141},
	{"name": "gun_ability_off", "scene": "T118a_Gun.tscn", "items": {"Turret": "ability_off"}, "expect": "FAIL(MAP_OUT)", "frames": 303, "gunf": 0},
	{"name": "gun_down", "scene": "T118a_Gun.tscn", "props": {"Turret": {"gun_up": false}}, "expect": "FAIL(MAP_OUT)", "frames": 291, "gunf": 180},
	{"name": "gun_window_missed", "scene": "T118a_Gun.tscn", "launch_frame": 240, "expect": "FAIL(MAP_OUT)", "frames": 543, "gunf": 10},
	{"name": "gun_item_down", "scene": "T118a_Gun.tscn", "items": {"Planet": "gravity_down"}, "expect": "FAIL(MAP_OUT)", "frames": 295, "gunf": 180},
	# T118b 기믹 설치탄(tools/stage_sim/t118b.py obj, sim31): 착탄 점 (576,400)에 나이 73~312 동안 Payload가 켜짐(period 480).
	# 출발 0 = 켜진 기믹을 지남(자기장 꺾임·바람 밀림 → Goal, 폭풍 STORM) / 300 = 꺼진 뒤 직진 / 210(자기장) = 안에서 꺼져 덜 꺾임.
	{"name": "dep_mag_on", "scene": "T118b_Mag.tscn", "expect": "WIN", "frames": 141},
	{"name": "dep_mag_late", "scene": "T118b_Mag.tscn", "launch_frame": 300, "expect": "FAIL(MAP_OUT)", "frames": 590},
	{"name": "dep_mag_ends_inside", "scene": "T118b_Mag.tscn", "launch_frame": 210, "expect": "FAIL(MAP_OUT)", "frames": 515},
	{"name": "dep_mag_ability_off", "scene": "T118b_Mag.tscn", "items": {"Turret": "ability_off"}, "expect": "FAIL(MAP_OUT)", "frames": 290},
	{"name": "dep_wind_on", "scene": "T118b_Wind.tscn", "expect": "WIN", "frames": 201},
	{"name": "dep_wind_late", "scene": "T118b_Wind.tscn", "launch_frame": 300, "expect": "FAIL(MAP_OUT)", "frames": 590},
	{"name": "dep_wind_ability_off", "scene": "T118b_Wind.tscn", "items": {"Turret": "ability_off"}, "expect": "FAIL(MAP_OUT)", "frames": 290},
	{"name": "dep_storm_on", "scene": "T118b_Storm.tscn", "expect": "FAIL(STORM)", "frames": 96},
	{"name": "dep_storm_late", "scene": "T118b_Storm.tscn", "launch_frame": 300, "expect": "WIN", "frames": 515},
	{"name": "dep_storm_ability_off", "scene": "T118b_Storm.tscn", "items": {"Turret": "ability_off"}, "expect": "WIN", "frames": 215},
	{"name": "dep_storm_shield", "scene": "T118b_Storm.tscn", "items": {"@shield": "shield"}, "expect": "WIN", "frames": 215},
	# T126a 테서랙트(엔진 헤드리스 훑기, 시뮬 sim32는 T126b): 출발 0 → 주황 블랙홀 코어(255) → 방 진입(120,324)·(150,0).
	# 방(프레임 254부터)에서 밀기 길이로 포인트를 고름: 90f = P0 반사판(답) → 본 맵 2 해법 [0,60] 반사돼 Goal / 10f = P1 행성 S / 45f = P2 바람 띠 → 같은 해법 맵 밖.
	# force_point = 방을 건너뛰고 본 맵 2(ReplayRunner WRONGk와 같은 길). 방에서 안 밀면 행성 둘레를 돌기만 함(포인트 없음).
	{"name": "tess_answer", "scene": "T126a_Tess.tscn", "expect": "WIN", "frames": 179, "point": 0},
	{"name": "tess_short_p1", "scene": "T126a_Tess.tscn", "tess": {"launch_frame": 0, "thrust": [254, 264]}, "expect": "FAIL(MAP_OUT)", "frames": 313, "point": 1},
	{"name": "tess_mid_p2", "scene": "T126a_Tess.tscn", "tess": {"launch_frame": 0, "thrust": [254, 299]}, "expect": "FAIL(MAP_OUT)", "frames": 350, "point": 2},
	{"name": "tess_force_p0", "scene": "T126a_Tess.tscn", "force_point": 0, "expect": "WIN", "frames": 179, "point": 0},
	{"name": "tess_force_p1", "scene": "T126a_Tess.tscn", "force_point": 1, "expect": "FAIL(MAP_OUT)", "frames": 313, "point": 1},
	{"name": "tess_force_p2", "scene": "T126a_Tess.tscn", "force_point": 2, "expect": "FAIL(MAP_OUT)", "frames": 350, "point": 2},
	{"name": "tess_room_idle", "scene": "T126a_Tess.tscn", "tess": {"launch_frame": 0, "thrust": []}, "expect": "FAIL(TIMEOUT)", "frames": 7200, "point": -1},
	# T157 이중 테서랙트(sim43 t157.py obj와 같은 값): MAIN1 코어 262(INBOX 12-27 15:22 뒤 문 B 중력이 층 1에 있음, 전에는 254) → 방 A(T126a 방) 밀기 90f = a0 반사판 → MAIN2 반사판이 위로 꺾어
	# 방 B 문(코어 265) → 방 B(번호 돌림: 밀기 90f = b2 반사판, 10f = b0, 45f = b1) → MAIN3 [0,60] 반사판 둘로 Goal. point = 조합(a×3+b).
	# force_point = 조합 번호(9개 중 답 2만 WIN = ReplayRunner WRONGk와 같은 길).
	{"name": "tess2_answer", "scene": "T157_Tess2.tscn", "expect": "WIN", "frames": 300, "point": 2},
	{"name": "tess2_a0_b1", "scene": "T157_Tess2.tscn", "tess_b": {"launch_frame": 0, "thrust": [265, 310]}, "expect": "FAIL(MAP_OUT)", "frames": 282, "point": 1},
	{"name": "tess2_a0_b0", "scene": "T157_Tess2.tscn", "tess_b": {"launch_frame": 0, "thrust": [265, 275]}, "expect": "FAIL(MAP_OUT)", "frames": 285, "point": 0},
	{"name": "tess2_a1_b2", "scene": "T157_Tess2.tscn", "tess": {"launch_frame": 0, "thrust": [262, 272]}, "expect": "FAIL(MAP_OUT)", "frames": 313, "point": 5},
	{"name": "tess2_a2_b2", "scene": "T157_Tess2.tscn", "tess": {"launch_frame": 0, "thrust": [254, 299]}, "expect": "FAIL(MAP_OUT)", "frames": 350, "point": 8},
	{"name": "tess2_room_b_idle", "scene": "T157_Tess2.tscn", "tess_b": {"launch_frame": 0, "thrust": []}, "expect": "FAIL(TIMEOUT)", "frames": 7200, "point": -1},
	{"name": "tess2_force_0", "scene": "T157_Tess2.tscn", "force_point": 0, "expect": "FAIL(MAP_OUT)", "frames": 285, "point": 0},
	{"name": "tess2_force_1", "scene": "T157_Tess2.tscn", "force_point": 1, "expect": "FAIL(MAP_OUT)", "frames": 282, "point": 1},
	{"name": "tess2_force_2", "scene": "T157_Tess2.tscn", "force_point": 2, "expect": "WIN", "frames": 300, "point": 2},
	# INBOX 2026-12-27 15:22 방 순서 자유: 두 문의 room_id를 바꿔 같은 입력이 방 B 먼저(층 1) → 방 A(층 2)로 간다. 층 1부터 두 문 다 열림 ·
	# 포인트는 방 번호 칸에 적힘(rev = 방 B 90f b2 → 방 A 90f a0 = 조합 2 WIN) · rev_b0 = 방 B 10f b0 → 층 2 행성 B로 남은 문 못 닿음. 수치 = 엔진 훑기.
	{"name": "tess2_rev", "scene": "T157_Tess2.tscn", "props": {"OrangeHole": {"room_id": 1}, "OrangeHoleB": {"room_id": 0}}, "expect": "WIN", "frames": 300, "point": 2},
	{"name": "tess2_rev_b0", "scene": "T157_Tess2.tscn", "props": {"OrangeHole": {"room_id": 1}, "OrangeHoleB": {"room_id": 0}}, "tess": {"launch_frame": 0, "thrust": [262, 272]}, "expect": "FAIL(MAP_OUT)", "frames": 406, "point": -1},
	{"name": "tess2_force_3", "scene": "T157_Tess2.tscn", "force_point": 3, "expect": "FAIL(MAP_OUT)", "frames": 371, "point": 3},
	{"name": "tess2_force_4", "scene": "T157_Tess2.tscn", "force_point": 4, "expect": "FAIL(MAP_OUT)", "frames": 313, "point": 4},
	{"name": "tess2_force_5", "scene": "T157_Tess2.tscn", "force_point": 5, "expect": "FAIL(MAP_OUT)", "frames": 313, "point": 5},
	{"name": "tess2_force_6", "scene": "T157_Tess2.tscn", "force_point": 6, "expect": "FAIL(MAP_OUT)", "frames": 354, "point": 6},
	{"name": "tess2_force_7", "scene": "T157_Tess2.tscn", "force_point": 7, "expect": "FAIL(MAP_OUT)", "frames": 350, "point": 7},
	{"name": "tess2_force_8", "scene": "T157_Tess2.tscn", "force_point": 8, "expect": "FAIL(MAP_OUT)", "frames": 350, "point": 8},
	# T161a 붕괴 블랙홀(tools/stage_sim/t161a.py obj, sim44). 행성 M이 길 위, 그 아래 붕괴 블랙홀(제한 10초) — 280 출발 = 지나는 동안 행성이 삼켜져 WIN.
	{"name": "collapse_planet", "scene": "T161a_Collapse.tscn", "launch_frame": 0, "expect": "FAIL(PLANET_COLLISION)", "frames": 89, "swf": -1},
	{"name": "collapse_swallowed", "scene": "T161a_Collapse.tscn", "expect": "WIN", "frames": 442, "swf": 362},
	{"name": "collapse_timeout", "scene": "T161a_Collapse.tscn", "launch_frame": 340, "expect": "FAIL(COLLAPSE)", "frames": 600, "swf": 362},
	{"name": "collapse_horizon", "scene": "T161a_Collapse.tscn", "launch_frame": 400, "expect": "FAIL(BLACK_HOLE)", "frames": 503},
	{"name": "collapse_no_planet", "scene": "T161a_Collapse.tscn", "launch_frame": 0, "remove": "Planet", "expect": "WIN", "frames": 211},
	# T161b 초가속 반사판·붕괴 마그네타(tools/stage_sim/t161b.py obj, sim44). 반사판 = 튕긴 뒤 × 1.4·길이 × 1.25, 마그네타 = 거대 링 2번에 1번·속도 × 1.3.
	{"name": "hyper_bounce", "scene": "T161b_Reflector.tscn", "expect": "WIN", "frames": 161},
	{"name": "hyper_boost_compare", "scene": "T161b_Reflector.tscn", "props": {"Reflector": {"hyper": false}}, "expect": "WIN", "frames": 167},
	{"name": "hyper_ability_off", "scene": "T161b_Reflector.tscn", "items": {"Reflector": "ability_off"}, "expect": "WIN", "frames": 183},
	{"name": "hyper_edge", "scene": "T161b_Reflector.tscn", "props": {"Reflector": {"position": Vector2(600, 328)}}, "expect": "WIN", "frames": 161},
	{"name": "hyper_edge_off", "scene": "T161b_Reflector.tscn", "props": {"Reflector": {"position": Vector2(600, 328)}, "Ship": {"position": Vector2(103, 150)}}, "items": {"Reflector": "ability_off"}, "expect": "FAIL(MAP_OUT)", "frames": 302},
	{"name": "cmag_l0", "scene": "T145b_Flare.tscn", "props": {"Planet": {"hyper": true}}, "expect": "WIN", "frames": 150},
	{"name": "cmag_flare", "scene": "T145b_Flare.tscn", "launch_frame": 200, "props": {"Planet": {"hyper": true}}, "expect": "FAIL(FLARE)", "frames": 310},
	{"name": "cmag_shield", "scene": "T145b_Flare.tscn", "launch_frame": 200, "props": {"Planet": {"hyper": true}}, "items": {"@shield": "shield"}, "expect": "WIN", "frames": 350},
	{"name": "cmag_ability_off", "scene": "T145b_Flare.tscn", "launch_frame": 200, "props": {"Planet": {"hyper": true}}, "items": {"Planet": "ability_off"}, "expect": "WIN", "frames": 350},
	# T161b_Swallow: 붕괴 블랙홀(제한 20초)이 붕괴 마그네타를 331f, 초가속 반사판을 그 뒤에 삼킴 — 600 출발 = 반사판 자리를 지나 WIN.
	{"name": "swallow_flare", "scene": "T161b_Swallow.tscn", "launch_frame": 200, "expect": "FAIL(FLARE)", "frames": 317, "swf": -1},
	{"name": "swallow_bounce", "scene": "T161b_Swallow.tscn", "launch_frame": 300, "expect": "FAIL(MAP_OUT)", "frames": 571, "swf": 331},
	{"name": "swallow_pass", "scene": "T161b_Swallow.tscn", "expect": "WIN", "frames": 807, "swf": 331},
	{"name": "swallow_no_hole", "scene": "T161b_Swallow.tscn", "remove": "CollapseHole", "expect": "FAIL(MAP_OUT)", "frames": 872, "swf": -1},
	{"name": "swallow_no_refl", "scene": "T161b_Swallow.tscn", "launch_frame": 300, "remove": "Reflector", "expect": "WIN", "frames": 511, "swf": 331},
	# T161c 붕괴 웜홀(tools/stage_sim/t161c.py obj, sim44). 출구 A·B·C가 80f씩 돌아감: A = Goal · B = 맵 밖 · C = 붕괴 블랙홀 곁(BLACK_HOLE). C는 710f에 삼켜짐 → 그 칸은 워프 없음. 워프한 줄은 엔진 = 시뮬 − 1f(T145c와 같은 규약).
	{"name": "cworm_a", "scene": "T161c_Wormhole.tscn", "expect": "WIN", "frames": 132, "swf": -1},
	{"name": "cworm_b", "scene": "T161c_Wormhole.tscn", "launch_frame": 40, "expect": "FAIL(MAP_OUT)", "frames": 284, "swf": -1},
	{"name": "cworm_c", "scene": "T161c_Wormhole.tscn", "launch_frame": 120, "expect": "FAIL(BLACK_HOLE)", "frames": 207, "swf": -1},
	{"name": "cworm_edge_a", "scene": "T161c_Wormhole.tscn", "launch_frame": 4, "expect": "WIN", "frames": 136, "swf": -1},
	{"name": "cworm_edge_b", "scene": "T161c_Wormhole.tscn", "launch_frame": 5, "expect": "FAIL(MAP_OUT)", "frames": 249, "swf": -1},
	{"name": "cworm_edge_b2", "scene": "T161c_Wormhole.tscn", "launch_frame": 84, "expect": "FAIL(MAP_OUT)", "frames": 328, "swf": -1},
	{"name": "cworm_edge_c", "scene": "T161c_Wormhole.tscn", "launch_frame": 85, "expect": "FAIL(BLACK_HOLE)", "frames": 174, "swf": -1},
	{"name": "cworm_ability_off", "scene": "T161c_Wormhole.tscn", "launch_frame": 120, "items": {"In": "ability_off"}, "expect": "WIN", "frames": 252, "swf": -1},
	{"name": "cworm_swallowed", "scene": "T161c_Wormhole.tscn", "launch_frame": 640, "expect": "FAIL(MAP_OUT)", "frames": 1000, "swf": 710},
	{"name": "cworm_no_hole", "scene": "T161c_Wormhole.tscn", "launch_frame": 640, "remove": "CollapseHole", "expect": "FAIL(MAP_OUT)", "frames": 854, "swf": -1},
	# T161e 빨려 드는 혜성(tools/stage_sim/t161e.py obj, sim44). 붕괴 블랙홀 중심으로 휘는 나선·꼬리 × 1.5. 지평선이 자라면 머리가 먼저 삼켜져 흐름이 짧아짐(1037~ 꼬리가 길에 못 닿음).
	{"name": "ccomet_body", "scene": "T161e_Comet.tscn", "launch_frame": 0, "expect": "FAIL(HAZARD)", "frames": 222, "swf": -1},
	{"name": "ccomet_head_edge", "scene": "T161e_Comet.tscn", "launch_frame": 10, "expect": "FAIL(HAZARD)", "frames": 235, "swf": -1},
	{"name": "ccomet_tail_edge0", "scene": "T161e_Comet.tscn", "launch_frame": 12, "expect": "FAIL(COMET)", "frames": 237, "swf": -1},
	{"name": "ccomet_tail", "scene": "T161e_Comet.tscn", "launch_frame": 100, "expect": "FAIL(COMET)", "frames": 329, "swf": -1},
	{"name": "ccomet_tail_edge1", "scene": "T161e_Comet.tscn", "launch_frame": 144, "expect": "FAIL(COMET)", "frames": 380, "swf": -1},
	{"name": "ccomet_gap", "scene": "T161e_Comet.tscn", "launch_frame": 145, "expect": "WIN", "frames": 417, "swf": -1},
	{"name": "ccomet_open", "scene": "T161e_Comet.tscn", "launch_frame": 300, "expect": "WIN", "frames": 572, "swf": -1},
	{"name": "ccomet_ability_off", "scene": "T161e_Comet.tscn", "launch_frame": 100, "items": {"Comet": "ability_off"}, "expect": "WIN", "frames": 372, "swf": -1},
	{"name": "ccomet_swallow_edge0", "scene": "T161e_Comet.tscn", "launch_frame": 1036, "expect": "FAIL(COMET)", "frames": 1263, "swf": -1},
	{"name": "ccomet_swallow_edge1", "scene": "T161e_Comet.tscn", "launch_frame": 1037, "expect": "WIN", "frames": 1309, "swf": -1},
	{"name": "ccomet_swallowed", "scene": "T161e_Comet.tscn", "launch_frame": 1100, "expect": "WIN", "frames": 1372, "swf": -1},
	{"name": "ccomet_no_grow", "scene": "T161e_Comet.tscn", "launch_frame": 1100, "props": {"CollapseHole": {"body1": 24.0}}, "expect": "FAIL(COMET)", "frames": 1335, "swf": -1},
	{"name": "ccomet_no_hole", "scene": "T161e_Comet.tscn", "launch_frame": 100, "remove": "CollapseHole", "expect": "WIN", "frames": 372, "swf": -1},
	# T161i 조석 거성(tools/stage_sim/t161i.py obj, sim44). 코로나 = 원 + 붕괴 블랙홀 쪽 끝점 R × (1.5 + 0.5 min(k, 1))의 볼록 껍질. 1293~ 길어진 꼬리가 길에 닿음.
	{"name": "tgiant_early", "scene": "T161i_TidalGiant.tscn", "launch_frame": 0, "expect": "WIN", "frames": 150, "swf": -1},
	{"name": "tgiant_mid", "scene": "T161i_TidalGiant.tscn", "launch_frame": 600, "expect": "WIN", "frames": 750, "swf": -1},
	{"name": "tgiant_edge0", "scene": "T161i_TidalGiant.tscn", "launch_frame": 1292, "expect": "WIN", "frames": 1442, "swf": -1},
	{"name": "tgiant_edge1", "scene": "T161i_TidalGiant.tscn", "launch_frame": 1293, "expect": "FAIL(CORONA)", "frames": 1359, "swf": -1},
	{"name": "tgiant_tail", "scene": "T161i_TidalGiant.tscn", "launch_frame": 1400, "expect": "FAIL(CORONA)", "frames": 1464, "swf": -1},
	{"name": "tgiant_ability_off", "scene": "T161i_TidalGiant.tscn", "launch_frame": 1400, "items": {"Giant": "ability_off"}, "expect": "FAIL(MAP_OUT)", "frames": 1647, "swf": -1},
	{"name": "tgiant_no_hole", "scene": "T161i_TidalGiant.tscn", "launch_frame": 1400, "remove": "CollapseHole", "expect": "WIN", "frames": 1550, "swf": -1},
	{"name": "tgiant_swallowed", "scene": "T161i_TidalGiant.tscn", "launch_frame": 0, "props": {"Ship": {"position": Vector2(100, 260), "initial_velocity": Vector2(300, 0)}, "CollapseHole": {"position": Vector2(500, -600), "body0": 750.0, "body1": 750.0}}, "expect": "FAIL(MAP_OUT)", "frames": 242, "swf": 0},
	{"name": "tgiant_not_swallowed", "scene": "T161i_TidalGiant.tscn", "launch_frame": 0, "props": {"Ship": {"position": Vector2(100, 260), "initial_velocity": Vector2(300, 0)}, "CollapseHole": {"position": Vector2(500, -600)}}, "expect": "FAIL(CORONA)", "frames": 41, "swf": -1},
	{"name": "accband_bend", "scene": "T161f_AccretionBand.tscn", "launch_frame": 0, "expect": "WIN", "frames": 130, "swf": -1},
	{"name": "accband_late", "scene": "T161f_AccretionBand.tscn", "launch_frame": 300, "expect": "WIN", "frames": 430, "swf": -1},
	{"name": "accband_ability_off", "scene": "T161f_AccretionBand.tscn", "launch_frame": 0, "items": {"WindBelt": "ability_off"}, "expect": "FAIL(MAP_OUT)", "frames": 304, "swf": -1},
	{"name": "accband_no_hole", "scene": "T161f_AccretionBand.tscn", "launch_frame": 0, "remove": "CollapseHole", "expect": "FAIL(MAP_OUT)", "frames": 227, "swf": -1},
	{"name": "accband_up", "scene": "T161f_AccretionBand.tscn", "launch_frame": 0, "props": {"CollapseHole": {"position": Vector2(420, -560)}}, "expect": "FAIL(MAP_OUT)", "frames": 237, "swf": -1},
	{"name": "accband_swallowed", "scene": "T161f_AccretionBand.tscn", "launch_frame": 0, "props": {"CollapseHole": {"position": Vector2(420, -560), "body0": 700.0, "body1": 700.0}}, "expect": "FAIL(BLACK_HOLE)", "frames": 169, "swf": 0},
	# T161g 검은 요정 = T145b_SpriteGiant 배치 + hyper + 붕괴 블랙홀(맵 밖). 급유 → 거대 요정(187)보다 이른 HEAT, 머묾 24(거대 62), 무효 = 능력 꺼짐, 블랙홀 없음 = 같음, 삼킴 = 부채꼴 없음(t161g.py obj).
	{"name": "bsprite_refuel", "scene": "T161g_BlackSprite.tscn", "expect": "FAIL(HEAT)", "frames": 149, "swf": -1},
	{"name": "bsprite_linger", "scene": "T161g_BlackSprite.tscn", "thrust": [],
		"props": {"Ship": {"position": Vector2(576, 420), "initial_velocity": Vector2(135, 0)}}, "expect": "FAIL(HEAT)", "frames": 24, "swf": -1},
	{"name": "bsprite_ability_off", "scene": "T161g_BlackSprite.tscn", "items": {"Planet": "ability_off"}, "expect": "FAIL(MAP_OUT)", "frames": 524, "swf": -1},
	{"name": "bsprite_no_hole", "scene": "T161g_BlackSprite.tscn", "remove": "CollapseHole", "expect": "FAIL(HEAT)", "frames": 149, "swf": -1},
	{"name": "bsprite_swallowed", "scene": "T161g_BlackSprite.tscn", "thrust": [],
		"props": {"Ship": {"position": Vector2(576, 420), "initial_velocity": Vector2(135, 0)}, "CollapseHole": {"position": Vector2(576, -400), "body0": 700.0, "body1": 700.0}}, "expect": "FAIL(MAP_OUT)", "frames": 327, "swf": 0},
	# T161d 초강화 이중 테서랙트 = T157_Tess2 + 두 방 hyper + 붕괴 블랙홀(왼쪽 위, 영향권 60). 문 B가 층 2 frame 0부터 블랙홀로 끌림(8초, s²) → 452에 삼킴.
	# 답 = 끌린 문에 232에 닿음 · 늦은 출발(460) = 문이 이미 삼켜짐 · 고정 문이면 닿는 밀기 [0,100]이 빗나감 · 블랙홀 없음 = 문 그대로(T157 답, t161d.py obj).
	{"name": "htess_answer", "scene": "T161d_HyperTess.tscn", "expect": "WIN", "frames": 300, "point": 2, "swf": -1},
	{"name": "htess_late", "scene": "T161d_HyperTess.tscn", "tess_b": {"launch_frame": 460, "thrust": []}, "expect": "FAIL(MAP_OUT)", "frames": 1153, "point": -1, "swf": 452},
	{"name": "htess_miss", "scene": "T161d_HyperTess.tscn", "tess_b": {"launch_frame": 0, "thrust": [0, 100]}, "expect": "FAIL(MAP_OUT)", "frames": 204, "point": -1, "swf": -1},
	{"name": "htess_no_hole", "scene": "T161d_HyperTess.tscn", "remove": "CollapseHole", "tess_b": {"launch_frame": 0, "thrust": [266, 356]}, "expect": "WIN", "frames": 300, "point": 2, "swf": -1},
	# T162a 층마다 이어 자람(CollapseHole.layer_age_seconds = 본 맵 1·2·3 시작 나이) + 층 바뀔 때 삼킨 것 되돌림(tools/stage_sim/t162a.py obj).
	# 0·0·0 = 옛 답 · 층 2 나이 110초 + 늦은 출발 = 층 2 COLLAPSE 600(swf 437 = 출발 전 문 삼킴, 시뮬은 460) · 층 3 나이 119초 = 층 3 COLLAPSE 60 ·
	# 블랙홀을 방 B 행성 밑으로: 층 1 나이 110초에 frame 0 삼킴 → 층 2 나이 0에 되돌림 → 방 B 행성이 있어 WIN(안 되돌리면 층 2 MAP_OUT 499).
	{"name": "lage_zero", "scene": "T161d_HyperTess.tscn", "props": {"CollapseHole": {"layer_age_seconds": [0.0, 0.0, 0.0]}}, "expect": "WIN", "frames": 300, "point": 2, "swf": -1},
	{"name": "lage_late2", "scene": "T161d_HyperTess.tscn", "props": {"CollapseHole": {"layer_age_seconds": [0.0, 110.0, 0.0]}}, "tess_b": {"launch_frame": 460, "thrust": []}, "expect": "FAIL(COLLAPSE)", "frames": 600, "point": -1, "swf": 437},
	{"name": "lage_timeout", "scene": "T161d_HyperTess.tscn", "props": {"CollapseHole": {"layer_age_seconds": [0.0, 0.0, 119.0]}}, "expect": "FAIL(COLLAPSE)", "frames": 60, "point": 2, "swf": -1},
	{"name": "lage_restore", "scene": "T161d_HyperTess.tscn", "props": {"CollapseHole": {"position": Vector2(4600, 2420), "body1": 300.0, "layer_age_seconds": [110.0, 0.0, 0.0]}, "RoomB": {"hyper": false}},
		"tess_b": {"launch_frame": 0, "thrust": [266, 356]}, "expect": "WIN", "frames": 300, "point": 2, "swf": -1},
]

## 이 프레임 수를 넘기면 FAIL(TIMEOUT).
@export var max_frames := 7200
## 결과가 난 뒤 오버레이를 보여주는 시간(물리 프레임). 화면 확인용.
@export var hold_frames := 45
## 비어 있지 않으면 이 id의 스테이지만 돌린다(스크린샷용 임시 씬에서 쓴다).
@export var only_stage := ""

var _all_win := true
var _deterministic := true
var _idle_fails := true
var _all_star := true
var _base_no_star := true
var _items_det := true
var _items_effect := true
var _objects_ok := true
var _wrong_fails := true


func _ready() -> void:
	GameState.replay_mode = true
	# T152g: 헤드리스 `-- from=N to=M`(스테이지 번호 범위)로 나눠 돌린다(전체 약 6분 > 명령 5분 규칙). 없으면 전부.
	var lo := 0
	var hi := 1 << 30
	var obj_pre := ""  # T161c: `obj=접두` = 이름이 그 접두로 시작하는 OBJ 줄만(새 기믹 줄만 빨리 잴 때)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("obj="):
			obj_pre = a.substr(4)
		elif a.begins_with("from="):
			lo = int(a.substr(5))
		elif a.begins_with("to="):
			hi = int(a.substr(3))
	for entry in GameState.STAGES:
		var id: String = entry.id
		if only_stage != "" and id != only_stage:
			continue
		var n := int(id.trim_prefix("stage"))
		if n < lo or n > hi:
			continue
		var a := await _run(entry.path, false)
		print(_fmt(id, a))
		var b := await _run(entry.path, false)
		print(_fmt(id, b))
		var idle := await _run(entry.path, true)
		print("[REPLAY] %s IDLE %s" % [id, _fmt(id, idle).trim_prefix("[REPLAY] %s " % id)])
		_all_win = _all_win and a.win and b.win
		_deterministic = _deterministic and a.frames == b.frames and a.win == b.win
		_idle_fails = _idle_fails and not idle.win
		var probe: Node = load(entry.path).instantiate()
		var star_sol: PackedInt32Array = probe.star_solution_thrust
		var star_test := {"thrust": star_sol, "launch_frame": probe.star_launch_frame}
		var item_sol: PackedInt32Array = probe.item_solution_thrust
		var item_test := {"thrust": item_sol, "launch_frame": probe.item_launch_frame, "items": true}
		var item_items: Dictionary = probe.item_solution_items
		var base_test := {"thrust": probe.solution_thrust, "launch_frame": probe.launch_frame}
		probe.free()
		# T56 아이템 해법(선택): 아이템을 걸고 WIN해야 한다(`<id> ITEM` 줄, all_win·deterministic에 넣는다).
		if not item_sol.is_empty():
			var ia := await _run(entry.path, false, item_test, item_items)
			print(_fmt(id, ia).replace("[REPLAY] %s " % id, "[REPLAY] %s ITEM " % id))
			var ib := await _run(entry.path, false, item_test, item_items)
			_all_win = _all_win and ia.win and ib.win
			_deterministic = _deterministic and ia.frames == ib.frames and ia.win == ib.win
		if Rescues.index_of(id) >= 0:
			var rr: Dictionary = RescueRuns.RUNS.get(id, {"launch": 0, "thrust": []})
			var rt := {"thrust": rr.thrust, "launch_frame": rr.launch}
			var ra := await _run(entry.path, false, rt)
			print(_fmt(id, ra).replace("[REPLAY] %s " % id, "[REPLAY] %s RESCUE " % id) + " towf=%d rescued=%s" % [ra.towf, ra.rescued])
			var rb := await _run(entry.path, false, rt)
			_all_win = _all_win and ra.win and rb.win and ra.rescued and rb.rescued
			_deterministic = _deterministic and ra.frames == rb.frames and ra.win == rb.win
		# T126a 테서랙트: 답이 아닌 포인트(force_point = k)로 본 맵 2 해법(기본·별)이 모두 실패해야 한다(`<id> WRONGk`, ITEM 줄은 찍기만).
		if a.tess_n > 0:
			for k in a.tess_n:
				if k == a.tess_answer:
					continue
				var runs := [["", base_test.duplicate()]]
				if not star_sol.is_empty():
					runs.append([" STAR", star_test.duplicate()])
				if not item_sol.is_empty():
					runs.append([" ITEM", item_test.duplicate()])
				for pair in runs:
					var tt: Dictionary = pair[1]
					tt["force_point"] = k
					var w := await _run(entry.path, false, tt, item_items if tt.has("items") else {})
					print(_fmt(id, w).replace("[REPLAY] %s " % id, "[REPLAY] %s WRONG%d%s " % [id, k, pair[0]]))
					# INBOX 2026-12-17: 아이템을 쓰면 틀린 포인트로 이겨도 된다 — 실패를 요구하는 건 아이템 없는 기본·별뿐.
					if pair[0] != " ITEM":
						_wrong_fails = _wrong_fails and not w.win
		if star_sol.is_empty():
			_all_star = _all_star and a.star and b.star
			continue
		_base_no_star = _base_no_star and not a.star and not b.star
		var sa := await _run(entry.path, false, star_test)
		print(_fmt(id, sa).replace("[REPLAY] %s " % id, "[REPLAY] %s STAR " % id))
		var sb := await _run(entry.path, false, star_test)
		print(_fmt(id, sb).replace("[REPLAY] %s " % id, "[REPLAY] %s STAR " % id))
		_all_win = _all_win and sa.win and sb.win
		_deterministic = _deterministic and sa.frames == sb.frames and sa.win == sb.win
		_all_star = _all_star and sa.star and sb.star
	for t in ITEM_TESTS:
		if only_stage != "" and t.stage != only_stage:
			continue
		if int(t.stage.trim_prefix("stage")) < lo or int(t.stage.trim_prefix("stage")) > hi:
			continue
		var path: String = GameState.STAGES[GameState.stage_index(t.stage)].path
		var base := await _run(path, false, t)
		var i1 := await _run(path, false, t, t.items)
		var i2 := await _run(path, false, t, t.items)
		var bs := _fmt(t.stage, base).get_slice(" ", 2)
		var s1 := _fmt(t.stage, i1).get_slice(" ", 2)
		print("[REPLAY] ITEM %s %s base=%s item=%s frames=%d/%d" % [t.stage, t.items, bs, s1, i1.frames, i2.frames])
		_items_det = _items_det and i1.win == i2.win and i1.frames == i2.frames and is_equal_approx(i1.fuel, i2.fuel)
		_items_effect = _items_effect and bs == t.expect_base and s1 == t.expect_item
	for t in OBJECT_TESTS:
		if only_stage != "" and only_stage != "objects":
			break
		if lo > 1:  # 범위로 나눠 돌릴 때 오브젝트 테스트는 첫 범위에서만
			break
		if obj_pre != "" and not String(t.name).begins_with(obj_pre):
			continue
		var probe: Node = load(OBJ_DIR + t.scene).instantiate()
		var test := {"thrust": t.get("thrust", probe.solution_thrust), "launch_frame": t.get("launch_frame", probe.launch_frame),
			"remove": t.get("remove", ""), "ability_off": t.get("ability_off", ""), "props": t.get("props", {}),
			"force_point": t.get("force_point", -1)}
		if t.has("tess"):
			test["tess"] = t.tess
		if t.has("tess_b"):
			test["tess_b"] = t.tess_b
		if t.has("items"):
			test["items"] = true
		probe.free()
		var r1 := await _run(OBJ_DIR + t.scene, false, test, t.get("items", {}))
		var r2 := await _run(OBJ_DIR + t.scene, false, test, t.get("items", {}))
		var res := _fmt("x", r1).get_slice(" ", 2)
		var hid := ""
		if t.has("hidden"):
			hid = " hidden=%d expect_hidden=%d" % [r1.hidden, t.hidden]
			_objects_ok = _objects_ok and r1.hidden == t.hidden and r2.hidden == t.hidden
		if t.has("pushes"):  # T76a: 전파 돌풍에 밀린 횟수(StageBase.frb_pushes = 시뮬 frb_n)
			hid += " pushes=%d expect_pushes=%d" % [r1.pushes, t.pushes]
			_objects_ok = _objects_ok and r1.pushes == t.pushes and r2.pushes == t.pushes
		if t.has("arrived"):  # T91: 진짜 물리 피날레가 Goal에 닿았나(StageBase.finale_arrived)
			hid += " arrived=%s expect_arrived=%s" % [r1.arrived, t.arrived]
			_objects_ok = _objects_ok and r1.arrived == t.arrived and r2.arrived == t.arrived
		if t.has("star"):  # T85: 별 판정은 피날레 진입 전까지만
			hid += " star=%s expect_star=%s" % [r1.star, t.star]
			_objects_ok = _objects_ok and r1.star == t.star and r2.star == t.star
		for key in [["jetf", "jet"], ["locked", "locked"], ["mgrf", "mgr"], ["finage", "finage"], ["lensf", "lens"], ["lensfull", "lensfull"], ["ringf", "ring"], ["steamf", "steam"], ["seals", "seals"], ["freezes", "freezes"], ["frozen", "frozen"], ["caps", "caps"], ["towf", "towf"], ["gunf", "gunf"], ["swf", "swf"]]:  # T96c finage = 피날레 끝 나이(시뮬 fin_age)  # T80: 블루 빔 프레임·TGF 잠김 프레임
			if t.has(key[0]):
				hid += " %s=%d expect_%s=%d" % [key[0], r1[key[1]], key[0], t[key[0]]]
				_objects_ok = _objects_ok and r1[key[1]] == t[key[0]] and r2[key[1]] == t[key[0]]
		if t.has("rescued"):  # T118a: 끄는 채 WIN(StageBase.rescued = 시뮬 resc)
			hid += " rescued=%s expect_rescued=%s" % [r1.rescued, t.rescued]
			_objects_ok = _objects_ok and r1.rescued == t.rescued and r2.rescued == t.rescued
		if t.has("point"):  # T126a: 닿은 테서랙트 포인트(StageBase.tess_point, -1 = 포인트 못 닿음)
			hid += " point=%d expect_point=%d" % [r1.point, t.point]
			_objects_ok = _objects_ok and r1.point == t.point and r2.point == t.point
		print("[REPLAY] OBJ %s %s frames=%d expect=%s@%d%s" % [t.name, res, r1.frames, t.expect, t.frames, hid])
		_objects_ok = _objects_ok and res == t.expect and r1.frames == t.frames and r1.frames == r2.frames and r1.win == r2.win
	print("[REPLAY] DONE all_win=%s deterministic=%s idle_fails=%s all_star=%s base_no_star=%s items_deterministic=%s items_effect=%s objects_ok=%s wrong_fails=%s" % [
		_all_win, _deterministic, _idle_fails, _all_star, _base_no_star, _items_det, _items_effect, _objects_ok, _wrong_fails])
	GameState.replay_mode = false


func _fmt(id: String, r: Dictionary) -> String:
	var pt := (" point=%d" % r.point) if r.get("tess_n", 0) > 0 else ""
	if r.win:
		return "[REPLAY] %s WIN frames=%d fuel_left=%.2f star=%s%s" % [id, r.frames, r.fuel, r.star, pt]
	return "[REPLAY] %s FAIL(%s) frames=%d%s" % [id, r.reason, r.frames, pt]


func _run(path: String, idle: bool, test := {}, items := {}) -> Dictionary:
	var stage: Node = load(path).instantiate()
	var tess_sol: Dictionary = stage.get("tess_solution")
	if idle:
		stage.solution_thrust = PackedInt32Array()
		if not tess_sol.is_empty():  # T126a: 방치 = 본 맵 1·방도 안 민다
			stage.tess_solution = {"launch_frame": tess_sol.get("launch_frame", 0), "thrust": []}
		var tess_b: Dictionary = stage.get("tess_solution_b")
		if not tess_b.is_empty():  # T157: 이중 MAIN2·방 B도 안 민다
			stage.tess_solution_b = {"launch_frame": tess_b.get("launch_frame", 0), "thrust": []}
	if not test.is_empty():
		stage.solution_thrust = PackedInt32Array(test.thrust)
		stage.launch_frame = test.launch_frame
		if test.has("items"):
			stage.items = items
		if int(test.get("force_point", -1)) >= 0:
			stage.force_point = int(test.force_point)
		if test.has("tess"):
			stage.tess_solution = test.tess
		if test.has("tess_b"):
			stage.tess_solution_b = test.tess_b
		var rm = test.get("remove", "")
		if rm is String:
			rm = [] if rm == "" else [rm]
		for node_name in rm:  # T64: 여러 노드를 지울 수 있다
			stage.get_node(node_name).free()
		if test.get("ability_off", "") != "":
			stage.get_node(test.ability_off).ability_on = false
		var props: Dictionary = test.get("props", {})
		for node_path in props:
			for prop in props[node_path]:
				stage.get_node(node_path).set(prop, props[node_path][prop])
	var result := {"win": false, "reason": "TIMEOUT", "frames": 0, "fuel": 0.0, "star": false, "hidden": 0, "pushes": 0, "jet": 0, "locked": 0, "mgr": 0, "arrived": false, "finage": -1, "lens": 0, "lensfull": 0, "ring": 0, "steam": 0, "seals": 0, "freezes": 0, "frozen": 0, "caps": 0, "towf": -1, "gunf": 0, "rescued": false, "point": -1, "tess_n": 0, "tess_answer": -1, "swf": -1}
	var done := [false]
	stage.stage_cleared.connect(func(star: bool, fuel: float) -> void:
		result.win = true
		result.star = star
		result.fuel = fuel
		result.frames = stage.frame
		done[0] = true)
	stage.stage_failed.connect(func(reason: String) -> void:
		result.reason = reason
		result.frames = stage.frame
		done[0] = true)
	add_child(stage)
	while not done[0] and stage.frame < max_frames:
		await get_tree().physics_frame
	if not done[0]:
		result.frames = stage.frame
	result.hidden = stage.get("cloud_frames")
	result.pushes = stage.get("frb_pushes")
	result.jet = stage.get("jet_frames")
	result.locked = stage.get("tgf_locked_frames")
	result.mgr = stage.get("mgr_frames")
	result.arrived = stage.get("finale_arrived")
	result.finage = stage.get("_done_age_mark")
	result.lens = stage.get("lens_frames")
	result.lensfull = stage.get("lens_full_frames")
	result.ring = stage.get("ring_frames")
	result.steam = stage.get("steam_frames")
	result.seals = stage.get("seal_hits")
	result.freezes = stage.get("freeze_hits")
	result.frozen = stage.get("frozen_frames")
	result.caps = stage.get("capsule_hits")
	result.towf = stage.get("tow_frame")
	result.gunf = stage.get("gun_frames")
	result.swf = stage.get("collapse_swallow_frame")  # T161a 첫 삼킴 frame(시뮬 sw_f)
	result.rescued = stage.get("rescued")
	# T126a: 테서랙트 스테이지는 답 포인트를 지나야 WIN으로 센다(force_point 실행은 그 포인트 그대로).
	if stage.get("tess_room") != null:
		result.tess_n = stage.tess_combo_count()  # T157: 이중은 조합 수(방 A × 방 B), point = 조합 번호
		result.tess_answer = stage.tess_answer_combo()
		result.point = stage.tess_combo()
		if result.win and stage.force_point < 0 and result.point != result.tess_answer:
			result.win = false
			result.reason = "WRONG_POINT"
	for i in hold_frames:
		await get_tree().physics_frame
	stage.queue_free()
	await get_tree().process_frame
	return result

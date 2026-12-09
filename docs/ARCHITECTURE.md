# 아키텍처 & 코드 규약

코드에서 바로 읽히는 내용은 적지 않는다. **구조, 규약, 이유**만 적는다.

## 폴더 구조 (목표)
```
assets/svg/          손으로 작성한 SVG (docs/ASSETS.md)
materials/           셰이더 (starfield_bg 유지)
scenes/
  core/              GameState 오토로드, ThrustInput 등 공용 스크립트   (T2)
  objects/ship/      플레이어 우주선
  objects/planets/   행성 프리팹 6종
  objects/space_objects/  위성·소행성·잔해·블랙홀·웜홀
  stages/StageBase.gd     모든 스테이지의 루트 스크립트
  stages/stageN/          StageN.tscn (+ 스테이지 전용 스크립트)
  stages/sandbox/         실험용 (스테이지 목록에 없음)          (T3)
  ui/                HUD, 결과 오버레이, 스테이지 선택, 엔딩       (T2~T3)
  startScreen/
  tests/ReplayRunner.tscn                                          (T2)
  tests/FlowRunner.tscn    시작→선택→Stage1 클리어→해금→Stage5→엔딩 흐름 검사 (T3, T9)
  tests/AssetPreview.tscn  모든 SVG 검수용 (T1)
docs/                루프 문서 (CLAUDE.md에서 시작)
tools/stage_sim/     해법 탐색용 Python 복제 시뮬 (T5)
```

## 현재 구조 (T2 이후)
- `GameState`(오토로드, `scenes/core/GameState.gd`): `STAGES` 목록, 칸(`SLOT_COUNT=60`, 단원 표 `UNITS` 1~11), 진행도(`user://progress.cfg`: 스테이지마다 `cleared`·`star`·`best_fuel` + 플레이 기록 `attempts`·`play_seconds`·`first_clear_attempts`·`first_clear_seconds`(T38: StageBase `launch()`가 출발을 세고, 머문 물리 프레임을 `win()`·`_exit_tree`·창 닫기 때 넘긴다. 리플레이 모드·테스트 씬 제외, 표 = `tools/playstats.py`), 1차 `stars` 키는 `load_progress()`가 `cleared=stars>0, star=false`로 옮김), 씬 전환, `replay_mode`, 실패 문구 표.
- `StageBase`가 시뮬 루프의 주인이다. 우주선·이동체는 스스로 `_physics_process`를 돌지 않는다(웜홀 쿨다운만 예외).
  - 스테이지는 **준비 단계**(`launched=false`)에서 시작한다. `frame`·`sim_time`·`sim_mover`는 돌고, 우주선은 멈춰서 `initial_velocity` 방향을 본다(`Ship.hold()`). 출발은 `StageBase.launch()`(Enter, HUD "출발" 버튼, 리플레이는 `launch_frame`).
  - 프레임 순서: (리플레이면 `frame >= launch_frame`에서 `launch()`) → 입력(출발 전 false) → `sim_mover.sim_tick(sim_time)` → [출발 후에만] `gravity_source` 합산 → `ship.sim_step(DT, thrust, frame)` → 맵 밖 → `frame++`, `sim_time = frame * DT`.
  - **물리 값은 직접 튜닝한다(T13c):** 시간 배율 없이 `DT`=1/60, 모든 값은 실제 초 단위다. 기준 값: `thrust_accel` 130, `max_speed` 410. 천체 중력은 T15b부터 등급 표(`BodyClass.gd`). 1차 값에서의 환산 표는 `docs/tasks/T13c-physics.md`. 튜닝은 앞으로도 값 단위로 한다(SIM_SPEED 같은 전역 배율 금지).
  - **이동체 규칙(T13d, 고정):** 모든 이동체(달·소행성·잔해·위성·웜홀 연출)는 frame 0부터 `launched`와 상관없이 절대 `sim_time`으로 움직인다. 우주선만 출발 전에 멈춰 있고, 플레이어가 출발 타이밍(위상)을 고른다.
  - 직선 표류(`DriftObstacle`)는 `drift_period`(초)마다 씬 위치로 돌아와 되풀이한다(`drift_phase` = 시작 위상). 경로 양 끝을 화면 밖에 둔다(순간이동이 안 보이게). 출발을 미뤄도 위험물이 사라지지 않는다.
  - 출발 전 `game_over()`/`win()`은 무시되고 웜홀도 순간이동하지 않는다. 출발 순간 이미 겹친 Area2D에는 `launch()`가 `body_entered`를 다시 쏜다.
  - 이동체 위치는 `phase + speed * t`처럼 `t`에서 직접 계산한다(누적 금지).
  - 우주선은 `move_and_slide` 없이 `position += v*DT`. 막는 충돌체가 없기 때문이다.
  - **우주선을 직접 바꾸는 오브젝트(T23):** 그룹 `ship_contact`(`StageBase.CONTACT_GROUP`)의 `ship_contact(ship, frame)`를 출발 뒤 `ship.sim_step` 바로 다음(맵 밖 검사 전)에 부른다. Area2D 시그널은 한 프레임 늦어(웜홀 `lag`) 시뮬과 어긋나므로 반사판·충전 정거장은 기하로 직접 판정한다. 새 오브젝트가 우주선 위치·속도·연료를 바꾸면 이 방식을 쓴다.
- **충돌 판정(T15c, 관대함):** 위험물(층 2, 마스크 1)은 우주선 몸 `BodyCollision` = 선체 **캡슐**(`BodyClass.SHIP_HULL_*`, 반지름 5·길이 28, 앞코-꼬리 축, 우주선 회전을 따라감)만 본다. Goal·별·웜홀은 우주선 자식 `Reach`(Area2D, 층 비트 `REACH_LAYER`=4, 반경 18)를 마스크 4 + `area_entered`로 본다(스크립트가 마스크를 넣으니 스테이지 Goal은 그대로 둔다). 천체 충돌 반경 = 그림 반경 × `BodyClass.HITBOX_SCALE`(0.85, 코드가 넣음). 장애물 프리팹 반경은 그림의 약 0.85로 tscn에 손으로 둔다. 판정 보기: `scenes/tests/HitboxDebug.tscn`(`stage_path`로 스테이지 선택).
- 위험 → `stage.game_over(reason)`(Area2D `body_entered`), Goal → `win()`(`area_entered`). 결과는 `stage_cleared(star: bool, fuel_ratio)` / `stage_failed(reason)` 시그널 → HUD가 패널을 띄운다.
- 별: `StarPickup.tscn`(Area2D, 물리 영향 없음) → `stage.collect_star()`(출발 전·결과 뒤 무시) → `star_collected`. `win()`이 `record_clear(id, star_collected, ratio)`. 실패·R(씬 재로드)이면 기록 없음. 스테이지당 1개.
- HUD(`scenes/ui/HUD.tscn`)는 위젯을 코드로 만든다. 스테이지 루트의 직접 자식이어야 한다(`get_parent()`로 스테이지를 찾는다).
  - **수치(T15d):** 왼쪽 위 3줄 = 제목 / 연료 바 + `%·초` / 준비 "대기 N초" 또는 비행 "속도 N · 비행 N초". 상자 없이 ink 외곽선 글자. **이 영역(x<370, y<100)에 우주선 출발 위치를 두지 않는다.** 결과 패널(클리어·실패)의 "이번 시도"는 StageBase 기록(`launched_at_frame`, `thrust_spans`, `peak_speed`)을 읽는다. 기록은 표시 전용이고 시뮬에 영향이 없다.
- 중력 공식은 `Gravity.accel()` 한 곳에만 있다.
- **아이템(T19):** 종류·배율(`ITEMS`)·단원 보상(`UNIT_REWARDS` 표, `unit_reward(id)`로 읽고 첫 클리어만. T56: 10 연료 1.5배 2 · 20 보호막 2 · 30 기존 5종 각 1, 무작위 보상 없앰)은 `GameState`에 있다. 인벤토리는 `progress.cfg`의 `[inventory]` 절. 건 아이템은 GameState **메모리**에 스테이지 하나분(`{루트 기준 노드 경로: 아이템}`)만 두고, 같은 스테이지 R은 유지, 다른 스테이지·선택·메뉴·엔딩으로 가면 지운다. 소모는 `record_clear`(클리어 순간)에서만. 배율은 천체 스크립트가 아니라 **StageBase 중력 합산**에서 곱한다(`_item_mult`). 걸기는 `StageBase.arm_item(path, item)`(출발 전, `gravity_source`만, 한 천체에 하나). 리플레이 모드는 GameState의 건 아이템을 읽지 않는다 — 아이템 테스트는 `stage.items`를 add_child 전에 넣는다(`ReplayRunner.ITEM_TESTS`).
  - **우주선 아이템(T56):** 표 `target: "ship"`(`fuel_boost`·`shield`, 표 끝 = 숫자 키 6·7). 건 아이템 사전 키 = `GameState.ship_key(id)`(`"@" + id`, 노드 경로와 안 겹침)라 R 유지·소모·해제는 천체 아이템과 같은 코드. 걸기 = `StageBase.arm_ship_item/disarm_ship_item/has_ship_item`(종류마다 하나, 천체 아이템과 함께). 효과: `_apply_ship_items` = 탱크 `fuel_seconds × FUEL_BOOST`(1.5, 급유 상한·급유량도 늘린 탱크 기준), 보호막 = `shield_state`(READY → 첫 `SHIELD_BLOCKS` 사유(행성·위성·장애물·펄서 충돌) `game_over`를 삼키고 BROKEN → 막는 Area와 `overlaps_body`인 동안 + 마지막 겹침 뒤 `SHIELD_GRACE` 30프레임 무적 → SPENT). 블랙홀·맵 밖·HEAT는 막지 않는다. 연출 `Ship.show_shield` → `ShieldBubble.gd`(frame 기준, 깨진 동안 우주선 z 4). HUD: 출발 버튼 왼쪽 "SHIP" 패널(`_prep_bottom`), 버튼·숫자 키 = 바로 걸기/해제(아이템 바 높이를 늘리지 않는다 — Stage 9 Goal (720,438)).
  - **아이템 해법(T56, 선택):** StageBase export `item_solution_thrust`·`item_launch_frame`·`item_solution_items`(`{경로 또는 "@id": 아이템}`). ReplayRunner가 `<id> ITEM` 줄로 두 번 돌려 `all_win`·`deterministic`에 넣는다. 31~ 아이템 지름길 스테이지가 쓴다.
  - **화면(T20):** HUD가 준비 단계에 인벤토리가 있거나 건 것이 있을 때만 "아이템 바"를 출발 패널 바로 위에 만든다(`ITEMS` 표 순서 = 버튼 순서 = 숫자 키, `icon`·`color`도 표에). 걸린 천체 표시는 중력원 자식 `ItemMark`(`scenes/ui/ItemMark.gd`, 부모를 따라 움직이고 스스로 위치를 바꾸지 않음). HUD는 `StageBase.arm_item/disarm_item`만 부르고 매 프레임 `stage.items`를 다시 읽는다. 조작: 숫자 키·버튼 선택 → 천체 클릭(같은 아이템이면 해제) / Tab·Shift+Tab 커서 → 같은 숫자 키로 걸기·해제, Backspace/Delete 해제, 선택 중 Esc는 선택 취소(HUD `_unhandled_input`가 StageBase보다 먼저 받는다).
  - **4종(T29):** `gravity_up` ×1.5 · `gravity_down` ×0.5 · `gravity_off` ×0 · `gravity_invert` ×−1(밀어냄). 펄서도 대상(`Pulsar.body_radius`가 링·클릭 크기). 바에는 **받은 적 있는** 아이템만(`GameState.shown_items()`, 인벤토리에 키가 있음) 표 순서로 보이고, 새 아이템은 표 뒤에 붙여 숫자 키가 바뀌지 않게 한다. 3종 이상이면 압축 버튼(아이콘 + `키 ×개수`)이고 이름(`short`)은 안내 줄에 — 바 자리(x≈688~1128, y≈480~562)를 넓히지 않는다. 제거가 걸린 천체는 영향권 링을 흐리게 보인다(`ItemMark._show_gravity_removed`: 펄서 `item_off` = 늘 꺼짐 모양, 그 밖은 `GravityViz` 25%, 보이기 전용).
  - **능력 무효(T36):** `ability_off`(`mult` 1 = 중력 그대로, 표 `target: "ability"`). 대상 규칙은 `GameState.item_fits(item, node)` 한 곳(target 없음 = 모든 중력원, `"ability"` = `is_ice`가 있는 능력 행성) — StageBase `arm_item`과 HUD(거절 이유 안내)가 같이 쓴다. 효과는 `StageBase._rebuild_item_mult`가 걸린 행성의 `ability_on=false`(판정·특수 효과 함께, T30)로 낸다. 아이템이 끈 것만 기억해 다시 켜므로 테스트가 직접 끈 행성은 건드리지 않는다. 보상 = Stage 20 첫 클리어 3개. 5종이면 바 제목 "아이템"을 숨겨 바 왼쪽 끝을 x≈688에 둔다(Stage 9 별 630,468).
- **단원 2 오브젝트(T23):** 수치는 모두 `BodyClass`(`PULSAR` 한 줄, `REFLECTOR_*`, `CHARGER_*`). 스테이지는 위치·길이·회전·주기만 정한다.
  - `Pulsar`: `gravity_source`. 켜짐 = `posmod(frame + round(phase×60), on_f + off_f) < on_f`(export `on_seconds`·`off_seconds`·`phase_seconds`, 프레임 정수 판단). 꺼지면 가속 0, 코어 KillZone(`PULSAR_COLLISION`)은 늘. 영향권 링은 스스로 그린다(켜짐 실선 맥동 / 꺼짐 흐린 점선) — 펄서에 `GravityViz`를 붙이지 않는다.
  - `Reflector`: 노드 x축 선분(`length`, `rotation`). 선체 캡슐 축과의 거리 < 5 + 4이고 다가오면 반사 ×0.9 + 밀어내기 + 회전 = 속도. 죽지 않는다.
  - `ChargeStation`: 중심 거리 < 20 + Reach 18이면 연료 += 지급량 × 0.3(상한 지급량), 한 판 한 번, 빈 그림.
  - 테스트: `scenes/tests/objects/T23_*.tscn` + `ReplayRunner.OBJECT_TESTS`(기대 결과·프레임 = `tools/stage_sim/t23.py`, `remove`로 메커니즘 끄기). 새 오브젝트도 테스트 씬 + 이 표로 엔진 = 시뮬을 증명한다. 키(T30·T42): `thrust`, `ability_off`(노드 직접 끔), `props`(노드 속성 덮어쓰기), `items`(`stage.items`로 아이템 길 그대로), `hidden`(기대 `cloud_frames`).
- **단원 3 능력 행성(T30):** `AbilityPlanet.gd`(= `PlanetGravity` 상속: 중력·충돌·등급 그대로) + `ability`(ICE/FIRE). 프리팹 `Planet_Frost`(얼음)·`Planet_Blaze`(화염). 능력 수치는 `BodyClass` 능력 표 한 곳(`FROST_MARGIN`·`ICE_DRAG`·`HEAT_*`), 영역 반경 = 등급 몸체 + 여유, 판정은 우주선 **중심** 거리.
  - `StageBase._apply_abilities()`가 `ship_contact` 다음(맵 밖 전)에 그룹 `ability_planet`의 `in_zone()`을 본다: 서리 안이면 `velocity *= 1 − ICE_DRAG·DT`(프레임당 한 번), 열 안이면 `heat` +, 밖이면 −(스테이지에 게이지 하나). `heat >= 1` → `ship.explode()` + `game_over("HEAT")`.
  - `ability_on=false`(T36 능력 무효 아이템 = `StageBase._rebuild_item_mult`, `ReplayRunner` `ability_off`)면 판정과 특수 효과가 함께 꺼지고 중력은 그대로다.
  - 특수 효과(영역 원판·링, 얼음 결정, 열기 호·불씨)는 `AbilityPlanet._draw`, `sim_tick(t)`으로만 움직인다. 우주선 서리·붉어짐은 `Ship.show_ability`(modulate), 폭발은 `HeatBurst.gd`(결과 뒤 Tween, 시뮬 무관).
  - **HUD 열 게이지:** 화염 행성이 있는 스테이지만(`StageBase.has_heat_planet()`) 4번째 줄. 그 스테이지는 HUD가 y≈120까지 내려오므로 **x<370, y<130**에 출발 위치를 두지 않는다.
- **단원 4 오브젝트(T42):** 자기장 행성 = `AbilityPlanet`의 `ability` MAG + export `spin`(1 = 화면 시계, −1 = 반시계), 프리팹 `Planet_Magnet`. 영역(몸체 + `BodyClass.MAG_MARGIN`) 안이면 `_apply_abilities`가 속도를 `spin 합 × MAG_TURN × DT` 돌리고 `ship.rotation`도 맞춘다(속력 그대로, 가속 적분이 아니라 회전이라 속력이 늘지 않는다). 가스 구름 = `scenes/objects/space_objects/GasCloud`(Node2D, 중력·충돌 없음, export `radius` = 숨김 원 = 그림 반경, z 5로 우주선 위에 그림): 우주선 중심이 안이면 `ship.set_cloaked(true)`(선체·불꽃·전기 불꽃 숨김, HUD는 그대로), `StageBase.cloud_frames`를 센다. `_apply_abilities` 순서: 서리 → 자기장 → 열 → 구름. 전기 불꽃은 `Ship.show_ability(..., mag, frame)` → `MagSparks.gd`.
  - 능력 무효 대상 = `is_ability_object()`가 있는 노드(능력 행성 3종·구름, `GameState.item_fits`), 그 밖의 아이템은 중력원만. 구름처럼 중력원이 아닌 대상은 그룹 `item_target`(`StageBase.ITEM_TARGET_GROUP`)에 들어가 HUD 대상·`arm_item`에 잡힌다. 구름은 `body_radius` = `radius`(ItemMark·클릭 크기). 화염 판정은 `is_fire()`(`has_heat_planet`).
- **단원 6 오브젝트(T58):** 수치는 `BodyClass`(`SUN` 한 줄, `CORONA_*`·`FLARE_RAMP`, `SPRITE_*`).
  - `Sun`(`scenes/objects/space_objects/Sun.tscn`, Node2D, 그룹 `gravity_source`·`sim_mover`·`sun`): 등급 하나(블랙홀처럼), 배율 아이템 대상. 코로나 반경 = 몸체 + 20, 플레어 때 + 70(export `flare_period_seconds`·`flare_on_seconds`·`phase_seconds`, 펄서처럼 프레임 정수, 시작·끝 12프레임 램프). 반경이 바뀌어 Area가 아니라 `StageBase._apply_hazards()`(능력 다음·맵 밖 전)가 `corona_hits(ship)`(선체 캡슐 축 거리 < 반경)로 `CORONA` → 엔진 frames = 시뮬 fr − 1. 몸체 충돌은 따로 없다(코로나가 늘 덮음). 코로나·홍염은 `Sun._draw`.
  - 붉은 요정 = `AbilityPlanet` SPRITE + export `fan_dir_deg`(90 = 아래), 프리팹 `Planet_Sprite`. 영역 = 몸체 + 30 ~ 영향권, ±40°(중심 기준). `_apply_abilities`: 안이면 연료 += 0.25·DT(상한 = 탱크 `fuel_max`) + 열 0.8배(화염 영역이면 화염 값, 한 게이지). `has_heat_planet` = `is_hot()`(화염·요정). 능력 무효면 급유도 꺼진다.
  - `PlasmaStorm`(= `DriftObstacle` 상속, export `radius`, 자식 Hazard `STORM`, 충돌 = radius × 0.85): 고정 = `drift_velocity` 0, 공전 = `use_orbit`(왕복은 쓰지 않음, 사람 결정). 아이템 대상 아님.
  - 보호막 `SHIELD_BLOCKS`에 `CORONA`·`STORM`(코로나 안이면 `_update_shield`가 무적을 늘림).
- **단원 7 은하수 길(T64):** `MilkyWay`(`scenes/objects/space_objects/MilkyWay.tscn`, Node2D, 그룹 `ship_contact`·`sim_mover`, export `points` = 조절점 오프셋, 첫 점 입구·끝 점 출구, 노드는 돌리거나 키우지 않음). 길 = 균일 Catmull-Rom(끝 점 복제) × `BodyClass.MILKY_SUBDIV` 폴리라인 + 누적 길이(Path2D 안 씀, 시뮬과 같은 식). 탑승 = `ship_contact`에서 중심 거리 < `MILKY_GATE_RADIUS` + Reach → `Ship.board`(입구 점으로, 속력 그대로, 레일마다 한 번).
  - 탄 프레임(프레임 시작에 `ship.riding`)은 StageBase가 중력 합산·`sim_step`·`ship_contact`를 건너뛰고 `Ship.ride_step`(추진 = 속력만 + thrust_accel·DT, 상한 max_speed → s += 속력·DT → 끝을 넘으면 끝 점 + 접선 × 남은 거리로 내림). 프레임 끝에 타고 있으면 `_apply_abilities`도 건너뜀(서리·자기장·열·요정·구름 멈춤). Area 위험물·코로나·Goal·별·맵 밖·보호막은 그대로. 웜홀 끝점·정거장을 길 위에 두지 않는다.
  - 띠·흐르는 별 점(입구 → 출구)·출구 화살촉은 `MilkyWay._draw`(`sim_tick(t)`만), 입구 그림 `milkyway_gate.svg`(자식 `Gate`, 돈다).
- **단원 7 지자기 폭풍 + 오로라(T65):** `GeoStorm`(`scenes/objects/space_objects/GeoStorm.tscn`, Node2D, 그룹 `geo_storm`·`item_target`·`sim_mover`, export `radius`·`flip_seconds`(반주기)·`phase_seconds`·`decor`·`decor_size`). 중력·충돌 없음. `spin_at(frame)` = `posmod(frame + phase, 2h) < h` ? +1(시계, 초록) : −1(반시계, 보라)(펄서처럼 프레임 정수). `_apply_abilities`가 자기장 행성 다음에 영역 안(중심 거리 < radius)이면 `turn += spin_at(frame)`(같은 `MAG_TURN` 회전, 전기 불꽃). 능력 무효 대상(`is_ability_object`, `ability_on`). `decor = true`면 물리·그룹 없는 오로라 띠 장식. 커튼·림 화살촉·남은 초 점·번쩍임은 `_draw`(`sim_tick(t)`만, 새 SVG 없음). 영역은 작게(통과 < 반주기).
- **단원 8 바람(T74):** 바람 = 영역 안에서 고정 가속(`BodyClass.WIND_ACCEL` 120 px/s², 연료 안 씀). **중력과 같은 자리**(`StageBase._wind_accel`, sim_step 전, 그 프레임 시작 위치)에서 더해 속도 상한이 그대로 걸린다(능력 영역처럼 적분 뒤가 아니다). 중력 배율 아이템은 곱하지 않는다. 길 위면 없음. `StageBase.wind_frames`(테스트용). 직선 띠 = `WindBelt`(`scenes/objects/space_objects/WindBelt.tscn`, Node2D, 그룹 `wind_belt`·`item_target`·`sim_mover`, export `size`(x = 길이·바람 방향, y = 폭)·`accel`): 바람 방향 = 노드 로컬 +x(노드 `rotation`으로 돌린다), 판정 = `to_local` 사각형, `body_radius` = 짧은 변/2(ItemMark). 원형 = `AbilityPlanet` `WIND` + `spin`(1 = 시계), 프리팹 `Planet_Venus`: 고리 = 몸체 + `WIND_MARGIN`(30) ≤ d < 영향권 × `WIND_OUTER`(0.7), 가속 = 접선(`rel.rotated(+90°)`) × spin. 둘 다 능력 무효 대상(`ability_on`). 그림은 `_draw`(`sim_tick`만): 띠 = 보라 띠 + 옅은 초록 울타리 줄 + 흐르는 화살촉, 고리 = 연노랑 구름 호 + 화살촉. 테스트 배치에 정수 좌표 동률(경계·Goal 반경·맵 경계에 딱 닿는 프레임)이 생기면 엔진과 1프레임 어긋난다 → 시작 좌표를 1 px 옮긴다(`t74.py`).
- **단원 8 전파 돌풍(T76a):** `AbilityPlanet` `FRB` + export `burst_phase`(초), 프리팹 `Planet_Frb`. 판정용 파면은 `sim_time`과 같은 시계인 **프레임 정수**로 계산한다(그림은 `sim_tick(t)`에서 round(t·60))(`g = frame + round(phase·60)`, 번호 `g // FRB_PERIOD_F`, 반경 = 몸체 + 나이 × `FRB_STEP`, 영향권에서 사라짐) — 판정이 프레임 동률 없이 시뮬과 같게. 지남 = 직전 프레임 시작 위치(`StageBase._frb_prev`, `launch()`에서 초기화)는 파면 밖·이번 위치는 안 → 바깥 단위 × `FRB_PUSH`를 `/DT` 가속으로 **바람과 같은 줄**(`StageBase._frb_accel`)에 더해 상한이 그대로 걸린다. 파면 번호를 행성이 기억해 한 번만 민다(`_frb_last_wave`). 영역 능력이 아니라 `in_zone`은 늘 false(`_apply_abilities`에 안 걸림), 능력 무효면 `frb_push` 0. 테스트용 `StageBase.frb_pushes`(ReplayRunner OBJ 키 `pushes`). 그림 `_draw_frb`(예고 호·파면 링·잔물결, 아쿠아마린 `C_FRB`).
- **단원 9 번개 제트 셋(T80):** `AbilityPlanet` `BLUE`·`GIANT`·`TGF` + export `jet_dir_deg`(빔 방향, 0 = 오른쪽)·`jet_phase`(초), 프리팹 `Planet_JetBlue/JetGiant/JetTgf`. 수치 = `BodyClass` 제트 표. 판정은 모두 우주선 **중심** + 프레임 정수(`jet_age(f)`). 빔 = 축 거리 몸체 ≤ along < 끝, |옆| < `JET_HALF_W`. 블루 = `_wind_accel`(바람과 같은 자리, 적분 전)에서 빔 방향 `BLUE_ACCEL`(`jet_frames`). 자이언트 = `_apply_hazards`(코로나 자리, 적분 뒤)에서 켜진 빔 안이면 `JET`, `SHIELD_BLOCKS`에 들어가고 `_update_shield`가 겹친 동안 무적을 늘린다. TGF = 출발 뒤 **프레임 시작 위치**로 `_apply_tgf`(길 위 프레임 제외) → 섬광 프레임에 영역 안이면 `tgf_lock_until = frame + TGF_LOCK_F`, 그 전까지 추진 입력을 지운다(연료도 안 씀, 길 위 추진도 막힘). 셋 다 `in_zone` false(`_apply_abilities` 밖), 능력 무효면 꺼짐, 중력 아이템은 중력만. 블루·자이언트 몸체 스프라이트는 빔 방향으로 돈다(`_orient_sprite`, 그림만). 잠김 표시 = `Ship_Player.show_lock` → `TgfLock.gd`(frame 기준).
- **피날레 구간(T85, 선택):** 스테이지 직속 자식 `FinaleZone`(`scenes/objects/space_objects/FinaleZone.tscn`, export `radius`·`points` = 노드 기준 조절점)이 있을 때만 켜진다(`StageBase.finale`). 출발 뒤 `ship_contact` 다음(능력·위험·맵 밖 전)에 우주선 **중심** 거리 < `radius`면 `_start_finale`: `finished = true` + `record_clear`·플레이 시간(= `win()`과 같은 기록, 별·연료는 진입 순간) + `finale_started` → 그 프레임 `frame++` 뒤 `frame`은 멈춘다(리플레이 frames = 진입). 이후 `_physics_process`는 `_finale_step`만(이동체는 `(frame + age)·DT`로 계속 돎, 입력·중력·충돌·맵 밖 없음 — `finished`라 `game_over`·`win`·별도 무시): 경로 = [진입 위치, 진행 방향 한 점] + `points` + Goal의 Catmull-Rom, 속력 → `BodyClass.FINALE_SPEED`, 도착 + `FINALE_HOLD` 뒤 `stage_cleared`(결과 패널). 볼거리(빛줄기·조절점 빛 고리·번개·별똥별·Goal 섬광)는 `FinaleZone._draw`, 진입 뒤 프레임 수만으로 결정적. 시뮬: 경로 모드는 없다(탐색은 진입 원을 Goal처럼). 진짜 물리 모드(ride)는 `sim19` opt-in `lay['fin']`(T89, 아래). 테스트 `T85_Finale.tscn` + OBJ `finale_*`(키 `star` = 기대 별).
  - **피날레 기믹 = 진짜 물리(사람 결정 2026-12-09, Stage 50):** 피날레는 "보이는 지점"도 "연출"도 아니고 **맵에 놓인 실제 기믹을 게임 물리 그대로 타고 가는 길**이다. `FinaleZone.ride = true`: 진입 원은 그리지 않고(`show_gate` 기본 false), 진입 뒤 `_finale_ride_step`이 입력 없이 평소 물리(중력·`_wind_accel`(바람·블루 빔)·`_frb_accel`·접촉 오브젝트·은하수 길 `ride_step`)만 돌린다. `finished`라 충돌·위험·맵 밖은 무시. 속도 상한은 `ride_max_speed`(900). Goal 중심 거리 ≤ `GOAL_REACH` 44면 도착(`finale_arrived`), 맵 밖(bounds_margin) 또는 `ride_max_frames`(600)면 그대로 끝(실패 없음) → `FINALE_HOLD` 뒤 `stage_cleared`. `boosters`(AbilityPlanet NodePath 배열) = 피날레 무대 장치: `_ready`에서 deferred로 중력·`ability_planet` 그룹·충돌을 빼 퍼즐 길·리플레이에 영향이 없고, 진입 순간 `arm_jets`가 중력·능력을 다시 켠다(충돌은 끈 채). 은하수 길 같은 접촉 오브젝트를 피날레 입구로 쓸 때는 **판정 원 안**(원 가장자리까지 거리 > 탑승 거리 38)에 둔다 — 퍼즐 중엔 닿을 수 없다. 같은 프레임이면 피날레 판정이 접촉 판정보다 먼저다. 볼거리 그림(빛줄기·번개·별똥별)은 ride가 false일 때(T85 경로 모드)만. 여러 진입 상태가 모두 Goal에 닿는지는 엔진 하네스로 확인한다(Stage 50 문서). **ride가 돌리지 않는 것:** `_apply_abilities` 전부(자기장·지자기 회전, 서리, 열, 요정 급유, 구름), TGF 잠김, 추진 → 정거장·요정 보급은 피날레에서 효과 없음. 웜홀은 Area 신호라 돈다. **시뮬(T89):** `sim19.run`의 `lay['fin']` = dict(p, r, G, vmax 900, maxf 600, boosters = 블루 planet dict) — 진입 뒤 추진·능력 영역·실패·별 건너뜀, 부스터는 진입 뒤만, 도착 1 / 맵 밖 12 / 시간 13, 출력 `fin_f`·`fin_age`. Stage 50 대조 `tools/stage_sim/t89.py`(엔진과 진입·나이 같음, 별 나이 ±1).
- **큰 맵 카메라(T48):** `StageBase.is_big_map()` = `world_bounds`가 뷰포트보다 한 축이라도 큼(크기 하드코딩 금지). 큰 맵이면 `_setup_camera_limits`가 우주선 Camera2D를 끄고 `StageCamera`(`scenes/core/StageCamera.gd`, 노드 이름 `StageCamera`) + `GoalArrowLayer/GoalArrow`(`scenes/ui/GoalArrow.gd`, 화면 밖 Goal 가장자리 화살표) + `MapEdge`(맵 테두리)를 코드로 붙인다. 작은 맵은 예전 그대로(우주선 카메라 + limit).
  - 준비 단계: 전체 보기(`fit_zoom` = min(뷰/맵), 상한 1.0)로 시작, 휠(마우스 아래 점 고정, ×1.15)·아무 버튼 드래그·방향키(화면 900px/초)·`F` 전체 보기. 중심은 `clamp_center`로 늘 맵 안(보이는 폭이 맵보다 넓은 축은 맵 가운데). 출발하면 `FOLLOW_BLEND_FRAMES`(30) 동안 배율 1.0 + 우주선으로 옮기고 지수 따라가기. R = 씬 재로드라 전체 보기. 리플레이 모드·결과 뒤에는 둘러보기 입력 없음.
  - 보이는 것만 바꾼다(시뮬·리플레이 무관). 카메라 위치는 `_physics_process`·입력 처리에서만 바꾼다. 왼쪽 클릭 누름은 HUD 아이템 걸기가 받고 카메라는 움직임(드래그)만 본다. HUD `_to_world`는 canvas transform 역변환이라 배율·이동이 있어도 클릭이 맞는다.
  - HUD는 큰 맵 준비 단계에만 둘러보기 안내 줄(`_look_hint`, 기본 안내 위 y−60). 시험 = `scenes/tests/BigMapTest.tscn`(2304×972, STAGES 밖) + FlowRunner `_check_big_map`(`_open_scene`으로 직접 붙인다).
- **천체 크기 등급(T15b):** 행성·위성은 `size_class`(SMALL/MEDIUM/LARGE)만 고른다. 반경·중력·영향권·최소 거리·링 색은 `scenes/core/BodyClass.gd` 표 한 곳에만 있고, 블랙홀은 한 종류다. 스테이지 씬은 덮어쓰지 않는다(`loop/checks.sh` C10). 등급 비교 화면: `scenes/tests/BodyClassPreview.tscn`.
- 행성 흔들림은 `PlanetGravity.bob_amp/bob_speed`(기본 0).
- 웜홀: `WormholeEndpoint`(Area2D) 두 개가 `partner_path`로 서로를 가리킨다. 들어간 끝점의 `arrival_offset`을 짝 위치에 더해 도착하고 속도는 유지한다. 짝 관계는 `WormholeLink`(점선 장식)로 보여 준다. 쌍이 둘 이상이면 쌍마다 색을 다르게 한다(T18): 끝점 `Sprite2D.texture` = `wormhole.svg`(파랑) / `wormhole_amber.svg`(주황), `WormholeLink.pair_style` 0/1(점선 색 표는 스크립트 안).

## 목표 규약 (T2 이후 필수)

### 물리 & 결정성
- 물리는 60 Hz `_physics_process`로 돈다. 움직이는 모든 오브젝트는 스테이지의 `sim_time`을 쓴다.
  - `sim_time = frame * DT`(물리 프레임마다 1/60초).
  - 각 오브젝트는 `get_tree().get_first_node_in_group("stage").sim_time`을 읽거나, 스테이지가 `tick(sim_time)`을 호출해 준다.
- `Time.get_ticks_*`, `randf()`(시드 없이), 그리고 `_process`에서 하는 위치 변경을 금지한다.
- 중력 공식은 역제곱이다: `a = dir * strength / max(dist, min_dist)^2`. 영향권(`radius`) 밖에서는 0이다.

### 그룹 (문자열 상수는 `GameState` 또는 각 스크립트 상단 const로)
| 그룹 | 의미 | 필수 메서드 |
|---|---|---|
| `stage` | 현재 스테이지 루트 (1개) | `game_over(reason)`, `win()`, `sim_time`, `frame` |
| `player` | 우주선 | `add_external_accel(a)` |
| `gravity_source` | 중력을 내는 모든 것 (행성, 위성, 블랙홀) | `get_gravity_accel(world_pos) -> Vector2` |
| `sim_mover` | sim_time으로 움직이는 것 (행성 흔들림, 위성, 장애물) | `sim_tick(t)` |
| `hazard` | 닿으면 실패 | (Area2D, `death_reason` export) |

### 실패 사유 코드 → 한국어 문구 (HUD에 표시)
| 코드 | 문구 |
|---|---|
| `PLANET_COLLISION` | 행성에 충돌했습니다 |
| `MOON_COLLISION` | 위성에 충돌했습니다 |
| `HAZARD` | 장애물에 부딪혔습니다 |
| `BLACK_HOLE` | 블랙홀에 빨려 들어갔습니다 |
| `MAP_OUT` | 우주 미아가 되었습니다 |
| `PULSAR_COLLISION` | 펄서에 충돌했습니다 |
| `HEAT` | 과열로 폭발했습니다 |
| `CORONA` | 태양 코로나에 타 버렸습니다 |
| `STORM` | 플라즈마 폭풍에 휩쓸렸습니다 |

### 스테이지 씬 구조 (필수 노드)
```
StageN (Node2D, StageBase.gd)  — export: stage_id, display_name, fuel_seconds,
                                  world_bounds, solution_thrust,
                                  launch_frame(기본 0), max_speed(기본 410, _ready에서 ship에 넣음)
├─ Ship (Ship_Player.tscn 인스턴스)
├─ Goal (Area2D)
├─ StarPickup (StarPickup.tscn 인스턴스, T12부터)
├─ <오브젝트들>  (gravity_source / hazard 그룹으로 자동 인식, 이름 자유)
├─ BG (CanvasLayer, starfield)
└─ HUD (scenes/ui/HUD.tscn 인스턴스, 루트의 직접 자식)
```

### 솔루션 리플레이
- **별 해법 두 개(T22, Stage 11~):** `solution_thrust`(기본, 별을 지나지 않음) + `star_solution_thrust`·`star_launch_frame`(별 해법, 게임 플레이에는 안 쓰임). ReplayRunner가 별 해법을 `solution_thrust`·`launch_frame` 자리에 넣어 `<id> STAR` 줄로 돌린다. 1~10은 별 해법이 비어 있고 기본 해법이 별을 먹는다(예외: Stage 9는 T39부터 두 개 형식). checks.sh C8이 11~에 둘 다 요구한다.
- `solution_thrust: PackedInt32Array`의 형식은 `[start_frame, end_frame, start_frame, end_frame, ...]`이다.
  - 프레임은 스테이지 로드 이후의 **절대** 물리 프레임 번호다(준비 단계 포함).
  - 출발 프레임은 `launch_frame` export다. 리플레이(`ThrustInput.replay(sol, launch_frame)`)는 그 프레임에 자동 출발한다. IDLE = 출발 프레임에 출발하고 추진 없음.
  - start는 포함, end는 제외한다.
- 리플레이 모드에서는 키보드 입력을 무시한다.
- 해법을 찾는 방법은 자유다. 수동 플레이 기록, 탐색 스크립트 모두 된다. 다만 최종 값은 스테이지 씬과 스테이지 문서 **양쪽**에 기록한다.
- ReplayRunner 출력 형식은 `[REPLAY] <stage_id> WIN frames=<n> fuel_left=<0.00> star=<bool>` 또는 `[REPLAY] <stage_id> FAIL(<reason>) frames=<n>`이다.
  - 스테이지마다 해법 2회 + 무추진(`IDLE`) 1회, 그 뒤 `ITEM_TESTS`(아이템 없음 1회 + 걸고 2회), `OBJECT_TESTS`(오브젝트 테스트 씬 ×2, `only_stage="objects"`면 이것만). 마지막 줄 `[REPLAY] DONE all_win= deterministic= idle_fails= all_star= base_no_star= items_deterministic= items_effect= objects_ok=`(all_star = 별을 증명하는 해법이 별을 먹음, base_no_star = 두 해법 스테이지의 기본 해법이 별을 안 먹음).
  - 실행: `project_run(mode="custom", scene="res://scenes/tests/ReplayRunner.tscn")` → `logs_read(source="game")`. 무추진이 실패하지 않으면 `max_frames`(7200=120초)까지 돈다.
  - 빠른 실행(해법 탐색·리플레이): 콘솔 exe `--headless --fixed-fps 60 --path . res://scenes/tests/ReplayRunner.tscn`은 실시간 대기 없이 1초 안에 끝난다(T13b). 후보 해법을 여러 개 돌리는 임시 씬도 이렇게 돌리고 지운다. FlowRunner는 헤드리스에서 "restart frame 0" 검사가 타이밍 차로 실패하므로 에디터 `project_run`으로 판정한다.
  - **헤드리스 한 스테이지씩(T64):** 임시 씬 스크립트 = `extends ReplayRunner` + `_init`에서 `only_stage = OS.get_cmdline_user_args()[0]`·`hold_frames = 0` + `_ready`에서 `await super._ready(); get_tree().quit()`(quit이 없으면 DONE 뒤 끝나지 않아 timeout까지 기다린다). `seq 1 34 | xargs -P 4`로 1~34 약 18초, `-- objects`면 OBJ만.
  - export `only_stage`(id)로 한 스테이지만, `hold_frames`로 결과 패널 유지 시간을 바꾼다(스크린샷용 임시 씬).
- 해법 탐색용 Python 복제 시뮬: `tools/stage_sim/` (게임 빌드에 포함되지 않는다). 공용 `sim3.run`·`sim5.run`은 `launch_frame`·`max_speed` 인자를 받는다(기본값 = 1차 결과).
  - T15b~: `simb.run`(등급 표 값, 행성·위성·블랙홀·표류 소행성·웜홀을 한 번에) + `goalmapb`(Goal 후보 지도) + `evalb`(WIN 창 요약). 등급 표를 바꾸면 `simb.py` 상단 표도 같이 바꾼다.
  - T16~: `sim8b.run`(T15c 판정: 선체 캡슐 vs 그림×0.85, Reach 18, 정지 천체) + `goalmap8b`(래스터 Goal 지도, 배치 하나 0.1초) + `check8`(창 표·방치·중력 끔). `simb`는 T15c 전 판정이다.
  - T17~: `sim9.run`(= sim8b + 소행성: 표류 `p,v,period,phase` 또는 공전 `orbit=(cx,cy,R,w,phase)`) + `scan9b`(근점 점화 엄격 필터) + `orbit9`(WIN 궤적 고정, 이동체 위상만 재기) + `check9`(필수성 표).
  - T16 재설계(2026-12-04): `scan8s`(두 구간 vs 단일 구간 래스터 Goal 지도 + 행성 제거 필터) → `ver8s`(정밀 필수성) → `an8`(두 구간 창 표) → `star8`(별 자리). `sim8b.run`의 `A2,B2`가 둘째 추진 구간이다.
  - T17 재설계(2026-12-04): `sim9m.run`(행성 + 공전 달 여러 개, 해법마다 출발 L, `moon_on`으로 달 끄기, `raster=True` Goal 지도) + `scan9m`(두 달 배치 탐색: 달 하나씩 끄면 WIN 0, 바로 출발 WIN 0). 옛 `sim9`·`scan9b`·`orbit9`·`check9`는 근점 점화 Stage 9용이다.
  - T18~: `sim10.run`(= sim9 + 웜홀 `worm=[dict(p, partner, off)]`, `lag` 인자 = 엔진 Area 지연). 지금 가장 완전한 시뮬이다. 웜홀 고르기 Stage 10: `t18map`(웜홀 없이 닿는 곳 ASCII 지도) → `t18s`(웜홀 두 쌍 배치 탐색) → `t18v`/`t18c`(배치 하나의 길이별 결과·창 표·검사). `check10b`는 옛 근점 점화 Stage 10용이다.
  - T23~: `sim11.run`(= sim10 + `pulsar=[dict(p,on,off,phase)]`·`refl=[dict(p,ang,len)]`·`charger=[(x,y)]`, 끄기 인자 `pulsar_on_flag`·`refl_on`·`charger_on`, 결과 7 = 펄서). 단원 2 스테이지는 이것으로 탐색한다. 프레임 비교: Area 결과 = 시뮬 `fr`, MAP_OUT = `fr − 1`. 펄서 코어 충돌(`PULSAR_COLLISION`)은 엔진 = `fr + 1`(T24, Stage 11 방치).
  - T24 Stage 11(펄서 입문): `t24r`(칸 지도로 (출발 L × 길이) WIN 덩어리가 넓은 Goal 찾기) → `t24g`(Goal 넣고 정확 평가: WIN·침식·저연료·늘 켜짐/끔) → `t24star`(별 자리) → `t24tab`(표) → `t24c`(최종 검사). 펄서 스테이지는 출발 위상 한 주기를 다 훑는다.
  - T40 Stage 11 재작업(4차 타이밍 기준): `t40s`(무작위 배치 + 칸 지도 거름) → `t40`(1프레임 격자 정확 측정: good L·펄서 제거 같은 L·별 창) → `t40star`(별 자리). 배치는 `lay40.txt`.
  - T25 Stage 12(반사판 입문, 정지 배치): `t25r`(행성 하나 + 반사판 하나 무작위 배치, 반사판 끔·중력 끔으로 못 닿는 칸에서 (추진 시작 × 길이) WIN 덩어리) → `t25g`/`t25tab`/`t25row`(Goal 넣고 평가·표·길이별 결과) → `t25star` → `t25c`(최종 검사). 추진은 진행 방향뿐이라 중력이 없으면 경로 = 직선 + 반사다.
  - T26 Stage 13(충전 정거장 입문, 정지 배치): `t26r`(행성 하나 + 정거장 하나, WIN 궤적 행성 중심 72px 이상·Goal 행성에서 180px 이상) → `t26two`(정거장 끔 + 두 구간 합 = 지급량 WIN, 0이어야 함) → `t26g`/`t26row` → `t26slow`(느린 쪽 별)/`t26star`(빠른 쪽 별) → `t26c`(최종 검사). 시뮬 `used` = 1 − 남은/지급량(충전이 있으면 누른 시간이 지급량보다 길 수 있다).
  - T27 Stage 14(펄서 + 반사판): `t27r`(경로 모양을 정한 구조 무작위 탐색 + 칸 지도, 병렬·`HIT` 즉시 출력) → `t27g`(Goal 정밀: 늘 켜짐/끔/반사판 끔, 펄서 거리) → `t27md`(L × 길이 WIN 표) → `t24star`(별) → `t27c`(최종 검사, `map` 인자로 창 표).
  - T28 Stage 15(반사판 + 충전 정거장, 사람 결정 (b)): `sim11`에 `lay['margin']`(= `StageBase.bounds_margin`, 기본 160). `t28v`(판 → 정거장 → 행성 구조 무작위 + 칸 지도, 정거장 끔은 판 뒤 늦은 추진까지, HIT에 거친 두 구간 수) → `t28two`(정거장 끔 두 구간, A를 나눠 5분 안) → `t28vc`(최종 표·필수성) → `t28star`(별 자리). 셋 조합 실패 도구(`t28b`·`t28c`·`t28e`·`t28o`~`t28t` 등)는 `docs/stages/stage15.md` "탐색 근거".
  - T30~: `sim12.run`(= sim11 + 능력 행성: `planets` 항목에 `ab='ice'|'fire'|'mag'`(T42, + `spin`), `clouds=[dict(p, r)]`(T42), `ability_on=False`로 능력·구름 숨김만 끔, 결과 8 = HEAT, 출력 `heat`·`peak_heat`·`frost_f`·`mag_f`·`cloud_f`). T42 테스트 배치 = `t42.py`(엔진 OBJ 줄과 프레임·숨김 프레임 일치). 단원 3 스테이지는 이것으로 탐색한다. 프레임 비교(`t30.py`): Goal WIN = 시뮬 fr, 몸 충돌(행성·펄서 코어) = fr + 1, MAP_OUT·HEAT = fr − 1. 능력 영역은 중력 우물 깊은 곳이라 "한 번 스치면 살고, 궤도를 돌면 터진다/붙잡힌다"가 기본 모양이다(`t30s` 배치 탐색).
  - T31 Stage 16(얼음 입문, 정지 배치): `t31r`(출발 + 얼음 행성 하나 무작위 + 칸 지도, 점수 = min(WIN 수, 얼음 끔에서만 닿는 수)) → `t31g`(Goal 넣고 A × N 표: 얼음 켬/끔/중력 끔) → `t31plot`(궤적 그림) → `t31star`(한 구간 별)/`t31star2`(두 구간 별) → `t31sw`(별 창) → `t31c`(최종 검사).
  - T32 Stage 17(화염 입문): 멀리서 스치는 배치(`t32r`)는 과열이 거의 안 생겨 버림 → `t32o`(우주선을 화염 행성 곁 접선 속도로 출발 = 묶인 궤도, 방치 HEAT 필수, 점수 = 첫 근점 25프레임 전에 미는 WIN − 근점 근처 WIN/2) → `t32tab`(A × N 글자 지도: 화염 켬/끔/중력 끔) → `t32star`(첫 바퀴 WIN 일부만 지나는 별) → `t32c`(최종 검사).
  - T33 Stage 18(얼음 + 화염): `t33r`(두 능력 행성 무작위 + 칸 지도, 모드 0~5·점수 `both`/`chain`/`chain2`/`brake`/`wait`, `strip(lay,'ice'|'fire')` = 그 행성 능력만 끔) → `t33goal`(배치 하나의 Goal 자리 정밀 지도) → `t33tab`(A × N 글자 지도: 둘 다 켬/얼음 끔/화염 끔) → `t33plot`(궤적 그림, 켬/얼음 끔/화염 끔) → `t33star` → `t33c`(최종 검사). `t33two`는 두 구간(연료 나누기) 탐색(실패, `docs/stages/stage18.md`).
  - T34 Stage 19(능력 행성 + 단원 2 오브젝트): `t34r`(능력 행성 하나 + 반사판/정거장 하나, 오브젝트는 오브젝트 없는 궤적 위 한 점, 조합 인자 `fire-refl|fire-ch|ice-refl|ice-ch`, `obj_off(lay)` = 그 오브젝트 끄기 인자) → `t34goal`(Goal 정밀, `brake` = 능력이 있어야 닿는 WIN 순) → `t34tab`(A × N 글자 지도: 켬/능력 끔/오브젝트 끔) → `t34plot` → `t34star` → `t34c`(최종 검사, 인자 = 별 자리 비교).
  - T35 Stage 20(화염 탈출 + 서리 제동): `t35r <seed> <초> [17]`(화염 + 얼음, 얼음은 얼음 없는 탈출 궤적 위 한 점 옆, `17` = Stage 17 출발을 90° 회전·거울로) → `t35goal`(Goal 정밀: 얼음 켬에서만 닿는 WIN·얼음 끔 닿음·화염 끔에서만) → `t35sw <연료> <dx> <dy> [Amax]`(연료·얼음 자리 훑기, 하나 ~3초, Amax 200이면 ~5초) → `t35tab`(A × N: 켬 | 얼음만 끔 | 화염만 끔) → `t34plot` → `t34star` → `t35c`(최종 검사).
  - T43 Stage 21(자기장 입문, 정지 배치): `t43r <seed> <초>`(출발 + 자기장 행성 하나 무작위 + 칸 지도, 좋은 칸 = 자기장 끔·행성 제거로 못 닿음, Goal이 행성 뒤면 점수 2배) → `t43g`(A × N 표: 켬/자기장 끔/제거/중력 끔) → `t43plot`(켬 실선/끔 파선) → `t31star`(별) → `t43c`(최종 검사).
  - T44 Stage 22(자기장 둘 방향 고르기, 정지 배치): `t44r <seed> <초>`(출발 + spin 반대 자기장 행성 둘 + 칸 지도 5벌, 상위 칸은 Goal 넣은 `exact` 재검: 방치 WIN 0·맞는 행성(R) 끔/전부 끔/제거 0·틀린 행성(X) 끔 새 WIN) → `t44g`(A × N 표) → `t44plot`(켬/R 끔/X 끔) → Goal 자리 훑기 → `t44star`(별, 끝까지 꾹은 A 20% 미만만) → `t44c`(최종 검사). 행성별 자기장 끔 = `t44r.strip(lay, i|'all')`.
  - T45 Stage 23(가스 구름 입문, 정지 배치): `t45r <seed> <초>`(출발 + 보통 행성 + 방치 궤적의 영향권 구간 위 구름 무작위 + 칸 지도 2칸 팽창, 좋은 칸 = 구름 밖 결정 계획 0) → `t45g`(1프레임 정밀: `D` = 시작 또는 손 떼기(끝까지 꾹 제외)가 구름 안, noD WIN 0이어야 함) → `t45plot` → `t45goal`(Goal 자리 훑기, noD 0) → `t31star`(별) → `t45c`(최종 검사).
  - T46 Stage 24(자기장 + 반사판, 정지 배치): `t46r <seed> <초> <refl|ch>`(t34r 생성을 자기장으로, `score` = 행성 제거(중력·자기장 끔)·판 끔·자기장 끔으로 못 닿고 끝까지 꾹 아닌 WIN 70%+ 수) → `t46g`(A × N 표: 켬/자기장 끔/판 끔/제거/중력 끔) → `t34goal … brake`(Goal 훑기) → `t46plot`(궤적 + 판) → `t46star`(별, 끝까지 꾹 A 20% 미만) → `t46c`(최종 검사).
  - T47 Stage 25(자기장 + 구름, 정지 배치): `t47r <seed> <초>`(`t45r.cells` 칸 지도 + noD 0 + 행성 제거·중력 끔 못 닿음 + 자기장 끔 닿음 10% 이하) → `t47g`(1프레임 정밀: WIN·noD·자기장 끔·제거·중력 끔·별) → `t45plot`(궤적) → `t47star <기본 N> [frac]`(별 WIN이 기본의 frac 이하) → `t47c`(최종 검사).
  - T49 Stage 26(첫 큰 맵, 두 구간 이어 붙이기): `t49lib`(24px 래스터) · `t49a <seed> <초>`(구간 1: 출발 + P1 + 정거장 자리) → `t49b "<구간1>" <seed> <초>`(구간 2: 자기장 행성 + Goal 칸) → `t49goal`·`t49sweep`·`t49row`(A × d 창) · `t49g`·`t49pos`·`t49star2`(별) → `t49c`(최종 검사·표).
  - T50 Stage 27(큰 맵, 속도 상한으로 구간 1 수렴): `sim12` 출력 `bounce_f`(첫 반사 프레임). `t50a <seed> <초>`(출발 + 화염 행성, 상한까지 민 계획이 모두 같은 방향으로 나감) → `t50b <배치> <seed> <초>`(반사판 + 자기장 행성 + Goal 칸, 12px 래스터 `t50s.ras`) → `t50e`(정밀 표) · `t50goal`(Goal 훑기) · `t50star`(별 칸, 래스터는 Goal을 끄므로 정밀 재검) · `t50plot`(궤적 PNG) → `t50c`(최종 검사·표). 배치 후보 = `t50lays.py`. `t50r`·`t50s` 무작위 전체 배치는 실패 기록(`docs/stages/stage27.md`).
  - **T58~: `sim14.run`(= sim13 + `sun=[dict(p, period, on, phase, item)]`(결과 10 CORONA) · planets `ab='sprite'`(+`fan` 도, 출력 `sprite_f`) · `storm=[dict(p 또는 orbit, r)]`(결과 9 STORM)).** 테스트 표 = `t58.py`(엔진 OBJ와 일치). 31~ 스테이지는 이것으로 탐색한다.
  - T59 Stage 31(태양 입문, 정지 태양 = 경로가 L 무관): `t59s <seed> <수> <out> [꾹 비율 연료0 연료1 vmax 최소길이]`(길이별 궤적 1번 + L마다 코로나 판정 `die_t`, 24px Goal 칸) → `t59s2`(Goal + 별 동시) → `t59g`(Goal 미세 조정, 플레어 끔) → `t59c`(1프레임 정밀 표·끔·아이템). 빠른 탐색은 2프레임 표본이라 꼭 `t59c`로 재검. 태양 스침은 상한 410에 걸리기 쉬워 `max_speed`·`vmax` 600.
  - **T65~: `sim16.run`(= sim15 + `geo=[dict(p, r, flip, phase, item)]`, `geo_on=False` = 끔, 출력 `geo_f`).** 테스트 표 = `t65.py`(엔진 OBJ와 일치, MAP_OUT = fr − 1). 37~ 스테이지는 이것으로 탐색한다.
  - **T74~: `sim17.run`(= sim16 + `wind=[dict(p, size, ang, acc, item)]`·`planets` 항목 `ab='wind'`(+ `spin`), `wind_on=False` = 끔, 출력 `wind_f`).** 테스트 표 = `t74.py`(엔진 OBJ와 일치). 41~ 스테이지는 이것으로 탐색한다.
  - **T76a~: `sim18.run`(= sim17 + `planets` 항목 `ab='frb'`(+ `phase` 초), `frb_once=False` = 기억 끔(대조용), 출력 `frb_n`·`frb_f`).** 테스트 표 = `t76a.py`(엔진 OBJ와 결과·프레임·`pushes` 일치, 첫 시도 일치). 42~ 스테이지는 이것으로 탐색한다.
  - **T80~: `sim19.run`(= sim18 + `planets` 항목 `ab='blue'|'giant'|'tgf'`(+ `dir` 도·`phase` 초), `jet_on=False` = 제트 끔(대조), 출력 `jet_f`(블루 빔 프레임)·`lock_f`(TGF 잠김 프레임), 자이언트 실패 = 결과 11 `JET`(엔진 frames = fr − 1, 보호막 막음)).** 테스트 표 = `t80.py`(엔진 OBJ와 결과·프레임·`jetf`·`locked` 일치, 첫 시도 일치). 46~ 스테이지는 이것으로 탐색한다.
  - T66 Stage 36(레일 + 소행성 흐름, 정지 천체 = 경로가 L 무관): `t66x`(길이별 건널목 통과 프레임) → `t66g`(Goal 칸, 길이 연속 구간) → `t66q`(흐름 `t66m.lane` 속도·간격·무리·위상 훑기) → `t66c`(1프레임 표, 씬 반올림 값) → `t66star` → `t66k`(끔·아이템) → `t66f`(저장 해법 엔진 프레임). 궤적 그림 `t66p`.
  - T67 Stage 37(지자기 폭풍 입문, 정지 천체): `t67g <seed> <수>`(Goal 칸 지도: 칸 점수 = 출발 창, 그 L의 WIN 길이 비율 ≤ 70%, 0.5초 안·무추진·폭풍 끔 칸 제외) → `t67m`/`t67row`(L × N 글자 지도, 별 S) → `t67gs`(Goal 자리 훑기: 무추진 바늘·WIN 길이 폭) → `t67c [items]`(1프레임 표·끔·아이템). `t67s`(Goal 무작위)·`t67star`(12px 칸 근사)는 실패 기록.
  - T68 Stage 38(큰 맵, 길 → 폭풍 → 반사판, 정지 천체): `t68a`(배치·레일 내림·폭풍 통과 방향) → `t68g`(`cover` = (L, N) 궤적 한 번으로 24px 칸마다 WIN, 끔 칸 제외) → `t68r <seed> <수>`(반사판 무작위 + 칸 점수, 판과 무관한 끔 칸은 `_t68/off.npy` 한 번) → `t68c [step] [off] [items]`(1프레임 표, env `T68G`·`T68S`·`T68F`) → `t68star`(별 칸, 꾹이 별을 먹는 칸 거름).
  - T69 Stage 39(블랙홀 근점 점화, 작은 맵, 정지 배치, L 0): `t69a`(배치 `mk(bh, E, ang, P, cls, G, star, fuel)`: 길 = 입구 (220,540) → (300,540) → E − u·110 → E, `peri` = 방치 근점 프레임·거리·속력) → `t69r <seed> <수>`(블랙홀·길 끝·행성 무작위, 길 끝 방향은 근점 38~52px가 되게 훑음, 행성이 접근을 휘면 버림, 칸 점수 = 이른 추진(A+N ≤ 근점−20, 길 위 포함)·방치·블랙홀 제거·길 없앰 WIN 0인 칸의 A 창, **N은 0~30 전부** — 6 간격이면 짧은 이른 추진 WIN을 놓친다) → `t69c [items] [rows]`(1프레임 A × N 표·끔·아이템, env `T69="bh;E;ang;P;cls;G[;별][;연료]"`) · `t69g`(Goal 칸: 꾹 비율·N 폭·마지막 WIN A) · `t69star <A> <N> [최소 비율]`(별 칸).
  - T70 Stage 40(큰 맵, 위로 출발 → 폭풍 색 문 → 길 → 행성 한 바퀴 → 반사판 → 밀어 Goal, 길 뒤는 정지 = 내림 기준 A × N 표): `t70a`(폭풍 출구 방향, L마다) → `t70b`(`mk(E, ang, planets, refl, G, star, fuel)`, 길 = 입구 (426,375) → … → E, env `T70RAIL=2` = 최종 둥근 꼭대기) → `t70r <seed> <수>`(길 끝·행성 무작위 + 반사판은 방치 궤적 위 한 점, Goal 칸 점수 = A 창, 방치·판 끔·행성 제거·초록 아닌 L 출발 칸 제외) → `t70c [off] [items]`(1프레임 A × N 표, env `T70="Ex,Ey;ang;Px,Py;Rx,Ry;rang;rlen;Gx,Gy[;Sx,Sy][;연료]"`·`T70C`=행성 등급) → `t70gs`(Goal + 별 쌍, 첫 방문 순서) · `t70star`(별 칸, env `T70AMIN`·`T70FR`) → `t70l <A> <N> <별A> <별N>`(출발 L 창·L<30·출발과 함께 밀기) · `t70p <png> "A,N …"`(궤적 그림).
  - T75 Stage 41(직선 바람 입문, 정지 배치, L 0 = 경로가 L 무관): `t75g <seed> <수>`(우주선 → 띠 → 행성 무작위 + 24px Goal 칸 지도, 칸 점수 = A 창(좋은 A = WIN N 연속 ≥ 9 또는 꾹, N 비율 ≤ 0.7), 제외 = 방치·바람 끔·A < 12 칸 **+ 2칸 팽창**) → `t75c [map|items|sol A N]`(1프레임 A × N 표·끔·아이템, env `T75` = 배치 json) → `t75star`(별 칸).
  - T76b Stage 42(전파 돌풍 입문, 정지 배치 + 주기 돌풍): `t76bg <seed> <수>`(출발 L × 길이 N, L은 행성 `phase + L/60`으로 바꿔 L 0에서 계산 = 엔진과 같음, env `GOFF=1` 중력 끔 칸 제외·`GMIN` Goal–행성 거리·`LMAX`·`FRAC`) → `t76bc [map|items|sol L N]`(env `T76B`, L 창은 주기 180 원형) → `t76bstar`(env `SMIN`). (T76 원형 바람 탐색 `t76c/g/star`는 지웠다.)
  - T77 Stage 43(맞바람 제동, 정지 배치, sim18): `t77g <seed> <수> [x]`(`t75g` 틀 + 맞바람 ±70°, 제외 = 방치·중력 끔·A < 12 칸 + 2칸 팽창(바람 끔 칸은 제외 안 함), 칸마다 띠 무효 A 창도 재서 "무효 창 ≥ 2 × 기본 또는 무효에서 방치·이른 추진 WIN"만 출력 = **6차 지름길을 첫 단계 조건에**, 셋째 인자 = 조건 없이 진단) → `t77c`·`t77star`(= `t75c`·`t75star` 복사, env `T77`).
  - T78 Stage 44(돌풍 + 직선 바람, 정지 배치 + 주기 돌풍, sim18): `t78g <seed> <수> [x]`(`t76bg` 틀 L × N + 띠, 제외 = 방치(2칸 팽창)·돌풍 끔(행성 `ability_off`, env `GOK` 계획 수까지 허용)·띠 끔(띠 `ability_off`, env `WOK`), 기본 L 창 60~`LMAX`이면 행성 `gravity_off` L 창도 재서 "제거 창 ≥ 2 × 기본 또는 제거에서 방치 WIN"만 출력. env `MODE=B` = **띠가 먼저**(출발 직후 띠 → 띠가 실어 간 길 옆에 FRB 행성) — 띠를 돌풍 뒤에 두는 기본 모드는 후보가 거의 없고 띠가 장식이 됐다, `MODE=B GOK=0`으로 12×55배치에 1개) → `t78c [map|items|sol L N]`(`t76bc` + 띠 끔·중력 제거 행, env `T78`) → `t78star`(`t76bstar` 복사). 행성이 아이템 바 뒤에 오면 위아래 거울(y → 648 − y, 띠 각 → −각)로 같은 결과.
  - T79 Stage 45(큰 맵 1400×756, 띠 → 은하수 길 → 정거장 → FRB, sim18): `t79a`(구간 1 고정: 띠가 길 입구로 들어 올림, `seg1(E, ang, fuel)`) → `t79g <seed> <수>`(길 끝·FRB·정거장 무작위 + Goal 칸, 계획 = L(위상 트릭) × N1(탑승 프레임 111부터 길 위) × N2(충전 다음 프레임부터, 두 번 돌림), 제외 = 방치·돌풍 끔·띠 끔·길 끔) → `t79c [items|sol L N1 N2|row L]`(정밀 표, env `T79FUEL`·`N2MAX`·`KMIN`·`LS`, 정거장 끔도 둘째 추진은 켠 판의 프레임 = 엔진 리플레이와 같음) · `t79b "x,y,cls"`(막이 행성: 길을 안 타고 이기는 계획 수) · `t79star`(별 칸, 별 먹는 거리 34 기준) · `t79sol L N1 N2 [item]`(엔진 절대 프레임, 위상 트릭 없음) · `t79plot`(궤적 PNG). **길이 있는 스테이지는 출발 직후 밀어 길을 놓친 계획(우회)도 꼭 잰다**(`t79b.bypass`).
  - T81 Stage 46(블루 제트 입문 + Large 행성, 정지 배치 L 0, sim19): `t81g <seed> <수>`(`t75g` 틀 A × N, 제외 = 방치(2칸)·제트 끔(env `DOFF` 칸)·이른 추진 A < `AMIN0`(env `DEARLY` 칸), env `TWO=1` = 블루 + 보통 행성 둘, `ALMIN` = 빔 안 평균 cos(속도, 빔 방향) 하한(`align`), `BACC`·`BREACH` = 블루 수치 실험, `PX0`·`PX1`·`PV` = 배치 범위) → `t81c [map|items|sol A N]`(`t75c` + 제트 끔, items = 행성마다 다섯 아이템, env `T81`·`T81A`) → `t81star`. **블루 빔은 행성에서 방사 방향이라 빔을 따라 지나는 길은 거의 없다** — 행성 하나 배치는 A가 판단이 안 되고(행성 전엔 언제 밀어도 같음), 두 번 밀기는 빔에 감속돼 붙잡혀 도는 궤도만 나왔다. 판단 둘은 "블루 → 보통 행성" 순서(이른 추진 = 덜 휨)에서 나왔다(TWO=1 DEARLY=1, 12×700배치에 2개).
  - T82 Stage 47(자이언트 제트 입문, 정지 배치 + 주기 빔 240, sim19): `t82g <seed> <수>`(`t76bg` 틀 L 0~239 × N, L = 행성 `phase + L/60`, env `GOFF=1`·`GMIN`·`LMAX`·`FRAC`·`TWO`) → `t82c [map|items|sol L N]`(`t76bc` + 제트 끔, env `T82`) → `t82star`. 엔진 제트 끔 대조는 행성 `ability_on = false`(tscn `ability = 0`은 ICE).
  - T83 Stage 48(TGF 입문, 정지 배치 + 주기 섬광 240, sim19): TGF는 추진만 지우므로 나쁜 L 폭 ≈ 고리 안에서 꼭 밀어야 하는 길이 + 섬광 12 → `t82g` 틀(`t83g`, 지름길 조건 = TGF 끔에서 닿음)은 창이 200~230으로 넓다. `t83h <seed> <수>`(빠른 후보: TGF 끔 한 번으로 칸마다 닿는 N 구간 [lo, hi], lo ≥ `NABS`, env `PX0`·`PX1`·`OFS`·`VS`·`FUELS`, 6 × 400배치 ≈ 40초) → 정밀 재검 `t83c [map|items|sol L N]`(env `T83`, `t82c` + TGF 끔) → `t83star`(약 4분, 5분 한도 가까움). 길게 밀어야 하는 칸 = 행성을 감아 되돌아오는 U턴. **잠김 뒤 다시 꾹(사람의 실제 조작)도 재야 한다**(`sol L 600`) — 시뮬 계획은 [0, N)만 밀어 잠김 뒤 남은 연료를 안 쓴다.
  - T84 Stage 49(블루 + 자이언트, 같은 맵 두 행성, 정지 배치 + 주기 빔 240, sim19): `t84g <seed> <수>`(`t82g` 틀, 행성 0 = 자이언트(L 위상 트릭)·1 = 블루, 제외 = 방치·블루 끔(블루 `ability_off`)에서 지나는 (L,N)이 기본의 `BOFF`(0.25) 초과 또는 끔 창 > 기본/2, 상위 칸에 강화(행성 0·1) 지름길 조건 = 강화 창 ≥ 2 × 기본 또는 강화 방치 WIN 창 ≥ 60, env `GEN=2` = 구조 생성(출발 직선 옆 블루 → 블루에 밀린 기준 경로를 자이언트 빔이 가로지름, 6 × 120배치에 후보 44), `NOSC=1` = 지름길 조건 없이) → `t84c [map|items|sol L N]`(`t82c` + 행성별 끔·아이템, env `T84`) → `t84star`(`t82star` + 행성 둘).
  - T86 Stage 50(큰 맵 1600×900, 49 핵심 + TGF + 바람 띠 + 피날레, sim19): `sim19`에 `lay['GR']`(Goal 판정 중심 거리, 기본 26 + Reach 18 = 44 → 피날레 진입 원 `radius`로 맞춤). `t86g <seed> <수>`(구간 1 = 49 핵심 고정, 구간 2 무작위 TGF(+ 바람) + 진입 칸, 계획 L × N1 × A2(둘째 추진 끝까지), env `NOWIND`·`CELL`·`DIL`·`LST`·`VMAX`·`R0/R1/R2` = TGF 능력 끔·제거·바람 끔 비율 상한) → `t86w <seed> <수>`(env `T86` 배치에 바람 띠 = 길, 한 번 추진 N, 진입 원 ≈ 2칸 원 팽창) → `t86c [sum|row L|items|phase|sol L N1 A2]`(정밀 표, env `T86`·`LS`·`NS`·`AS`·`AMAX`(0 = 한 번 추진만)) · `t86star`(길이로 가르는 별) · `t86star2`(두 번 밀기 별, env `N1S`·`DIN`·`DOUT`). 버린 구조·이유는 `docs/stages/stage50.md` 설계. **속도 상한에 걸리면 N이 달라도 길이 같다**(N ≥ 40이 3px 안) — 별은 길이 아닌 "기다렸다 밀기"로 가름.
  - **T64~: `sim15.run`(= sim14 + `rail=[dict(pts=[(x,y)…])]`(전역 조절점), `rail_on=False` = 레일 없음, 출력 `board_f`·`exit_f`).** 테스트 표 = `t64.py`(엔진 OBJ와 일치, 레일 Area 없음 → 레일 자체는 프레임 보정 없음). 36~ 스테이지는 이것으로 탐색한다.
  - T63 Stage 35 옛 큰 맵 시도(사람 결정 (나)로 버림): `sim14.run`에 선택 인자 `A3·B3`(셋째 추진). 실패 기록 도구 `t63a`(34 배치를 큰 맵에) · `t63s`(요정 → 영향권 밖 태양 → Goal, 큰 맵 칸) · `t63c <줄> <DY> "gx,gy;…" [B1]`(Goal 여러 개 정밀 표, `VMAX` 환경 변수) · `t63r`(스친 뒤 직선 → 반사판 해석 판정) · `t63g`(요정 → 반사판 → 태양) · `t63e`(셋째 추진) · `t63w`(요정 → 웜홀 → 태양 곁). 결과는 `docs/stages/stage35.md` "탐색 근거".
  - T63 Stage 35 웜홀 너머(작은 맵, 34 틀): `t63n_fan`(BASE = 34 배치) · `t63n [B1]`(궤적을 한 번 뽑아 Goal 칸 거름, `traces`/`first_hit`/`score`를 다른 도구가 import) → `t63ns`/`t63ne`/`t63ne2`(폭풍 자리, 막는 비율·짧은/긴 쪽) → `t63nw <입구> <출구 x범위> <y범위>`(env `ST`=폭풍, 출구 격자 + 출구 둘레 Goal) → `t63nx tab|off|info`(정밀 표, env `T63X="입구:출구:Goal:폭풍[:별]"`, 웜홀 lag 0·1 둘 다 WIN) → `t63nstar`(별 칸). 버린 안 기록: `t63nc`(구름) · `t63nr`(반사판) · `t63nh`(정거장) · `t63nd`(모이는 곳 방향 퍼짐).
  - T61 Stage 33(태양 + 공전 폭풍 둘, 플레어 끔): `t61s <seed> <수> <out>`(길이별 궤적 1번 + L마다 폭풍 판정 `storm_die`, 24px Goal 칸) → `t61s2`(같은 거름 + 태양 강화·약화 궤적으로 아이템 지름길 칸만, 폭풍 1~2개) → `t61i`(후보별 기본·아이템 창·길이 폭) → `t61c`(1프레임 정밀 표·끔·아이템, `t59.measure` 재사용) → `t61star`(별 길이 연속 10).
  - T56~: `sim13.run`(= sim12 + 아이템). 천체 아이템 = `planets` 항목 `item`(배율 5종·`ability_off`), 블랙홀 `lay['bh_item']`, 펄서·구름 항목 `item`. 우주선 아이템 = `run(..., ship_items=('fuel_boost','shield'))` 또는 `lay['ship_items']`, 출력 `shield_f`(깨진 프레임). 아이템 없으면 sim12와 같은 결과(`t42`·`t30` 확인). 테스트 표 = `t56.py`(엔진 OBJ와 일치). 31~ 스테이지는 이것으로 탐색한다.
  - T53 Stage 30(큰 맵, 네 오브젝트): 구간 1 = `t50a`(화염 + 상한) → `t53b <구간1 json> <seed> <초>`(그 길 위 웜홀 입구 + 출구 + 출구 직선 위 정거장 + 자기장 행성 + Goal 12px 래스터, 좋은 칸 = 출발 뒤 `GOODF` 안) → `t53c`(정밀 표·끔, 웜홀 lag 0·1) · `t53star`(별 칸) · `t53i`(해법·별 창 확인).
  - 이동체 타이밍 스테이지(T15~): `sim7.run`(numpy, 해법 수천 개를 한 번에) + `goalmap7`(지름길·바로 출발 WIN을 거르는 Goal 지도).
  - 별 자리처럼 엔진과 정확히 같은 좌표가 필요하면 시뮬 대신 엔진 궤적을 뽑는다: 임시 씬에서 `GameState.replay_mode=true`로 스테이지를 띄우고 매 `physics_frame`마다 `stage.ship.global_position`을 출력 → 콘솔 exe `--headless`로 실행(T12, 임시 씬은 지운다).

### 씬 전환
- 모든 전환은 `GameState`를 거친다: `goto_menu()`, `goto_stage_select()`, `goto_stage(id)`, `goto_next_stage()`, `goto_ending()`.
- 흐름: 시작(`startScreen/`) → 선택(`ui/StageSelect`) → 스테이지 → 클리어 패널(다음 / 마지막 칸(stage60)이면 엔딩 / 그 외 선택 — Stage 20 클리어 = 선택 3페이지, Stage 30 클리어 = 4페이지, Stage 40 클리어 = 5페이지, Stage 50 클리어 = 6페이지) → `ui/Ending` → 메뉴. 단원 끝 첫 클리어면 패널에 "단원 보상" 줄(`GameState.last_reward`, `record_clear`가 채움).
- 선택 화면은 `SLOT_COUNT=60`칸을 10칸(5칸 × 2줄) 6페이지로 나눈다(T22·T41·T57·T73·T90). 페이지 제목 = `UNITS`(단원 1: 1~10, 2: 11~15, 3: 16~20, 4: 21~25, 5: 26~30, 6: 31~35, 7: 36~40, 8: 41~45 "바람의 길", 9: 46~50 "번개의 탑", 10: 51~55 "자석별", 11: 56~60 "비틀린 빛"). 전환: 양옆 화살표 버튼, Q/E·PageUp/PageDown, 가장자리 칸 ←/→. 처음 페이지 = 진행도로 열린 칸(첫 칸 또는 앞 칸 클리어) 중 가장 뒤 칸의 페이지(`dev_unlock_all`은 안 봄, T41). 칸 i의 id = `stage<i+1>`, id → 칸 = `slot_of(id)`(`STAGES` 목록 위치 `stage_index`와 다르다 — 35가 없어 T66부터 어긋남, 화면에 칸 번호를 쓸 때는 `slot_of`). 해금 = 앞 칸 `cleared`. `STAGES`(만든 스테이지만, ReplayRunner가 순회)에 없는 칸은 "준비 중". 새 스테이지는 `STAGES`에 항목을 넣고 `SLOT_NAMES`의 빈 이름을 채운다.
- 메뉴·HUD 위젯은 `scenes/ui/UiKit.gd`(정적 헬퍼: label, button, style_button, box, icon, star_icon)로 만든다.
- 흐름 회귀 테스트: `scenes/tests/FlowRunner.tscn` → `[FLOW] DONE ok=true`. 1차 저장 이전, 60칸·6페이지 넘김(T22·T41·T57·T73·T90), 단원 4·5 보상 `unit_reward`(T41), Stage1(씬의 별 획득)→Stage2, 마지막으로 만든 스테이지(`STAGES[-1]`) 별 획득·클리어 패널(stage60 전 "스테이지 선택" → 선택 화면이 새로 열린 칸의 페이지, stage60이면 "엔딩 보기"), 엔딩 화면, 별 먹고 실패·R(Stage3 씬 별을 출발 위치로 옮겨 시험), 그리고 Stage3 준비 단계(소행성이 출발 전에도 움직임·Space 무시·겹침 무실패·R 복원·Enter 연타·결과 패널 위 Enter)와 Stage3 출발 위상(한 주기 1848프레임 뒤 출발 = 바로 출발 결과, 위험 위상 348프레임 출발 = HAZARD, T13d·T15c)을 본다. `STAGES[-1]`에 별 해법(`star_solution_thrust`)이 있으면 그것으로 별까지 확인한다(T24). T19부터 아이템(Stage 10 첫 클리어 보상 — `_check_items`가 stage10을 직접 `record_clear`해 준다(T24), 걸기 규칙, 걸고 실패·R 유지, 클리어 소모, 나가면 해제)도 본다. T20부터 아이템 바 조작(키·클릭·Esc, `_check_item_ui`)도 본다. T36부터 `_check_items`가 stage15 첫 클리어도(T43부터 stage20도) 직접 줘 unit2(T29)·unit3 검사가 늘 돌고(unit3은 조건 없이 부름), `_check_items_unit3`이 Stage 20 능력 무효(보상 3, 키·Tab·클릭 걸기/해제, R 유지, 화염 무효 늦게 밀기 `[178,224]` WIN·열 0, 소모)와 Stage 10 보통 천체 거절을 본다 — 클릭 검사 좌표는 오른쪽 아래 준비 패널을 피한다(누르면 출발). 진행도를 지운다(지우기 전 디스크 기록을 `[FLOW] persisted ...`로 출력 → 두 번 돌리면 진행도 유지 확인). 한 번에 약 2~3분 걸리고, 끝나면 선택 화면에 머문다. 마지막 `[FLOW]` 줄(stage3 delay=1848 이후·DONE)은 `project_manage(op="stop")` 뒤에야 `logs_read`에 나올 수 있다(T17·T21). T47부터 `STAGES[-1]`이 단원 끝(보상 있음)이면 보상이 인벤토리에 들어갔는지 본 뒤 인벤토리 절을 지운다(뒤 `_check_items`는 빈 인벤토리에서 시작). T56: 보상 표(`_check_unit_rewards`), `_check_items`가 10·15·20 첫 클리어(연료 2·없음·보호막 2)를 본 뒤 기존 5종을 `set_item_count`로 넣고(예전 개수), `_check_ship_items`(Stage 10 버튼·키로 우주선 아이템 걸기/해제, 탱크 ×1.5, 보호막 READY, 천체 아이템과 함께, 클리어 때 하나씩 소모).
- **그리는 노드는 텍스처를 멤버로 붙잡는다(T21):** `_draw`에서 `load()`한 텍스처를 지역 변수로만 쓰면, 다른 참조(예: 출발 때 지워지는 아이템 바 버튼)가 사라지는 순간 해제돼 흰 사각형으로 그려진다(`ItemMark._icon`).
- 개별 씬이 `change_scene_to_file`을 직접 호출하지 않는다.

# T2. 코어 시스템 리팩터

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** GameState 오토로드, 다중 중력원·결정적 StageBase, HUD/결과 오버레이, 리플레이 입력과 ReplayRunner. Stage1 임시 해법이 2회 연속 같은 프레임으로 `WIN`.
- **변경할 파일:**
  - `scenes/core/GameState.gd` (신규, 오토로드 `GameState`) — `STAGES` 목록, 해금·별점·최고 연료(`user://progress.cfg`), `goto_*`, `restart_stage()`, `replay_mode`.
  - `scenes/core/ThrustInput.gd` (신규) — KEYBOARD/REPLAY 모드. `is_thrusting(frame)`.
  - `scenes/core/Gravity.gd` (신규, `class_name Gravity`) — 역제곱 공식 한 곳.
  - `scenes/stages/StageBase.gd` — 재작성. 아래 "프레임 순서".
  - `scenes/objects/ship/Ship_Player.gd` — 자체 `_physics_process` 삭제. 스테이지가 `sim_step(dt, thrust, frame)` 호출. `move_and_slide` 대신 `position += v*dt`(막는 충돌체가 없음).
  - `PlanetGravity.gd`, `NaturalSatellite.gd`, `BlackHole.gd` — `gravity_source` 그룹 + `get_gravity_accel(pos)`.
  - `NaturalSatellite.gd`, `OrbitalObstacle.gd`, `DriftObstacle.gd`, (행성 흔들림) — `sim_mover` 그룹 + `sim_tick(t)`. 각도 = `phase + speed*t`(누적 아님).
  - `ObstacleHazard.gd` — `hazard` 그룹. 프리팹 death_reason을 ARCHITECTURE 코드표로 맞춤.
  - `scenes/ui/HUD.tscn/.gd` (신규) — 스테이지 이름, 연료 바, 조작 안내, 결과 패널.
  - `scenes/tests/ReplayRunner.tscn/.gd` (신규).
  - `Stage1.tscn`, `Stage2.tscn` — `UI` → HUD 인스턴스, export 값.
  - `StartScreen.gd` — `GameState.goto_stage()` 경유(C7). 나머지는 T3.
  - `project.godot` — `GameState` 오토로드 추가, 미사용 `SaveFlow` 오토로드 제거.
- **프레임 순서 (StageBase._physics_process, 고정 `DT = 1/60`):**
  1. 끝났으면 return. 2. `thrust = input.is_thrusting(frame)`.
  3. `sim_mover` 전부 `sim_tick(sim_time)` (트리 순서).
  4. `gravity_source` 합산 → `ship.sim_step(DT, thrust, frame)`.
  5. 맵 밖 검사. 6. `frame += 1; sim_time = frame * DT`.
  - 충돌·Goal은 Area2D 시그널로 들어온다(물리 서버 스텝 뒤). 판정 시점의 `frame`을 기록한다.
- **결과:** `stage_cleared(stars, fuel_ratio)` / `stage_failed(reason)` 시그널. 시뮬 정지, HUD가 패널 표시. 리플레이 모드에서는 저장하지 않는다.
  - 별: `star_thresholds = [2성 비율, 3성 비율]`(남은 연료 비율). 클리어면 최소 1성.
- **ReplayRunner:** `GameState.STAGES`를 순서대로 자식으로 인스턴스 → 2회 해법 리플레이 + 1회 무추진(방치) 실행. 타임아웃 `max_frames`(기본 3600) 초과 시 `FAIL(TIMEOUT)`. 끝에 `[REPLAY] DONE all_win= deterministic= idle_fails=`.
- **접근 이유:** 스테이지가 모든 움직임을 한 루프에서 호출하면 순서가 고정되고, `t`로부터 위치를 직접 계산하면 누적 오차가 없다. 우주선은 막히는 충돌체가 없으므로 `move_and_slide`가 필요 없다.
- **검증:** `checks.sh`, Stage1 실행 스크린샷(HUD·실패/클리어 패널), ReplayRunner 로그에서 stage1 WIN 2회 같은 frames.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: `docs/screenshots/T2-core.png`(클리어), `docs/screenshots/T2-fail.png`(실패)
- HUD 연료 바: 기본 ProgressBar(회색) → **StyleBoxFlat `accent` 채움 + `ink` 바탕, 25% 미만이면 `danger`** → 팔레트 토큰만 써서 T1 스타일과 맞고 남은 양이 한눈에 보인다.
- 결과 패널: 전체 화면 전환 / 토스트 → **중앙 패널 + 반투명 `ink` 딤** → 실패 위치(행성·궤적)가 뒤에 보여서 원인을 이해하기 쉽다. 테두리 색으로 성공(`goal`)·실패(`danger`) 구분.
- 패널 버튼은 0.4초 비활성 후 첫 버튼에 포커스 → Space를 누른 채 골인해도 버튼이 눌리지 않는다.
- HUD 위젯은 코드로 생성 → .tscn 수작업보다 에디터 동기화 문제가 적다(③-14).

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계 목록 전부. 추가로 Stage1 우주선 `initial_velocity=(200,0)`(방치하면 MAP_OUT으로 실패하도록), ReplayRunner `hold_frames`(결과 오버레이 표시 시간, 기본 45).
- **튜닝 값·수치:**
  - Stage1 임시 해법 `solution_thrust = [110, 190]` → `WIN frames=179 fuel_left=0.77` (2회 동일). 방치: `FAIL(MAP_OUT) frames=332`.
  - 사용 연료 23%로 ③-7의 40~85%에 못 미친다. T2용 임시 해법이며 T4에서 스테이지를 다시 설계한다.
  - 해법 탐색은 GDScript 물리를 그대로 옮긴 Python 시뮬로 ±4프레임 견고한 구간을 골랐다. Godot 결과는 Python보다 1프레임 늦다(Area 시그널이 다음 물리 스텝에 들어옴).
  - 별 기준 기본값 `star_thresholds=[0.15, 0.35]`.
- **스크린샷:** `docs/screenshots/T2-core.png`, `docs/screenshots/T2-fail.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓ (stage1 WIN×2, frames 동일) · 회귀 -
- **알려진 한계·BACKLOG로 보낸 것:**
  - **에디터 메모리가 낡았다.** 파일로 고친 Stage1·Stage2·`PlanetGravity.gd`(@tool)를 에디터가 다시 읽지 않는다(창 포커스가 있어야 외부 변경을 감지). `scene_open` 재열기·`reimport`·`write_text` 모두 효과 없음. 에디터에서 저장하면 옛 버전이 디스크를 덮는다(실제로 한 번 저장해 `atlas_key_remove.gdshader`가 되살아났고, 지우고 git으로 복구함).
  - 결과 패널 버튼 키보드 이동(좌우)은 Godot 기본 포커스 이동에 맡겼다.

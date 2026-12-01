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
- **ReplayRunner:** `GameState.STAGES`를 순서대로 자식으로 인스턴스 → 2회 해법 리플레이 + 1회 무추진(방치) 실행. 타임아웃 `max_frames`(기본 3600) 초과 시 `FAIL(TIMEOUT)`. 끝에 `[REPLAY] DONE all_win=<bool> deterministic=<bool>`.
- **접근 이유:** 스테이지가 모든 움직임을 한 루프에서 호출하면 순서가 고정되고, `t`로부터 위치를 직접 계산하면 누적 오차가 없다. 우주선은 막히는 충돌체가 없으므로 `move_and_slide`가 필요 없다.
- **검증:** `checks.sh`, Stage1 실행 스크린샷(HUD·실패/클리어 패널), ReplayRunner 로그에서 stage1 WIN 2회 같은 frames.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: (구현 후)
- 검토한 대안 → 추천안 → 이유: (구현 후)

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:**
- **튜닝 값·수치:**
- **스크린샷:** `docs/screenshots/T2-core.png`
- **DoD:**
- **알려진 한계·BACKLOG로 보낸 것:**

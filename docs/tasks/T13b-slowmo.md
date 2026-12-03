# T13b. 전체 속도 0.5배 + Stage3 소행성 준비 단계 정지

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** 궤도 모양은 그대로, 움직임만 실제 시간으로 절반 속도. Stage3 소행성은 출발 순간부터 움직인다.
- **변경할 파일:**
  - `scenes/stages/StageBase.gd` — `const SIM_SPEED := 0.5`, `SIM_DT := DT * SIM_SPEED`. `sim_time = frame * SIM_DT`, `ship.sim_step(SIM_DT, ...)`. 출발 시각 `launch_sim_time` 기록.
  - `scenes/objects/space_objects/DriftObstacle.gd` — export `freeze_until_launch`(기본 false). 켜면 `t_eff = launched ? t - launch_sim_time : 0`.
  - `scenes/objects/space_objects/WormholeEndpoint.gd` — 쿨다운을 시뮬 초로(`delta * SIM_SPEED`) 줄여 워프 동작을 이전과 같게. 회전 연출은 실제 시간 유지.
  - `scenes/stages/stage1~5/*.tscn` — `solution_thrust` 프레임 ×2(재조정). Stage3 `Asteroid.freeze_until_launch = true`.
  - `scenes/tests/ReplayRunner.gd`·`FlowRunner.gd` — `max_frames` 3600→7200(비행 2배). FlowRunner 준비 단계 검사를 "소행성 멈춤"으로 바꾸고, Stage3 지연 출발(600프레임=10초) 결과가 바로 출발과 같은지 검사 추가.
  - `tools/stage_sim/sim3.py`·`sim5.py`·`sim.py` — `DT = 1/60 * 0.5`.
- **접근 방법:** PLAN 추천안(전역 시간 간격 ×0.5). 튜닝 값(중력·추진·`max_speed`·`fuel_seconds`·초기 속도·공전 속도)은 그대로. 연료는 시뮬 초 기준이라 사용률 유지, 실제로는 2배 오래 누른다. 적분 간격이 절반이라 궤적이 아주 조금 달라지므로 리플레이로 확인하고 필요하면 프레임을 다시 맞춘다. 준비 단계의 다른 sim_mover(달·별 연출)는 계속 돈다(실제로는 절반 속도).
- **검증 방법:** checks.sh → ReplayRunner(1~5 WIN star=true, all 플래그 true, 연료 사용률 ±5%p, 비행 프레임 1.8~2.2배) → FlowRunner ok=true(지연 출발 검사 포함) → Stage2·3 비행 중 스크린샷 직접 확인.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: (마감 시)
- 검토한 대안 → 추천안 → 이유:
  - 값 직접 스케일(중력·추진 ×0.25 등) vs 전역 시간 간격 → 전역 시간 간격 → 값이 여러 씬에 흩어져 있지 않고 한 상수로 되돌릴 수 있다.
  - Stage3 소행성: 출발 전 정지 vs 루프(되감기) → 정지 → 사람 지시. 기다려도 회피 요소가 같은 자리에서 시작한다.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:**
- **튜닝 값·수치:**
- **스크린샷:** `docs/screenshots/T13b-slowmo.png`
- **DoD:**
- **알려진 한계·BACKLOG로 보낸 것:**

# T13c. 물리 값 직접 조정 (SIM_SPEED 제거) + 중력 추가 약화 + Stage 1~5 재조정

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** `SIM_SPEED` 없이 시뮬 간격 `DT`(1/60)로 돌리면서 T13b 체감(실제 시간 0.5배)을 값으로 재현하고, 중력만 원래 값 ×0.225(T13b 환산 ×0.25보다 10% 약하게, INBOX 2026-12-03: ×0.2는 너무 약함). Stage 1~5 해법을 다시 맞춰 리플레이 WIN+별.
- **환산 원리:** 시간 ×2 ⇒ 속도 ×0.5, 가속도(추진·중력 GM) ×0.25, 시간 값 ×2. 이것만 하면 T13b와 같은 궤적이다. 중력만 ×0.225로 더 줄이므로 궤적이 바뀌어 재조정이 필요하다.
- **변경할 파일:**
  - `scenes/stages/StageBase.gd` — `SIM_SPEED`·`SIM_DT` 삭제, `DT` 사용. `max_speed` 기본 410.
  - `scenes/objects/ship/Ship_Player.gd` — `thrust_accel` 130, `max_speed` 410.
  - 중력 ×0.225: `PlanetGravity.gd`·`BlackHole.gd`·`NaturalSatellite.gd` 기본값, 프리팹 `Planet_*.tscn`(6)·`BlackHole.tscn`·`Obstacle_NaturalSatellite.tscn`, 스테이지 1~5 덮어쓰기.
  - 속도 ×0.5: `initial_velocity`(스테이지), `orbit_speed`·`drift_velocity`(스크립트 기본·프리팹·스테이지·Sandbox), `bob_speed`, StarPickup 연출 각속도.
  - 시간 ×2: `fuel_seconds`(스테이지·Sandbox·기본값), `WormholeEndpoint.warp_cooldown` 0.65→1.3(실제 초, `delta` 그대로).
  - `tools/stage_sim/sim*.py` — `DT=1/60`, 위 값 반영(가능한 범위).
  - `scenes/stages/stage1~5/*.tscn` — `solution_thrust`·`launch_frame`(필요시 Goal·별 위치) 재탐색.
- **Stage 1 Goal 이동(INBOX):** Goal을 행성 오른쪽 위로 옮겨 궤도가 20~45°만 꺾이면 들어가게. 해법 창은 Stage 2·3보다 넓게. 중력 끄면 실패, IDLE 실패 유지. 별은 새 경로 위(엔진 궤적).
- **현황(바퀴 시작 시):** 값 환산만 한 상태에서 리플레이 → stage2·4·5 WIN(프레임 해법 그대로 유효: v×0.5·DT×2라 프레임당 궤적 동일, 중력만 ×0.9), stage1·3 MAP_OUT.
- **접근 방법:** 해법 탐색은 엔진 헤드리스 임시 씬(후보 격자 → 스테이지 리플레이 → WIN/별/연료 출력, 끝나면 지움). 스테이지 핵심 아이디어(stageN.md 설계)를 지키는 해 중 창 가운데 값을 고른다. 해가 없으면 Goal·별·영향권을 최소로 옮긴다.
- **검증 방법:** `grep SIM_SPEED` 코드 0건 → checks.sh → ReplayRunner `all_win deterministic idle_fails all_star` true, 연료 사용 40~85% → FlowRunner(에디터) ok=true → Stage 2·3 비행 스크린샷 직접 리뷰. Stage 2·3 해법 창 ≥ 약 24프레임(0.4초).

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: [Stage 1 준비 화면](../screenshots/T13c-physics.png). FlowRunner 중 Stage 3·5 화면도 직접 봄(테두리·겹침·글자 잘림 없음).
- Stage 1 Goal 위치: 행성 왼쪽 아래(반 바퀴, 옛 위치) / 오른쪽 위 영향권 안 / **오른쪽 위 영향권 밖 (880,260)** → 추천안: 영향권 밖. 이유: 사람 지시(살짝 휨), Goal이 점선과 겹치지 않아 "중력권을 지나 휘어 들어간다"가 화면에서 읽힌다. 창이 넓어(140프레임 이상이면 WIN) 튜토리얼에 맞다.
- 영향권 340 유지 / **221로 축소** → 추천안: 축소. 340이면 90° 넘게 꺾여 행성 아래로 떨어진다(살짝 휨이 불가).

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** `SIM_SPEED`·`SIM_DT` 삭제(시뮬 = `DT` 1/60). 값 직접 환산. Stage 1 Goal 이동·영향권 축소·별 이동·해법, Stage 3 해법. Stage 2·4·5는 해법 그대로 WIN. 탐색은 엔진 헤드리스 임시 씬(격자, 지움).
- **튜닝 값 표 (1차 값 → T13c 값, 다음 튜닝 참고):**
  | 항목 | 1차 | T13c |
  |---|---|---|
  | `thrust_accel` / `max_speed` 기본(Ship, StageBase) | 520 / 820 | 130 / 410 |
  | `fuel_seconds` 기본 · S1·S2·S3·S4·S5 · Sandbox | 5 · 2.5·2·1.5·1·1.2 · 5 | 10 · 5·4·3·2·2.4 · 10 |
  | 중력 기본: PlanetGravity · BlackHole · NaturalSatellite | 9.6e6 · 4.8e7 · 1.2e6 | 2.16e6 · 1.08e7 · 2.7e5 |
  | 행성 프리팹 Gas·Ice·Ringed·Rocky·Toxic·Volcanic | 1.2e7·9e6·9.6e6·9.6e6·1.15e7·1.05e7 | ×0.225 (2.7e6·2.025e6·2.16e6·2.16e6·2.5875e6·2.3625e6) |
  | BlackHole.tscn · Obstacle_NaturalSatellite.tscn | 2.6e7 · 1.2e6 | 5.85e6 · 2.7e5 |
  | 스테이지 덮어쓰기: S1 행성 · S2 행성/달 · S3 A/B · S4 BH · S5 BH/행성 | 6e7 · 3e7/6e6 · 1.6e7/2e7 · 1e7 · 1e7/9.6e6 | ×0.225 (1.35e7 · 6.75e6/1.35e6 · 3.6e6/4.5e6 · 2.25e6 · 2.25e6/2.16e6) |
  | 초기 속도 S1·S2·S3·S4·S5 | (40,0)·(50,0)·(25,0)·(60,0)·(0,100) | ×0.5 |
  | `orbit_speed`/`drift_velocity`/`bob_speed`(스크립트·프리팹·S2·S3·Sandbox), 별 연출 각속도 | — | ×0.5 |
  | `WormholeEndpoint.warp_cooldown` | 0.65 (시뮬 초) | 1.3 (실제 초) |
  | Stage 1 영향권 `gravity_radius_scale` | 1.3077 (340) | 0.85 (221) |
- **해법:** S1 `[40,220]` 60% · S2 `[56,208]` 63% · S3 `[66,192]` 70% · S4 `[324,390]` 55% · S5 `[312,392]` 56% (연료 사용). 창은 stage1·2·3.md T13c 줄.
- **ReplayRunner(헤드리스):** WIN 241/0.40 · 264/0.37 · 343/0.30 · 428/0.45 · 398/0.44, 모두 star=true, `DONE all_win=true deterministic=true idle_fails=true all_star=true`. 메커니즘 끄기(S1 행성, S2 달, S3 A·B, S4 BH, S5 웜홀) 모두 실패.
- **스크린샷:** `docs/screenshots/T13c-physics.png`
- **DoD (2026-12-03 마감 바퀴):** checks PASS · ReplayRunner(헤드리스) `all_win deterministic idle_fails all_star` true · FlowRunner(에디터) `DONE ok=true`(stage3 600프레임 지연 출발 = 바로 출발) · 스크린샷 직접 리뷰 ✓ · game 로그 에러 0. editor 로그에 `loop_sync` star_pickup.svg 로드 실패 1줄(재임포트 중 일시, 게임 화면 정상 → BACKLOG).
- **알려진 한계·BACKLOG로 보낸 것:** `tools/stage_sim/*.py`의 물리 상수는 1차 값 그대로다(DT만 1/60). 엔진 헤드리스 탐색을 쓴다.

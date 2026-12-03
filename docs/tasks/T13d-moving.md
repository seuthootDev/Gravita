# T13d. 움직이는 물체는 출발 전에도 움직인다 + 반복 운동 🔍

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** 모든 이동체가 frame 0부터 `launched`와 관계없이 움직인다(우주선만 멈춤). 직선 표류 물체는 주기적으로 되풀이한다. Stage 3 소행성 주기 안에 피하는/맞는 출발 타이밍이 모두 있다.
- **변경할 파일:**
  - `scenes/objects/space_objects/DriftObstacle.gd` — `freeze_until_launch` 삭제. export `drift_period`(초, 0=되풀이 없음)·`drift_phase`(초) 추가. 위치 = `_base_pos + drift_velocity * fposmod(t + drift_phase, drift_period)`.
  - `scenes/stages/StageBase.gd` — `launch_sim_time` 삭제(쓰는 곳이 없어진다).
  - `scenes/stages/stage3/Stage3.tscn` — 소행성 경로를 새 차선으로, 주기·위상 설정.
  - `scenes/tests/FlowRunner.gd` — "소행성 정지" 검사 → "소행성이 출발 전에도 움직인다", 지연 출발 검사 → 한 주기 뒤 같은 위상 출발 = 같은 결과 + 위험 위상 출발 = HAZARD.
  - `tools/stage_sim/sim3.py` — 소행성 시간 = 절대 시간, 주기 반영.
  - 문서: ARCHITECTURE, stage3.md, T13-playtest.md, PLAN 공통 주의점 1 문구 확인.
- **접근 방법:**
  - **되풀이 방식 = 화면 밖에서 시작점으로 돌아오는 주기 경로**(왕복 대신). 경로의 양 끝을 화면 밖에 두면 순간이동이 보이지 않는다. 왕복은 소행성이 허공에서 방향을 꺾어 부자연스럽다.
  - 옛 소행성 직선 (26.5,-11)을 화면 밖까지 늘리면 행성A·출발 위치를 지나간다(시각적으로 행성A와 겹침). → **Goal 앞을 지나는 위쪽 가로 차선**으로 옮긴다: y=175, x -40 → 1192(왼쪽에서 오른쪽). 행성B 윗면(232)·Goal 아랫면(136)과 떨어져 있다. 해법 경로는 마지막에 x≈965에서 이 차선을 가로지른다.
  - 해법(`launch_frame` 0, `[66,192]`)은 그대로 두고, 위상을 골라 frame 0 출발이 안전하게 한다. 출발 프레임 L을 한 주기 동안 훑어(`해법을 L만큼 밀어서`) 안전/HAZARD 구간을 기록한다.
- **검증 방법:** 엔진 임시 씬으로 L 스캔. ReplayRunner 1~5 all true. FlowRunner ok=true(에디터). 준비 단계 스크린샷 2장(바로·한 주기 뒤).

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: [씬 직후](../screenshots/T13d-stage3-prep-0.png), [약 37초 뒤(한 주기 넘음)](../screenshots/T13d-stage3-prep-cycle.png)
- 검토한 대안 → 추천안 → 이유:
  - 되풀이: 왕복 vs **화면 밖 순환** → 후자. 허공에서 방향을 꺾지 않고, 순간이동은 화면 밖이라 안 보인다(두 장 모두 소행성 2개가 차선 위에 있고 끊김 없음).
  - 경로: 옛 대각선 연장 vs **Goal 앞 가로 차선 y=175** → 후자. 옛 선은 행성A와 겹친다. 새 차선은 행성B 윗면과 33px, Goal 아래와 떨어져 깨끗하고 "Goal 앞을 소행성이 지나간다"가 한눈에 읽힌다.
  - 소행성 1개 vs **2개(반 주기 간격)** → 후자. 1개면 위험 출발 구간이 주기의 4.5%(1.3초/30.8초)뿐이라 회피 요소가 거의 안 느껴진다. 2개면 15초마다 1.3초씩. 첫 위험 구간을 씬 시작 6초 뒤로 두어 화면을 읽고 출발하는 사람이 마주칠 수 있게 했다.
  - 속도 40px/s(주기 30.8초): 차선을 한눈에 따라갈 수 있는 느린 속도. 빠르게 해도 위험 비율은 같고 읽기만 어려워진다.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계 그대로. `DriftObstacle`: `freeze_until_launch` 삭제, `drift_period`·`drift_phase` 추가. `StageBase.launch_sim_time` 삭제. Stage3 `Asteroid`·`Asteroid2`. FlowRunner Stage3 위상 검사(한 주기 뒤 같은 결과·위험 위상 HAZARD). `sim3.py` 소행성 절대 시간·주기.
- **튜닝 값·수치:** 차선 (-40,175)→(1192,175), 40px/s, 주기 30.8초=1848프레임, 위상 12.9·28.3초. 출발 L 스캔(6프레임 간격): HAZARD L 360~438·1284~1362, 나머지 WIN★. 해법 `launch_frame` 0 `[66,192]` 그대로(위험까지 354프레임 여유). 다른 1~5 스테이지에는 표류 물체가 없다(달·웜홀은 원래 출발 전에도 돈다).
- **검증:** ReplayRunner 1~5 `all_win deterministic idle_fails all_star` true(수치 T13c와 같음). FlowRunner `[FLOW] stage3 delay=0/1848 WIN frames=343 fuel_left=0.300 asteroid_at_launch=(476,175)`, `delay=390 FAIL(HAZARD)`, `DONE ok=true`.
- **스크린샷:** `docs/screenshots/T13d-stage3-prep-0.png`, `T13d-stage3-prep-cycle.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓ · 회귀 ✓
- **알려진 한계·BACKLOG로 보낸 것:** 에디터 동기화 함정 — 스크립트에 export를 새로 넣고 같은 바퀴에 씬에서 그 값을 쓰면, 에디터가 스크립트보다 씬을 먼저 다시 읽어 값이 0으로 남는다(`scene_open` 재열기로 안 풀림). `touch <씬>`으로 loop_sync가 다시 읽게 해서 풀었다. FlowRunner 첫 실행은 중간에 이유 없이 멈춰 재실행했다(에러 로그 없음).

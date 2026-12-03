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
- 스크린샷:
- 검토한 대안 → 추천안 → 이유:

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:**
- **튜닝 값·수치:**
- **스크린샷:**
- **DoD:**
- **알려진 한계·BACKLOG로 보낸 것:**

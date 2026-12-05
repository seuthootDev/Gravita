# T38. 플레이 기록

> PLAN.md "T38"과 설계 `docs/superpowers/specs/2026-12-06-stage9-11-ease-and-units-4-5-design.md` 7절이 원본 요구사항이다.

## 설계 (구현 전에 작성)
- **목표:** 진행도 파일(`user://progress.cfg`)의 스테이지 절에 `attempts`·`play_seconds`·`first_clear_attempts`·`first_clear_seconds`를 쌓는다(리플레이 모드 제외). `tools/playstats.py`가 그 파일을 표로 찍는다. 게임 화면 표시는 없다.
- **변경할 파일:**
  - `scenes/core/GameState.gd` — `record_launch(id)`(attempts +1), `add_play_seconds(id, s)`, `record_clear`가 첫 클리어 때 `first_clear_*`를 적는다. 읽기 `get_stat(id, key)`.
  - `scenes/stages/StageBase.gd` — `launch()`에서 `record_launch`. 머문 물리 프레임 `_stay_frames`를 `_physics_process` 맨 앞(결과 뒤에도)에서 센다. `win()`은 `record_clear` 바로 전에, `_exit_tree`(R·Esc·다음·선택)와 창 닫기(`NOTIFICATION_WM_CLOSE_REQUEST`)는 그때 쌓인 시간을 넘기고 0으로 만든다(두 번 세지 않음).
  - `scenes/tests/FlowRunner.gd` — `_check_stats()`: Stage 4에서 출발 → 실패 → R → 출발 → 클리어 → 다시 출발·클리어, 리플레이 모드 출발은 안 셈.
  - `tools/playstats.py` — 표 출력.
- **접근 방법:**
  - 시간 = StageBase가 센 물리 프레임 × DT(`Time.get_ticks_*` 금지 규칙 ③-6과 같은 기준, 시뮬에 영향 없음). 준비 단계·결과 패널 시간 포함.
  - 저장 시점: 출발할 때, 클리어할 때, 스테이지를 떠날 때. 프레임마다 저장하지 않는다.
  - `stage_index(id) < 0`(테스트 씬)과 `replay_mode`는 기록하지 않는다. `first_clear_*`는 처음 `cleared`가 될 때 한 번만.
- **검증 방법:** checks.sh 통과, FlowRunner `DONE ok=true`(새 `stats:` 줄 PASS), ReplayRunner 1~20 그대로, playstats 출력 예시를 아래에 붙인다.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: (게임 화면 변경 없음 — 선택 화면 회귀만 확인)
- 검토한 대안 → 추천안 → 이유:
  - 시간 측정: 실제 시계(`Time.get_ticks_msec`) / 물리 프레임 수 → **물리 프레임 수**. 규칙 ③-6 금지 API를 피하고, 60 Hz 고정이라 실제 초와 같다.
  - "오래 걸림" 표시: 평균의 2배 / 평균 + 표준편차 → **평균의 1.5배 이상(시간 또는 출발 횟수)**. 10개 묶음 플레이 테스트에서 표본이 적어 표준편차가 흔들린다.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** `GameState.record_launch`·`add_play_seconds`·`get_stat`, `record_clear`가 첫 클리어 때 `first_clear_*`. `StageBase`: `launch()`에서 출발 기록, `_stay_frames`(물리 프레임, 결과 뒤 포함) → `win()`·`_exit_tree`·`NOTIFICATION_WM_CLOSE_REQUEST`에서 넘김. FlowRunner `_check_stats()`(stats: 8줄). `tools/playstats.py`.
- **튜닝 값·수치:** `play_seconds`는 0.01초 단위로 반올림해 저장. "오래 걸림"(`!`) = 시간 또는 출발 횟수가 기록 있는 스테이지 평균의 1.5배 이상(`LONG`).
- **playstats 출력 예시**(FlowRunner 한 번 뒤의 진행도 — 11·15는 FlowRunner가 직접 클리어를 줘서 0):
```
stage  clear star attempts     time 1st-clr-try 1st-clr-time  long
1      yes   yes         1     0:05           1        0:04
3      no    no          1     0:15           -           -  !
4      yes   no          3     0:01           2        0:01  !
20     yes   yes         2     0:10           1        0:04  !
total: attempts=9 time=0:44, average per played stage: attempts=1.3 time=0:06 (played 7)
```
- 사용: `python tools/playstats.py [경로]`(기본 `%APPDATA%/Godot/app_userdata/Gravita/progress.cfg`). 다른 PC의 테스트 결과는 그 파일만 받으면 된다.
- **스크린샷:** `docs/screenshots/T38-playstats.png`(게임 화면 변경 없음 — FlowRunner 끝 선택 화면 회귀 확인)
- **DoD:** 검사 ✓ · 실행 ✓(FlowRunner stats 줄 모두 PASS) · 스크린샷 ✓ · 리플레이 ✓(ReplayRunner 1~20 `all_win ... objects_ok=true`) · 회귀 ✓ (FlowRunner 2회: 1회째 알려진 fps 의존 "restart frame 0"만 FAIL(BACKLOG T22), 2회째 `DONE ok=true`)
- **알려진 한계·BACKLOG로 보낸 것:** 머문 시간은 물리 프레임 기준이라 창이 멈추거나(창 끌기 등) 느려지면 그만큼 덜 센다. 강제 종료(프로세스 kill)면 마지막 머문 시간이 빠진다.

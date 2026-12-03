# T10. 준비 단계 + 출발 버튼 + 스테이지별 속도 상한

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** 스테이지는 준비 단계(우주선 정지, 세계는 돎)에서 시작하고 Enter/"출발" 버튼으로 출발한다. 리플레이는 `launch_frame`에 자동 출발. `max_speed`를 스테이지 export로. Stage 1~5 수치 불변.
- **변경할 파일:**
  - `scenes/stages/StageBase.gd` — `launched`, `launch()`, export `launch_frame`·`max_speed`, 시그널 `stage_launched`, 준비 단계 분기
  - `scenes/core/ThrustInput.gd` — 리플레이가 `launch_frame`을 가짐, `should_launch(frame)`
  - `scenes/objects/ship/Ship_Player.gd` — `hold()`(정지·진행 방향 표시), `release()`(`initial_velocity` 부여)
  - `scenes/objects/space_objects/WormholeEndpoint.gd` — 출발 전에는 순간이동하지 않음
  - `scenes/ui/HUD.gd` — 준비 안내 + "출발" 버튼, 출발 시 숨김
  - `scenes/tests/ReplayRunner.gd`, `FlowRunner.gd` — 출발 프레임 사용, 공통 주의점 1·2 검사
  - `tools/stage_sim/sim3.py`, `sim5.py` — `launch_frame`, `max_speed` 인자
- **접근 방법:**
  - 프레임 순서: (리플레이면 `frame == launch_frame`에서 `launch()`) → 입력(출발 전 false) → `sim_mover` → [출발 후에만] 중력·`sim_step`·맵 밖 → `frame++`.
  - 충돌·Goal: Area2D 시그널은 그대로 두고 `game_over()`/`win()`이 `launched == false`면 무시한다. 출발 순간 이미 겹친 Area는 `body_entered`가 다시 안 오므로 `launch()`에서 `overlaps_body(ship)`인 Area2D에 `body_entered`를 다시 쏜다.
  - 키보드 출발은 `_unhandled_input`(Enter/KP Enter)과 버튼 둘 다 `launch()`를 부른다. 버튼은 `focus_mode = NONE` — 포커스가 있으면 Space(ui_accept)가 버튼을 눌러 출발해 버리기 때문.
  - 출발 전 우주선 회전 = `initial_velocity` 방향(어디로 날아갈지 보이게). Stage 1~5 해법은 출발 프레임(0)에 추진하지 않으므로 수치에 영향 없음.
  - `R`은 기존 `restart_stage()`(씬 재로드 = frame 0 준비 단계).
- **검증 방법:** checks.sh, ReplayRunner 수치 = 149/0.52 · 131/0.37 · 160/0.22 · 212/0.45 · 199/0.44 + `all_win deterministic idle_fails` true, FlowRunner `ok=true`(준비 단계 검사 추가), 준비 단계·출발 후 스크린샷.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷:
- 검토한 대안 → 추천안 → 이유:

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:**
- **튜닝 값·수치:**
- **스크린샷:** `docs/screenshots/T10-launch.png`
- **DoD:**
- **알려진 한계·BACKLOG로 보낸 것:**

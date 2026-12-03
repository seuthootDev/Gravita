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
  - `scenes/tests/FlowRunner.gd` — 출발 프레임 사용, 공통 주의점 1·2 검사 (ReplayRunner는 StageBase가 `launch_frame`을 읽으므로 코드 변경 없음)
  - `tools/stage_sim/sim3.py`, `sim5.py` — `launch_frame`, `max_speed` 인자
- **접근 방법:**
  - 프레임 순서: (리플레이면 `frame >= launch_frame`에서 `launch()`) → 입력(출발 전 false) → `sim_mover` → [출발 후에만] 중력·`sim_step`·맵 밖 → `frame++`.
  - 충돌·Goal: Area2D 시그널은 그대로 두고 `game_over()`/`win()`이 `launched == false`면 무시한다. 출발 순간 이미 겹친 Area는 `body_entered`가 다시 안 오므로 `launch()`에서 `overlaps_body(ship)`인 Area2D에 `body_entered`를 다시 쏜다.
  - 키보드 출발은 `_unhandled_input`(Enter/KP Enter)과 버튼 둘 다 `launch()`를 부른다. 버튼은 `focus_mode = NONE` — 포커스가 있으면 Space(ui_accept)가 버튼을 눌러 출발해 버리기 때문.
  - 출발 전 우주선 회전 = `initial_velocity` 방향(어디로 날아갈지 보이게). Stage 1~5 해법은 출발 프레임(0)에 추진하지 않으므로 수치에 영향 없음. (1차는 frame 0 회전이 0이었다. sim3·sim5도 같은 규칙으로 바꿈.)
  - `R`은 기존 `restart_stage()`(씬 재로드 = frame 0 준비 단계).
- **검증 방법:** checks.sh, ReplayRunner 수치 = 149/0.52 · 131/0.37 · 160/0.22 · 212/0.45 · 199/0.44 + `all_win deterministic idle_fails` true, FlowRunner `ok=true`(준비 단계 검사 추가), 준비 단계·출발 후 스크린샷.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: [T10-launch.png](../screenshots/T10-launch.png) (Stage5 준비 단계). Stage3 준비 단계, Stage1 출발 후(패널 사라짐·부스터 켜짐)도 봤다.
- 준비 패널 위치: 가운데 아래 → **오른쪽 아래(힌트 줄과 같은 높이)** → 가운데 아래는 Stage1 Goal(543,552)·Stage5 Goal(600,540)을 가렸다. 가운데 위는 Stage4 Ship(420,60)을 가린다. 오른쪽 아래(x>690, y>570)는 Stage 1~5 모두 비어 있다. **Stage 6~10은 Ship·Goal을 이 모서리에 두지 않는다.**
- 버튼 문구: "출발" 단독 / 안내 줄에만 Enter → **버튼에 "출발  (Enter)"** → 키를 버튼에서 바로 배운다. 안내 "준비 — 때를 보고 출발하세요"는 세계가 이미 돈다는 것(타이밍)을 알린다.
- 버튼 색: 기본 ACCENT 버튼 / **GOAL 초록 테두리** → 결과 패널 버튼(파랑)과 구분되고 "가라" 의미가 맞다.
- 하단 힌트: "Enter 출발 · Space 추진 · R 재시작 · Esc 메뉴"로 Enter를 맨 앞에 추가.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계의 파일 목록 그대로. `StageBase.launch()`(중복·결과 후 무시), `stage_launched` 시그널, `Ship.hold()/release()`, `ThrustInput.should_launch()`, HUD 준비 패널(버튼 `focus_mode=NONE`), 웜홀 출발 전 무시, FlowRunner 준비 단계 검사 10개.
- **튜닝 값·수치:**
  - ReplayRunner(launch_frame=0): stage1 149/0.52 · stage2 131/0.37 · stage3 160/0.22 · stage4 212/0.45 · stage5 199/0.44, `all_win=true deterministic=true idle_fails=true` — 1차와 같다.
  - sim5(`final5`) 기본값 198/0.44(엔진 199는 Area 시그널 1프레임 지연, 1차와 같음). `launch_frame=30` + 추진 +30 → 228(정지 세계라 30프레임 밀림), `max_speed=900` → 198.
  - FlowRunner `DONE ok=true`(준비 단계 검사 포함).
- **스크린샷:** `docs/screenshots/T10-launch.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓ · 회귀 ✓
- **2차 공통 주의점 1·2 확인(FlowRunner, Stage3 키보드 모드):** Space 40프레임 → 출발·연료 소모 없음, 세계는 돎 / 행성 몸체·소행성에 겹쳐 둬도 실패 없음 / R → frame 0 준비 단계, 소행성 위치가 첫 시도의 같은 프레임과 같음 / Enter 키로 출발, 연타·`launch()` 재호출에도 출발 1회 / 출발 순간 행성에 겹쳐 있으면 즉시 `PLANET_COLLISION` / 결과 뒤 Enter·`launch()`는 무시.
- **알려진 한계:** 결과 패널이 0.4초 뒤 버튼에 포커스를 주므로 그 뒤 Enter는 포커스된 버튼(다음/다시 하기)을 누른다 — 의도된 UI 동작. 준비 패널 위치는 Stage 1~5 배치 기준이다.

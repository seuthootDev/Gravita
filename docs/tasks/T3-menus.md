# T3. 시작 화면 + 스테이지 선택 🔍

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** 시작 → 선택 → Stage1 → 클리어 → 선택 화면에서 Stage2 해금. Stage5 클리어 시 엔딩. Options 제거.
- **변경할 파일:**
  - `scenes/ui/UiKit.gd` (신규, `class_name UiKit`) — 라벨·버튼·StyleBox 정적 헬퍼. HUD·메뉴·선택·엔딩이 같은 버튼 스타일을 쓴다.
  - `scenes/ui/HUD.gd` — 헬퍼를 UiKit으로 위임. 클리어 버튼: 다음 스테이지 / (마지막 칸이면) 엔딩 / 그 외 "스테이지 선택".
  - `scenes/ui/StageSelect.tscn/.gd` (신규) — 5칸 가로 그리드. 칸 = Button(번호, 이름, 별 3개 또는 자물쇠).
  - `scenes/ui/Ending.tscn/.gd` (신규) — "ALL CLEAR", 총 별점 `n / 15`, "메뉴로" 버튼.
  - `scenes/startScreen/StartScreen.tscn/.gd` — Title Label → `ui/logo.svg` TextureRect, `시작`·`종료` 버튼, Options 버튼·다이얼로그 삭제.
  - `scenes/core/GameState.gd` — `SLOT_COUNT=5`, `SLOT_NAMES`, `slot_id(i)`, `is_slot_unlocked(i)`, `total_stars()`, `goto_stage_select()`(실제 화면), `goto_ending()`, `is_final_stage(id)`.
  - `scenes/stages/stage2/Stage2.tscn` → `scenes/stages/sandbox/Sandbox.tscn` (`git mv`, 루트 이름 Sandbox).
- **접근 방법:**
  - `STAGES`에는 **만든 스테이지만** 둔다(ReplayRunner가 순회하므로). 선택 화면은 5칸 고정이고, 칸 i의 id는 `stage<i+1>`.
    해금 = 앞 칸 별 > 0. 해금됐지만 `STAGES`에 없는 칸은 "준비 중"으로 보이고 누를 수 없다. T4~T8이 STAGES에 항목을 추가하면 자동으로 열린다.
  - 엔딩 조건은 `is_final_stage(id)` = `slot_id(SLOT_COUNT-1)`. Stage5가 생기기 전까지 엔딩 버튼은 나타나지 않는다.
  - 선택 화면 키보드: 버튼 포커스 이웃(좌우), Enter/Space 선택, Esc 메뉴. 잠긴 칸은 `disabled`지만 포커스는 받는다(상태 확인용).
  - 메뉴 장식(행성·우주선 흔들림)은 게임플레이 아님 → `_process`+실시간 유지(C6 예외 경로 `scenes/startScreen/`, `scenes/ui/`).
- **검증 방법:** checks.sh 통과 → 메인 실행 스크린샷(시작) → 선택 화면(초기, 해금 후) → Stage1 리플레이 WIN → Ending 씬 직접 실행 스크린샷.
  흐름: `user://progress.cfg`에 stage1 별을 기록한 상태(=클리어 후)와 없는 상태를 둘 다 스크린샷으로 본다.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: `docs/screenshots/T3-start.png`(시작), `docs/screenshots/T3-menus.png`(선택, Stage1 클리어 후). 초기 선택·엔딩도 실행해서 봤다.
- 선택 레이아웃: 2×3 그리드 / 지도형 경로 / **가로 5칸** → 가로 5칸. 5개뿐이라 한 줄이 가장 읽기 쉽고 ←→ 키 하나로 이동이 끝난다.
- 미제작 칸: 잠금 아이콘 유지 / **"준비 중" 표시** → "준비 중". 해금 자체(앞 칸 클리어)는 보여야 수용 기준 흐름이 확인되고, 누를 수 없는 이유도 드러난다.
- 클리어 패널 버튼(다음 스테이지 없을 때): "메뉴로" / **"스테이지 선택"** → 해금 결과를 바로 보여 주는 쪽. 마지막 칸이면 "엔딩 보기".
- 시작 화면 Esc: 종료 / **아무것도 안 함** → 스테이지에서 Esc 연타 시 게임이 꺼지는 사고를 막는다.
- 버튼 스타일은 HUD 결과 패널과 같게(UiKit) 통일. 포커스 칸 = 밝은 accent 배경 + 어두운 글자.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. 추가로 `GameState.reset_progress()`와 흐름 테스트 `scenes/tests/FlowRunner.tscn`.
  - FlowRunner: 진행도 초기화 → 선택 화면 1번 칸 → Stage1(해법 입력을 `node_added`에서 꽂음, 저장 켜짐) → 클리어 패널 첫 버튼 → 선택 화면, `[FLOW] DONE ok=true`.
  - 테스트 노드는 `current_scene = null`로 떼어 두어야 씬 전환에 지워지지 않는다.
- **튜닝 값·수치:** 칸 184×224, 간격 20, 칸 별 28px, 잠금 40px. 로고 560×140(시작), 480×120(엔딩). 시작 버튼 240×50, 폰트 22.
- **헤드리스 실행이 가능하다:** `"/c/Users/user/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe" --headless --path . res://scenes/tests/FlowRunner.tscn --quit-after 1200`. 스크립트 에러가 stdout에 그대로 나와 디버깅이 빠르다(MCP game 로그엔 안 보일 때가 있음).
- **스크린샷:** `docs/screenshots/T3-menus.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(stage1 WIN×2, IDLE FAIL) · 회귀 ✓(FlowRunner ok=true)
- **알려진 한계·BACKLOG로 보낸 것:** 시작 화면 행성 장식이 로고 오른쪽 끝에 조금 붙어 보인다(겹침은 없음).

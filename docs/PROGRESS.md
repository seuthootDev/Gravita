# 진행 상황

**상태:** BLOCKED: Godot 외부 수정 대화상자 — 사람이 Reload from disk 필요 (Stage1·Stage2·PlanetGravity.gd)  <!-- ACTIVE | BLOCKED: <이유> | CHECKPOINT: T<n> 승인 대기 | DONE -->
**다음 태스크:** T3. 시작 화면 + 스테이지 선택 🔍

## 태스크 체크리스트
- [x] T0. 루프 문서 부트스트랩 — 2026-12-01
- [x] T1. SVG 에셋 킷 ⛳ — 2026-12-01 (사람 승인 완료)
- [x] T2. 코어 시스템 리팩터 — 2026-12-01
- [ ] T3. 시작 화면 + 스테이지 선택 🔍
- [ ] T4. Stage 1 — 첫 궤도
- [ ] T5. Stage 2 — 달의 춤
- [ ] T6. Stage 3 — 연쇄 스윙바이
- [ ] T7. Stage 4 — 사건의 지평선
- [ ] T8. Stage 5 — 웜홀 릴레이
- [ ] T9. 마감 QA 🔍

## HANDOFF (직전 이터레이션 → 다음 이터레이션, 15줄 이내, 매번 통째로 교체)
- **사람 할 일(BLOCKED 해제):** 에디터 창을 클릭해 "Files modified outside Godot" 창에서 **Reload from disk**. 안 뜨면 에디터 재시작. 그 뒤 `loop/STOP` 삭제.
  - 확인: Stage1 열고 루트에 `HUD`(UI 아님), Planet 인스펙터에 `bob_amp`가 보이면 정상. 디스크는 커밋된 상태가 맞다.
- T2 완료: GameState 오토로드, 결정적 StageBase(`DT=1/60`, 프레임 순서는 ARCHITECTURE), HUD·결과 패널, ThrustInput, ReplayRunner.
- 리플레이: `project_run(custom, res://scenes/tests/ReplayRunner.tscn, autosave=false)` → `logs_read(game)`. 현재 stage1 WIN frames=179 ×2, IDLE FAIL(MAP_OUT).
- 해법 탐색은 Python으로 물리를 옮겨 돌리면 빠르다(공식: Ship.sim_step + Gravity.accel). Godot은 Python보다 1프레임 늦게 판정.
- T3 주의: `GameState.goto_stage_select()`는 지금 메뉴로 간다. T3에서 선택 화면으로 바꾼다. StartScreen은 `GameState.goto_stage(STAGES[0].id)`만 고쳤다.
- T3 주의: Stage2는 아직 `scenes/stages/stage2/`에 있고 HUD로 교체만 했다(stage_id 비어 있음). T3에서 sandbox로 옮긴다.
- T3 주의: 새 .tscn/.gd를 파일로 쓰면 에디터가 못 읽을 수 있다(③-14). `project_run`은 항상 `autosave=false`.
- 실패 사유 코드는 ARCHITECTURE 표 5개만 쓴다(프리팹 death_reason 정리함).

## 에셋 선택 대기 (사람이 몰아서 고름: `- [T<n>] 파일 — 용도`)

## BACKLOG (범위 밖 발견 사항: `- [발견 태스크] 내용`)
- [T2] SaveFlow 오토로드는 제거했다. `saveflow_lite` 플러그인은 아직 켜져 있고 에디터에 setup 경고를 낸다. T9에서 플러그인 비활성화를 검토한다.
- [T0] `StartScreen.gd`의 Options 다이얼로그 — T3에서 제거한다.
- [T1] Goal이 아직 `GoalViz`(흰 원)다. T4에서 `ui/goal.svg`(scale 0.59)로 바꾼다.
- [T1] 타이틀이 Label 텍스트다. T3에서 `ui/logo.svg`로 바꾼다.
- [T2] Stage1 임시 해법은 연료 23%만 쓴다(③-7은 40~85%). T4에서 Stage1을 다시 설계할 때 맞춘다.
- [T2] 에디터 로그에 `HUD.gd`/`ReplayRunner.gd` "Identifier not found: GameState"가 남아 있다. 오토로드 등록 전의 기록이고, 실행 시 에러는 0개다.

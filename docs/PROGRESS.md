# 진행 상황

**상태:** ACTIVE  <!-- ACTIVE | BLOCKED: <이유> | CHECKPOINT: T<n> 승인 대기 | DONE -->
**다음 태스크:** T4. Stage 1 — 첫 궤도

## 태스크 체크리스트
- [x] T0. 루프 문서 부트스트랩 — 2026-12-01
- [x] T1. SVG 에셋 킷 ⛳ — 2026-12-01 (사람 승인 완료)
- [x] T2. 코어 시스템 리팩터 — 2026-12-01
- [x] T3. 시작 화면 + 스테이지 선택 🔍 — 2026-12-01
- [ ] T4. Stage 1 — 첫 궤도
- [ ] T5. Stage 2 — 달의 춤
- [ ] T6. Stage 3 — 연쇄 스윙바이
- [ ] T7. Stage 4 — 사건의 지평선
- [ ] T8. Stage 5 — 웜홀 릴레이
- [ ] T9. 마감 QA 🔍

## HANDOFF (직전 이터레이션 → 다음 이터레이션, 15줄 이내, 매번 통째로 교체)
- T3 완료: 시작(로고 SVG, 시작·종료) → 스테이지 선택(5칸) → 스테이지 → 클리어 패널 → 선택/엔딩. 문서 `docs/tasks/T3-menus.md`.
- 새 스테이지는 `GameState.STAGES`에 항목만 추가하면 선택 화면 칸이 "준비 중"에서 플레이 가능으로 바뀐다(칸 id = `stage<n>`).
- 회귀 테스트 2개: ReplayRunner(`[REPLAY] DONE all_win=true ...`), FlowRunner(`[FLOW] DONE ok=true`, 진행도 초기화함).
- 헤드리스로 돌리면 빠르고 스크립트 에러가 그대로 보인다: `.../Godot_v4.7.2-stable_win64_console.exe --headless --path . <scene> --quit-after <frames>` (경로는 T3 문서).
- 메뉴·HUD 위젯은 `scenes/ui/UiKit.gd` 정적 헬퍼로 만든다. 색은 ASSETS 팔레트.
- Stage2 샌드박스는 `scenes/stages/sandbox/Sandbox.tscn`으로 옮겼다. T5는 `scenes/stages/stage2/`를 새로 만든다.
- T4 주의: Stage1 해법 연료 23%(③-7은 40~85%), Goal이 아직 GoalViz → BACKLOG 참고.
- `project_run`은 항상 `autosave=false`. 새로 실행한 직후 `editor_screenshot(game)`은 한 번 타임아웃 나기 쉽다 → 다시 부르면 된다.

## 에셋 선택 대기 (사람이 몰아서 고름: `- [T<n>] 파일 — 용도`)

## BACKLOG (범위 밖 발견 사항: `- [발견 태스크] 내용`)
- [T2] `saveflow_lite` 플러그인이 켜져 있고 에디터에 setup 경고를 낸다. `project.godot`에 `SaveFlow` 오토로드도 아직 남아 있다(T3 확인 — 플러그인이 다시 넣는 것으로 보임). T9에서 플러그인 비활성화와 함께 정리한다.
- [T1] Goal이 아직 `GoalViz`(흰 원)다. T4에서 `ui/goal.svg`(scale 0.59)로 바꾼다.
- [T2] Stage1 임시 해법은 연료 23%만 쓴다(③-7은 40~85%). T4에서 Stage1을 다시 설계할 때 맞춘다.
- [T3] 시작 화면 행성 장식(`_planet_base_position`, 0.82,0.30)이 로고 오른쪽 끝에 붙어 보인다. T9에서 위치를 조정한다.
- [T2] 에디터 로그에 `HUD.gd`/`ReplayRunner.gd` "Identifier not found: GameState"가 남아 있다. 오토로드 등록 전의 기록이고, 실행 시 에러는 0개다.

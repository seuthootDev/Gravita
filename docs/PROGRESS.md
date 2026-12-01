# 진행 상황

**상태:** ACTIVE  <!-- ACTIVE | BLOCKED: <이유> | CHECKPOINT: T<n> 승인 대기 | DONE -->
**다음 태스크:** T5. Stage 2 — 달의 춤

## 태스크 체크리스트
- [x] T0. 루프 문서 부트스트랩 — 2026-12-01
- [x] T1. SVG 에셋 킷 ⛳ — 2026-12-01 (사람 승인 완료)
- [x] T2. 코어 시스템 리팩터 — 2026-12-01
- [x] T3. 시작 화면 + 스테이지 선택 🔍 — 2026-12-01
- [x] T4. Stage 1 — 첫 궤도 — 2026-12-01
- [ ] T5. Stage 2 — 달의 춤
- [ ] T6. Stage 3 — 연쇄 스윙바이
- [ ] T7. Stage 4 — 사건의 지평선
- [ ] T8. Stage 5 — 웜홀 릴레이
- [ ] T9. 마감 QA 🔍

## HANDOFF (직전 이터레이션 → 다음 이터레이션, 15줄 이내, 매번 통째로 교체)
- T4 완료: Stage1을 "느린 표류 → 1.2초 추진 → 행성 반 바퀴 → 왼쪽 아래 Goal"로 재설계. 문서 `docs/stages/stage1.md`.
- T5는 `docs/stages/stage1.md` "구현 결과"만 읽으면 된다(해법 탐색 요령, 중력 강도 튜닝 함정 포함).
- 새 스테이지 = `scenes/stages/stage2/Stage2.tscn` + `GameState.STAGES`에 항목 추가. 위성/인공위성 프리팹은 `scenes/objects/space_objects/`.
- Goal 표준: Area2D(원 26) + 자식 `Sprite`(`ui/goal.svg`, scale 0.59). `GoalViz`는 쓰지 않는다.
- Stage1 월드는 화면 한 장(1152×648)이라 카메라가 고정이다. 월드가 화면보다 크면 Goal 화살표가 필요하다 → BACKLOG.
- 회귀: ReplayRunner(`[REPLAY] DONE all_win=true ...`), FlowRunner(`[FLOW] DONE ok=true`). 헤드리스 경로는 T3 문서, `--quit-after 8000`.
- 결과 패널은 45프레임만 떠서 스크린샷이 어렵다: `ReplayRunner.tscn` 인스턴스에 `hold_frames=900`을 준 임시 씬으로 찍고 지운다.
- `project_run`은 항상 `autosave=false`. 첫 `editor_screenshot(game)`은 한 번 타임아웃 나기 쉽다 → 다시 부른다.

## 에셋 선택 대기 (사람이 몰아서 고름: `- [T<n>] 파일 — 용도`)

## BACKLOG (범위 밖 발견 사항: `- [발견 태스크] 내용`)
- [T2] `saveflow_lite` 플러그인이 켜져 있고 에디터에 setup 경고를 낸다. `project.godot`에 `SaveFlow` 오토로드도 아직 남아 있다(T3 확인 — 플러그인이 다시 넣는 것으로 보임). T9에서 플러그인 비활성화와 함께 정리한다.
- [T3] 시작 화면 행성 장식(`_planet_base_position`, 0.82,0.30)이 로고 오른쪽 끝에 붙어 보인다. T9에서 위치를 조정한다.
- [T2] 에디터 로그에 `HUD.gd`/`ReplayRunner.gd` "Identifier not found: GameState"가 남아 있다. 오토로드 등록 전의 기록이고, 실행 시 에러는 0개다.
- [T4] 화면 밖 Goal 방향 화살표(`ui/arrow.svg`)가 아직 없다. 월드가 화면보다 큰 첫 스테이지에서 HUD에 추가한다(PLAN 공통 수용 기준).

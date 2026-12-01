# 진행 상황

**상태:** ACTIVE  <!-- ACTIVE | BLOCKED: <이유> | CHECKPOINT: T<n> 승인 대기 | DONE -->
**다음 태스크:** T8. Stage 5 — 웜홀 릴레이

## 태스크 체크리스트
- [x] T0. 루프 문서 부트스트랩 — 2026-12-01
- [x] T1. SVG 에셋 킷 ⛳ — 2026-12-01 (사람 승인 완료)
- [x] T2. 코어 시스템 리팩터 — 2026-12-01
- [x] T3. 시작 화면 + 스테이지 선택 🔍 — 2026-12-01
- [x] T4. Stage 1 — 첫 궤도 — 2026-12-01
- [x] T5. Stage 2 — 달의 춤 — 2026-12-01
- [x] T6. Stage 3 — 연쇄 스윙바이 — 2026-12-01
- [x] T7. Stage 4 — 사건의 지평선 — 2026-12-01
- [ ] T8. Stage 5 — 웜홀 릴레이
- [ ] T9. 마감 QA 🔍

## HANDOFF (직전 이터레이션 → 다음 이터레이션, 15줄 이내, 매번 통째로 교체)
- T7 완료: Stage4 "사건의 지평선" — 표류하다 블랙홀 중력권 안으로 끌려올 때(약 2.7초) 0.55초 추진 → 코어 가장자리를 스쳐 오른쪽 아래 Goal. 문서 `docs/stages/stage4.md`.
- T8는 `docs/stages/stage4.md` "구현 결과"만 읽으면 된다(블랙홀 시뮬법, 함정 2개 포함).
- **해법 탐색 도구:** `tools/stage_sim/sim3.py`(행성·블랙홀 N개 + 표류 소행성). 블랙홀 = 행성 항목 r=24. 웜홀은 `run()`에 순간이동(속도 유지)을 추가해야 한다(`scenes/objects/space_objects/`에 웜홀 프리팹이 있는지 먼저 확인).
- 새 스테이지 = `scenes/stages/stageN/StageN.tscn` + `GameState.STAGES` 항목. Stage4.tscn을 복사해 시작하면 빠르다(Goal 표준·BG·HUD 포함).
- Stage5를 `STAGES`에 넣으면 Stage4 클리어 패널 첫 버튼이 "다음 스테이지"가 된다. 마지막 칸이라 Stage5 클리어 후는 엔딩 흐름을 FlowRunner로 확인하라.
- 월드 = 화면 한 장(카메라 고정)을 Stage1~4 모두 썼다. 월드를 넓히면 Goal 화살표(BACKLOG)를 같이 만든다.
- 회귀: 헤드리스 `Godot_v4.7.2-stable_win64_console.exe --headless --path . res://scenes/tests/ReplayRunner.tscn --quit-after 12000`(T3 문서에 전체 경로), FlowRunner `--quit-after 2000`.
- 스크린샷: 첫 `editor_screenshot(game)`은 한 번 타임아웃되고 오래 걸린다 → 다시 부른다. 첫 화면·중간 장면은 임시 씬에서 N프레임째 `get_tree().paused=true`로 멈춰 찍고, 클리어는 ReplayRunner 인스턴스 `hold_frames=900, only_stage`로 찍는다. 임시 씬은 지운다.
- `project_run`은 항상 `autosave=false`.

## 에셋 선택 대기 (사람이 몰아서 고름: `- [T<n>] 파일 — 용도`)

## BACKLOG (범위 밖 발견 사항: `- [발견 태스크] 내용`)
- [T2] `saveflow_lite` 플러그인이 켜져 있고 에디터에 setup 경고를 낸다. `project.godot`에 `SaveFlow` 오토로드도 아직 남아 있다(T3 확인 — 플러그인이 다시 넣는 것으로 보임). T9에서 플러그인 비활성화와 함께 정리한다.
- [T3] 시작 화면 행성 장식(`_planet_base_position`, 0.82,0.30)이 로고 오른쪽 끝에 붙어 보인다. T9에서 위치를 조정한다.
- [T2] 에디터 로그에 `HUD.gd`/`ReplayRunner.gd` "Identifier not found: GameState"가 남아 있다. 오토로드 등록 전의 기록이고, 실행 시 에러는 0개다.
- [T4] 화면 밖 Goal 방향 화살표(`ui/arrow.svg`)가 아직 없다. 월드가 화면보다 큰 첫 스테이지에서 HUD에 추가한다(PLAN 공통 수용 기준).
- [T6] 소행성(`asteroid_a.svg`, 표시 26px, 회색)이 어두운 배경에서 잘 안 보인다. 위험물이므로 `danger` 림이나 약한 헤일로 원을 T9에서 검토한다(충돌 반경 11은 유지해야 리플레이가 안 깨진다).

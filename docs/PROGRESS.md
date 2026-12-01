# 진행 상황

**상태:** ACTIVE  <!-- ACTIVE | BLOCKED: <이유> | CHECKPOINT: T<n> 승인 대기 | DONE -->
**다음 태스크:** T9. 마감 QA 🔍

## 태스크 체크리스트
- [x] T0. 루프 문서 부트스트랩 — 2026-12-01
- [x] T1. SVG 에셋 킷 ⛳ — 2026-12-01 (사람 승인 완료)
- [x] T2. 코어 시스템 리팩터 — 2026-12-01
- [x] T3. 시작 화면 + 스테이지 선택 🔍 — 2026-12-01
- [x] T4. Stage 1 — 첫 궤도 — 2026-12-01
- [x] T5. Stage 2 — 달의 춤 — 2026-12-01
- [x] T6. Stage 3 — 연쇄 스윙바이 — 2026-12-01
- [x] T7. Stage 4 — 사건의 지평선 — 2026-12-01
- [x] T8. Stage 5 — 웜홀 릴레이 — 2026-12-01
- [ ] T9. 마감 QA 🔍

## HANDOFF (직전 이터레이션 → 다음 이터레이션, 15줄 이내, 매번 통째로 교체)
- T8 완료: Stage5 "웜홀 릴레이" — 웜홀 A로 떨어져 B에서 나온 직후(약 2.6초) 0.67초 추진 → 행성·블랙홀 사이 틈을 지나 행성 아래 Goal. 문서 `docs/stages/stage5.md`.
- 스테이지 5개가 모두 `STAGES`에 있다. Stage5 클리어 패널 첫 버튼 = "엔딩 보기" → `ui/Ending.tscn` 도착 확인함(FlowRunner에는 엔딩 검사가 없다 — T9에서 FlowRunner에 추가 검토).
- T9 문서 `docs/tasks/T9-qa.md`는 아직 없다 → `_TEMPLATE.md`로 만든다. PLAN T9 절의 오케스트레이터 지적(Stage3 소행성 재배치)을 잊지 마라.
- Stage3 소행성을 옮기면 `tools/stage_sim/explore3.py`/`sim3.py`로 다시 탐색하고 stage3.md 해법·리플레이를 갱신한다(충돌 반경 11 유지).
- 회귀: 헤드리스 `Godot_v4.7.2-stable_win64_console.exe --headless --path . res://scenes/tests/ReplayRunner.tscn --quit-after 12000`(T3 문서에 전체 경로), FlowRunner `--quit-after 2000`.
- 스크린샷: 첫 `editor_screenshot(game)`은 한 번 타임아웃 → 다시 부른다. 중간 장면은 임시 씬(스테이지를 instantiate, N프레임째 `get_tree().paused=true`, 임시 노드 PROCESS_MODE_ALWAYS)으로 찍고 지운다. 클리어는 replay_mode로 스테이지를 띄우고 약 4초 뒤 찍으면 패널이 남아 있다.
- 씬 전환 뒤에도 살아 있는 임시 검사 노드는 `get_tree().root`로 옮겨 붙인다(T8 엔딩 확인에 씀).
- `project_run`은 항상 `autosave=false`.

## 에셋 선택 대기 (사람이 몰아서 고름: `- [T<n>] 파일 — 용도`)

## BACKLOG (범위 밖 발견 사항: `- [발견 태스크] 내용`)
- [T2] `saveflow_lite` 플러그인이 켜져 있고 에디터에 setup 경고를 낸다. `project.godot`에 `SaveFlow` 오토로드도 아직 남아 있다(T3 확인 — 플러그인이 다시 넣는 것으로 보임). T9에서 플러그인 비활성화와 함께 정리한다.
- [T3] 시작 화면 행성 장식(`_planet_base_position`, 0.82,0.30)이 로고 오른쪽 끝에 붙어 보인다. T9에서 위치를 조정한다.
- [T2] 에디터 로그에 `HUD.gd`/`ReplayRunner.gd` "Identifier not found: GameState"가 남아 있다. 오토로드 등록 전의 기록이고, 실행 시 에러는 0개다.
- [T4] 화면 밖 Goal 방향 화살표(`ui/arrow.svg`)가 아직 없다. 월드가 화면보다 큰 첫 스테이지에서 HUD에 추가한다(PLAN 공통 수용 기준).
- [T6] 소행성(`asteroid_a.svg`, 표시 26px, 회색)이 어두운 배경에서 잘 안 보인다. 위험물이므로 `danger` 림이나 약한 헤일로 원을 T9에서 검토한다(충돌 반경 11은 유지해야 리플레이가 안 깨진다).
- [T8] `tools/stage_sim/__pycache__/`가 추적되거나 미추적으로 남는다(.pyc 2개는 이미 커밋돼 있음). T9에서 `.gitignore`에 넣고 추적 해제한다.

# 진행 상황

**상태:** ACTIVE  <!-- ACTIVE | BLOCKED: <이유> | CHECKPOINT: T<n> 승인 대기 | DONE -->
**다음 태스크:** T13d. 움직이는 물체는 출발 전에도 움직인다 + 반복 운동 🔍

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
- [x] T9. 마감 QA 🔍 — 2026-12-01
- [x] T10. 준비 단계 + 출발 버튼 + 스테이지별 속도 상한 🔍 — 2026-12-03
- [x] T11. 별 1개 + 저장 형식 + 화면 (10칸) 🔍 — 2026-12-03
- [x] T12. Stage 1~5 별 배치 + 문서 정리 — 2026-12-03
- [x] T13. 사람 플레이 테스트 준비 🧑 — 2026-12-03 (사람 결과 받음, INBOX)
- [x] T13b. 전체 속도 0.5배 + Stage3 소행성 준비 단계 정지 🔍 — 2026-12-03
- [x] T13c. 물리 값 직접 조정 (SIM_SPEED 제거) + 중력 추가 약화 + Stage 1~5 재조정 — 2026-12-03
- [ ] T13d. 움직이는 물체는 출발 전에도 움직인다 + 반복 운동 🔍
- [ ] T14. Stage 6
- [ ] T15. Stage 7
- [ ] T16. Stage 8
- [ ] T17. Stage 9
- [ ] T18. Stage 10
- [ ] T19. 아이템 코어
- [ ] T20. 아이템 사용 화면 🔍
- [ ] T21. 2차 마감 QA 🔍

## HANDOFF (직전 이터레이션 → 다음 이터레이션, 15줄 이내, 매번 통째로 교체)
- 2026-12-03 T13c 완료: `SIM_SPEED`·`SIM_DT` 없음. 시뮬 = `DT` 1/60, 모든 값은 실제 초. 추진 130, 상한 410, 중력 = 1차 ×0.225. 환산 표는 `docs/tasks/T13c-physics.md`. 튜닝은 값 단위로만(전역 배율 금지).
- 해법: 1 `[40,220]` 2 `[56,208]` 3 `[66,192]` 4 `[324,390]` 5 `[312,392]`. Replay 241/0.40 · 264/0.37 · 343/0.30 · 428/0.45 · 398/0.44, all 플래그 true. FlowRunner(에디터) ok=true.
- Stage 1: Goal (880,260) 행성 오른쪽 위 영향권 밖, 영향권 221(scale 0.85), 별 (709,149). 140프레임 이상 추진하면 거의 WIN.
- Stage3 소행성은 아직 `DriftObstacle.freeze_until_launch=true`(T13b). **T13d가 이걸 되돌린다**: 모든 이동체는 출발 전에도 움직이고, 표류 물체는 주기적으로 되풀이. FlowRunner `_check_delayed_launch`(600프레임 지연 = 바로 출발 가정)도 T13d 규칙에 맞게 바꿔야 한다.
- T13d 끝 = 🧑 플레이 테스트 체크포인트(`CHECKPOINT: T13d 플레이 테스트 대기` + `loop/STOP`).
- **해법 탐색 팁:** 콘솔 exe `--headless --fixed-fps 60 --path . res://<임시씬>`은 실시간 대기 없이 돈다. 엔진 격자 탐색 임시 씬(`scenes/tests/_tmp/`)이 Python `tools/stage_sim`보다 정확하다(stage_sim 상수는 1차 값). 임시 씬은 커밋 전에 지운다.
- ReplayRunner 헤드리스는 `--quit-after 20000`. FlowRunner는 에디터에서 약 4분 걸린다(stage3 지연 출발 구간) → 30~45초 간격으로 `logs_read(game)` 확인.
- Godot 실행 파일: `C:\Users\user\Downloads\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe`. 에디터가 켜져 있으면 headless `--import` 금지(규칙 15).

## 에셋 선택 대기 (사람이 몰아서 고름: `- [T<n>] 파일 — 용도`)
- (없음)
- (참고) [T9] `hazard_ring.svg`, [T11] `star_pickup.svg`는 2026-12-03 사람 승인

## BACKLOG (범위 밖 발견 사항: `- [발견 태스크] 내용`)
- (T9에서 모두 분류함 — `docs/tasks/T9-qa.md` "BACKLOG 분류")
- [T9] Stage3 소행성 회피 타이밍 체감 → T13 플레이 테스트 → T13b(0.5배 속도 + 출발 전 정지)로 처리됨.
- [T13] stage1~5.md "연료 사용 → 남은 N%로 ★3" 문장이 1차 별 규칙 흔적. 정리 필요.
- [T13c] 에디터 로그에 `loop_sync.gd:72 Failed loading resource: res://assets/svg/space/star_pickup.svg` 1줄(다시 불러오기 시점 문제로 보임). 게임 화면은 정상. 반복되면 원인 조사.

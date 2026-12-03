# 진행 상황

**상태:** ACTIVE  <!-- ACTIVE | BLOCKED: <이유> | CHECKPOINT: T<n> 승인 대기 | DONE -->
**다음 태스크:** T14. Stage 6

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
- [x] T13d. 움직이는 물체는 출발 전에도 움직인다 + 반복 운동 🔍 — 2026-12-03
- [ ] T14. Stage 6
- [ ] T15. Stage 7
- [ ] T16. Stage 8
- [ ] T17. Stage 9
- [ ] T18. Stage 10
- [ ] T19. 아이템 코어
- [ ] T20. 아이템 사용 화면 🔍
- [ ] T21. 2차 마감 QA 🔍

## HANDOFF (직전 이터레이션 → 다음 이터레이션, 15줄 이내, 매번 통째로 교체)
- 2026-12-03 T13d 완료(체크포인트 없음, 사람 결정). 다음은 T14 Stage 6: PLAN "2차 스테이지 공통 수용 기준"(연료 70~95%, 중력 끄면 실패, launch_frame 해법) + T13c 값(추진 130, 상한 410, 중력 1차 ×0.225).
- **이동체 규칙:** 모든 이동체는 frame 0부터 절대 `sim_time`으로 움직인다(출발과 무관). 직선 표류는 `DriftObstacle.drift_period`(초)·`drift_phase`로 되풀이, 경로 양 끝은 화면 밖. 플레이어가 출발 위상을 고른다. 6~10도 이 규칙.
- Stage3: 소행성 2개가 Goal 앞 차선 y=175를 40px/s, 주기 30.8초(1848프레임). 위험 출발 L 360~438·1284~1362. 해법 그대로 `launch_frame` 0 `[66,192]`.
- 해법(1~5): 1 `[40,220]` 2 `[56,208]` 3 `[66,192]` 4 `[324,390]` 5 `[312,392]`. Replay all true. FlowRunner ok=true(에디터 약 4.5분).
- **출발 위상 스캔 방법:** 임시 씬에서 스테이지를 instantiate → `solution_thrust`·`launch_frame`에 L을 더해 add_child → 결과 출력. 콘솔 exe `--headless --fixed-fps 60`으로 주기 전체를 몇 분 안에 훑는다. 임시 씬은 `scenes/tests/_tmp/`에 두고 커밋 전에 지운다.
- **에디터 동기화 함정(T13d):** 스크립트에 export를 새로 넣고 같은 바퀴에 씬 값으로 쓰면 에디터 메모리의 값이 0으로 남을 수 있다. `node_get_properties`로 확인하고, 틀리면 `touch <씬.tscn>` → 3초 뒤 다시 확인(loop_sync가 다시 읽는다). `scene_open` 재열기로는 안 풀렸다.
- Godot 실행 파일: `C:\Users\user\Downloads\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe`. 에디터가 켜져 있으면 headless `--import` 금지(규칙 15). ReplayRunner 헤드리스는 `--quit-after 20000`.
- Python `tools/stage_sim` 상수는 1차 값이다. 엔진 헤드리스 탐색이 더 정확하다.

## 에셋 선택 대기 (사람이 몰아서 고름: `- [T<n>] 파일 — 용도`)
- (없음)
- (참고) [T9] `hazard_ring.svg`, [T11] `star_pickup.svg`는 2026-12-03 사람 승인

## BACKLOG (범위 밖 발견 사항: `- [발견 태스크] 내용`)
- (T9에서 모두 분류함 — `docs/tasks/T9-qa.md` "BACKLOG 분류")
- [T9] Stage3 소행성 회피 타이밍 체감 → T13 플레이 테스트 → T13b → T13d(출발 전에도 움직이는 주기 차선)로 처리됨.
- [T13] stage1~5.md "연료 사용 → 남은 N%로 ★3" 문장이 1차 별 규칙 흔적. 정리 필요.
- [T13c] 에디터 로그에 `loop_sync.gd:72 Failed loading resource: res://assets/svg/space/star_pickup.svg` 1줄(다시 불러오기 시점 문제로 보임). 게임 화면은 정상. **T13d에서 다시 나옴(2회째)** → 원인 조사 필요(loop_sync는 루프가 고치지 않으므로 사람 확인 요청).
- [T13d] FlowRunner 첫 실행이 stage3 delay=1848 도중 에러 없이 멈췄다(재실행은 ok=true). 다시 나오면 원인 조사.

# 진행 상황

**상태:** ACTIVE  <!-- ACTIVE | BLOCKED: <이유> | CHECKPOINT: T<n> 승인 대기 | DONE -->
**다음 태스크:** INBOX 처리 → T15b. 천체 크기 등급(S/M/L) 고정 물리 + 블랙홀 강화 + Stage 1~7 재설계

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
- [x] T14. Stage 6 — 반환점 — 2026-12-03
- [x] T15. Stage 7 — 달맞이 — 2026-12-03
- [ ] T15b. 천체 크기 등급(S/M/L) 고정 물리 + 블랙홀 강화 + Stage 1~7 재설계 🧑
- [ ] T16. Stage 8
- [ ] T17. Stage 9
- [ ] T18. Stage 10
- [ ] T19. 아이템 코어
- [ ] T20. 아이템 사용 화면 🔍
- [ ] T21. 2차 마감 QA 🔍

## HANDOFF (직전 이터레이션 → 다음 이터레이션, 15줄 이내, 매번 통째로 교체)
- 2026-12-03 T15 Stage 7 "달맞이" 완료(`docs/stages/stage7.md`). 다음은 T16 Stage 8(블랙홀 근점 추진·오베르트, `max_speed` 상향, PLAN T14–T18 표) + PLAN "2차 스테이지 공통 수용 기준".
- Stage 7: 느린 달(w 0.3, 주기 21초)이 오른쪽에서 내려올 때 출발. launch_frame 240, 해법 `[240,344]` 87%. 바로 출발·방치·달 제거·중력 끔 모두 실패.
- 해법(1~7): 1 `[40,220]` 2 `[56,208]` 3 `[66,192]` 4 `[324,390]` 5 `[312,392]` 6 `[36,156]` 7 L240 `[240,344]`. Replay all true. FlowRunner는 `STAGES[-1]`(지금 stage7)로 클리어 패널을 검사.
- **지름길 함정(T15):** 이동체 타이밍 스테이지는 "바로 출발 + 약한 추진으로 늦게 도착"하거나 "맞는 위상에 출발 후 방치"로 깨지는 길이 잘 생긴다. `tools/stage_sim/goalmap7.py`의 `cheap`(연료 X% 미만 WIN 금지)·`gapmin`(WIN 없는 출발 구간) 필터로 Goal을 고른다.
- **탐색 방법:** `sim7.py`(numpy 벡터, 행성+공전 달, launch_frame) → `goalmap7`/`meta7*.py`(배치 비교) → `win7.py`(L×길이 창 표) → `plot7.py`(궤적 PNG) → 엔진 임시 씬(`scenes/tests/_tmp/`, instantiate 후 `solution_thrust`·`launch_frame` 바꿔 add_child, `stage_cleared`/`stage_failed` 시그널, 콘솔 exe `--headless --fixed-fps 60`)으로 확정 → 임시 씬 지움. 블랙홀은 `sim7.run`에 소스 추가 필요.
- **배치 함정:** 중력권 점선이 오른쪽 아래 "출발" 패널(x 690~1128, y 570~632)·왼쪽 아래 조작 안내를 지나지 않게. 비행 중 스크린샷은 임시 씬에서 해법 리플레이를 N프레임에 `set_physics_process(false)`로 멈춰 찍는다.
- **에디터 동기화 함정(T13d):** export를 새로 넣고 같은 바퀴에 씬 값으로 쓰면 에디터 값이 0으로 남을 수 있다 → `node_get_properties` 확인.
- Godot 실행 파일: `C:\Users\user\Downloads\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe`. 에디터가 켜져 있으면 headless `--import` 금지(규칙 15). ReplayRunner 헤드리스는 `--quit-after 20000`. FlowRunner는 에디터 `project_run`(약 4.5분).

## 에셋 선택 대기 (사람이 몰아서 고름: `- [T<n>] 파일 — 용도`)
- (없음)
- (참고) [T9] `hazard_ring.svg`, [T11] `star_pickup.svg`는 2026-12-03 사람 승인

## BACKLOG (범위 밖 발견 사항: `- [발견 태스크] 내용`)
- (T9에서 모두 분류함 — `docs/tasks/T9-qa.md` "BACKLOG 분류")
- [T9] Stage3 소행성 회피 타이밍 체감 → T13 플레이 테스트 → T13b → T13d(출발 전에도 움직이는 주기 차선)로 처리됨.
- [T13] stage1~5.md "연료 사용 → 남은 N%로 ★3" 문장이 1차 별 규칙 흔적. 정리 필요.
- [T13c] 에디터 로그에 `loop_sync.gd:72 Failed loading resource: res://assets/svg/space/star_pickup.svg` 1줄(다시 불러오기 시점 문제로 보임). 게임 화면은 정상. **T13d(2회째), T15(3회째)에도 나옴** → 원인 조사 필요(loop_sync는 루프가 고치지 않으므로 사람 확인 요청).
- [T13d] FlowRunner 첫 실행이 stage3 delay=1848 도중 에러 없이 멈췄다(재실행은 ok=true). 다시 나오면 원인 조사.

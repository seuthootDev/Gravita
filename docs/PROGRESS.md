# 진행 상황

**상태:** ACTIVE  <!-- ACTIVE | BLOCKED: <이유> | CHECKPOINT: T<n> 승인 대기 | DONE -->
**다음 태스크:** T25. Stage 12 (반사판 입문)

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
- [x] T15b. 천체 크기 등급(S/M/L) 고정 물리 + 블랙홀 강화 + Stage 1~7 재설계 🧑 — 2026-12-03 (사람 승인)
- [x] T15c. 관대한 충돌 판정 🔍 — 2026-12-03
- [x] T15d. HUD 수치 표시: 연료·속도 (+ 결과 패널 기록) 🔍 — 2026-12-03
- [x] T16. Stage 8 — 연료 나눠 쓰기 (재설계, 2026-12-04 사람 결정. 옛 '근점 점화'는 `docs/stages/later/`) — 2026-12-04
- [x] T17. Stage 9 — 두 달 맞추기 (재설계) — 2026-12-04
- [x] T18. Stage 10 — 웜홀 고르기 (재설계, 체크포인트 없이 T19로) — 2026-12-04
- [x] T19. 아이템 코어 — 2026-12-04
- [x] T20. 아이템 사용 화면 🔍 — 2026-12-04
- [x] T21. 2차 마감 QA 🔍 — 2026-12-04
- [x] T22. 20칸 확장 + 선택 화면 페이지 + 별 해법 두 개 형식 🔍 — 2026-12-04
- [x] T23. 단원 2 오브젝트: 펄서·반사판·충전 정거장 🔍 — 2026-12-04
- [x] T24. Stage 11 — 박자 (펄서 입문) — 2026-12-05
- [ ] T25. Stage 12
- [ ] T26. Stage 13
- [ ] T27. Stage 14
- [ ] T28. Stage 15
- [ ] T29. 단원 2 아이템: 중력 제거·역중력 🔍
- [ ] T30. 능력 행성: 얼음·화염 + 특수 효과 + 열 게이지 🔍
- [ ] T31. Stage 16
- [ ] T32. Stage 17
- [ ] T33. Stage 18
- [ ] T34. Stage 19
- [ ] T35. Stage 20
- [ ] T36. 능력 무효 아이템 🔍
- [ ] T37. 3차 마감 QA 🔍

## HANDOFF (직전 이터레이션 → 다음 이터레이션, 15줄 이내, 매번 통째로 교체)
- **3차 목표(T22~T37, Stage 11~20) 진행 중, 중간 체크포인트 없음.** PLAN 끝 "3차 목표 태스크" + 설계 `docs/superpowers/specs/2026-12-04-units-2-3-design.md`.
- **2026-12-05 T24 완료** (`docs/stages/stage11.md` "구현 결과"): Stage 11 "박자" = 펄서 하나, 켜질 때 끌려 휘고 꺼진 틈에 스친다. 기본 L96 `[96,164]`, 별 L116 `[116,196]`.
- **T25(다음) = Stage 12 반사판 입문:** `sim11.run`의 `refl=[dict(p,ang,len)]`, 끄기 `refl_on=False`. 씬 배치 예시 `scenes/tests/objects/T23_Reflector.tscn`(`length`, `rotation`).
- **탐색 요령(T24):** 단순 Goal 지도로 고르면 WIN이 1~2프레임 띠가 되기 쉽다. `t24r`처럼 (출발 L × 길이) WIN 덩어리를 침식해 넓은 Goal을 고르고, `t24g`로 Goal을 넣어 메커니즘 끔·저연료 WIN을 센다. 초기 속도를 낮추면 "추진 없이는 실패"가 모든 출발 프레임에서 성립하기 쉽다.
- **새 스테이지 넣는 법:** `STAGES` 항목, `SLOT_NAMES[i]`, 씬에 `solution_thrust`(별 안 지남) + `star_solution_thrust`·`star_launch_frame`. FlowRunner는 `STAGES[-1]`의 별 해법으로 돌고, `_check_items`가 stage10 보상을 직접 준다(T24).
- **엔진 필수성 확인:** 임시 씬(`scenes/tests/_tmp/`)이 스테이지를 `replay_mode`로 띄워 노드 제거·export 변경 후 결과 출력 → 콘솔 exe 헤드리스. 끝나면 지운다.
- **배치 함정:** 영향권 점선이 "출발" 패널(x 690~1128, y 570~632)을, 중력원이 아이템 바(x≈688~1128, y≈480~562) 밑에 들어가지 않게. HUD x<370, y<100에 출발 위치 금지.
- **테스트 실행:** ReplayRunner 콘솔 exe 헤드리스(`--headless --fixed-fps 60`, `timeout`) 1초, 마지막 줄 `objects_ok=`까지 true. FlowRunner는 에디터 `project_run`(약 3분, 도중 스크린샷 금지).
- **스크린샷 요령:** 임시 씬이 `replay_mode=true`로 스테이지를 띄우고 원하는 frame에서 `get_tree().paused = true`. 실시간이라 캡처가 멈춤 전에 찍힐 수 있다(HUD "비행 N초"로 확인). 새 파일은 `filesystem_manage(write_text)`.
- **단원 보상:** `UNIT_REWARDS`에 stage15(T29)·stage20(T36) 줄은 아이템을 만들 때 넣는다.
- 해법: 1 `[40,220]` 2 `[56,208]` 3 `[150,274]` 4 `[100,190]` 5 `[120,210]` 6 `[100,204]` 7 L276 `[276,376]` 8 `[0,63,294,318]` 9 L208 `[208,289]` 10 `[0,76]` 11 L96 `[96,164]` / 별 L116 `[116,196]`.
- Godot 실행 파일: `C:\Users\user\Downloads\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe`.

## 에셋 선택 대기 (사람이 몰아서 고름: `- [T<n>] 파일 — 용도`)
- [T18] `assets/svg/space/wormhole_amber.svg` — Stage 10 두 번째 웜홀 쌍(주황, `wormhole.svg`와 같은 모양). 빨강은 "들어가면 실패"가 그림으로 드러나 피했다
- [T20] `assets/svg/ui/item_gravity_up.svg`, `item_gravity_down.svg` — 아이템 아이콘(HUD 아이템 바 버튼·걸린 천체 옆). 원형 배지 + 행성 + 안쪽(강화, 주황)·바깥쪽(약화, 하늘색) 화살표
- [T23] `assets/svg/space/pulsar.svg` — 펄서(흰-파랑 코어 + 위아래 빔). 영향권 링(켜짐 실선 맥동 / 꺼짐 흐린 점선)은 코드
- [T23] `assets/svg/space/reflector.svg` — 반사판(금속 막대, 가로로 늘림)
- [T23] `assets/svg/space/charger.svg`, `charger_empty.svg` — 충전 정거장 찬(주황 번개)/빈(회색)
- (참고) [T9] `hazard_ring.svg`, [T11] `star_pickup.svg`는 2026-12-03 사람 승인

## BACKLOG (범위 밖 발견 사항: `- [발견 태스크] 내용`)
- [사람 2026-12-04] Stage 9 "두 달"이 어렵다(출발 창 1.1초 + 누르는 길이 여유 0.15~0.2초). 추천안: 연료를 줄여 "맞는 때 출발 + 꾹"으로 깨지게, 창을 2초 안팎·1.5~2초 폭으로. 사람이 3차 뒤로 미룸 — 3차 중에는 하지 않는다.
- (T9에서 모두 분류함 — `docs/tasks/T9-qa.md` "BACKLOG 분류")
- [T9] Stage3 소행성 회피 타이밍 체감 → T13 플레이 테스트 → T13b → T13d(출발 전에도 움직이는 주기 차선)로 처리됨.
- [T13] stage1~5.md "연료 사용 → 남은 N%로 ★3" 문장이 1차 별 규칙 흔적. 정리 필요.
- [T13c] 에디터 로그에 `loop_sync.gd:72 Failed loading resource: res://assets/svg/space/star_pickup.svg` 1줄(다시 불러오기 시점 문제로 보임). 게임 화면은 정상. **T13d(2회째), T15(3회째), T15d(4회째), T18(5회째, 새 `wormhole_amber.svg` import 전 다시 불러오기 — 새 리소스가 import되기 전에 loop_sync가 씬을 다시 읽는 시점 문제로 보임)에도 나옴** → 원인 조사 필요(loop_sync는 루프가 고치지 않으므로 사람 확인 요청).
- [T13d] FlowRunner 첫 실행이 stage3 delay=1848 도중 에러 없이 멈췄다(재실행은 ok=true). 다시 나오면 원인 조사.
- [T15b] Stage 4·5 블랙홀 영향권(300)이 준비 단계 "출발" 패널 뒤를 지난다(T15 전에도 같음). 패널 위치나 블랙홀 위치 조정 검토.
- [T15b] Stage 4는 이제 바로 밀어도 깨진다("기다렸다 가장자리에서 민다" 교훈 약화). 플레이 테스트 결과에 따라 Goal 재배치.
- [T15b] Stage 7 달 궤도선(200)이 Small 행성 영향권(200)과 겹쳐 잘 안 보인다.
- [T15c] Stage3 소행성 위험 창이 관대한 판정으로 약 1초×2(주기 1848프레임 중)로 좁아졌다. 위협감이 약하면 소행성 크기·경로 조정 검토.
- [T19] Python 시뮬(`tools/stage_sim`)에 아이템 배율이 없다. 아이템 전제 스테이지(단원 2~)를 탐색할 때 `sim10.run`에 천체별 배율을 넣는다.
- [T17] 에디터 `project_run` FlowRunner의 마지막 `[FLOW]` 줄(stage3 delay=348·DONE)이 게임이 선택 화면에 머문 동안 `logs_read`에 안 나오다가 `project_manage(op="stop")` 뒤에 나왔다. 선택 화면이 보이면 멈추고 다시 읽는다([T13d] '멈춤'도 이것일 수 있다).
- (T21에서 모두 분류함 — `docs/tasks/T21-qa.md` "BACKLOG 분류". 항목은 남겨 둔다)
- [T22] FlowRunner "restart: back to prep at frame 0"(Stage3 R 뒤 `frame <= 1`)이 에디터 실행 3번 중 2번 실패, 1번 통과(통과 때 fps 137). R 직후 물리 프레임이 여러 개 먼저 돌면 실패한다(fps 의존). 첫 실패 실행에서는 "stage3 delay=0 asteroid_at_launch=(0,0)"도 함께 실패(같은 원인으로 보임). 다시 나오면 `_wait_reload`를 physics_frame 기준으로 바꾸거나 허용치 검토. 진단 print(`restart: frame after reload`)를 남겨 둠.
- [T24] Stage 11은 연료 65% 미만 WIN이 한 주기 WIN의 약 30%(일찍 출발 + 짧게 누르기). 저장 해법은 76%·89%. 연료 빠듯함을 더 원하면 3차 마감 QA(T37)에서 출발 속도·연료 조정 검토.

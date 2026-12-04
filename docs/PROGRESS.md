# 진행 상황

**상태:** ACTIVE  <!-- ACTIVE | BLOCKED: <이유> | CHECKPOINT: T<n> 승인 대기 | DONE -->
**다음 태스크:** T20. 아이템 사용 화면 🔍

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
- [ ] T20. 아이템 사용 화면 🔍
- [ ] T21. 2차 마감 QA 🔍

## HANDOFF (직전 이터레이션 → 다음 이터레이션, 15줄 이내, 매번 통째로 교체)
- **2026-12-04 T19 완료(`docs/tasks/T19-items.md`): 아이템 코어.** `gravity_up` ×1.5 / `gravity_down` ×0.5, Stage 10 첫 클리어 보상 up 2·down 1(`GameState.UNIT_REWARDS`), 인벤토리 `progress.cfg [inventory]`. 화면은 아직 없다.
- **다음 T20: 아이템 사용 화면 🔍**(PLAN T20 절). UI가 부를 API: `StageBase.arm_item(path, item)`/`disarm_item(path)`(출발 전·`gravity_source`만, 한 천체 하나), `stage.items`(건 것), `GameState.item_count`/`available_count(id,item)`/`ITEMS[item].name`. path = 스테이지 루트 기준 노드 경로(예 `"Planet"`).
- **규약(ARCHITECTURE "아이템"):** 건 아이템은 GameState 메모리(스테이지 하나), R 유지, 다른 스테이지·선택·메뉴·엔딩으로 가면 해제. 소모는 `record_clear`에서만. 배율은 StageBase 중력 합산에서 곱한다. 리플레이 모드는 건 아이템을 안 읽는다.
- **테스트:** ReplayRunner 끝에 `ITEM_TESTS`(Stage 10 행성 약화 `[0,50]`: 없으면 MAP_OUT, 걸면 WIN) → DONE 줄 `items_deterministic= items_effect=`. FlowRunner `_check_items`가 공통 주의점 5를 본다(T20 흐름 검사는 여기에 덧붙이면 된다).
- **체크포인트 없음(사람 갱신 2026-12-04, PLAN T18·T21):** T20~T21을 멈추지 않고 이어 간다. T21 마감 때 `DONE` + `loop/STOP` + `docs/tasks/T21-qa.md` 사람 확인 목록. 새 아이콘 SVG는 기다리지 말고 "에셋 선택 대기"에 올리고 진행.
- **새 파일(SVG·임시 씬)은 `filesystem_manage(op="write_text")`로 쓰면 에디터가 바로 스캔한다**(셸로 만들면 모른다, T18). 임시 씬은 `scenes/tests/_tmp/`에 두고 지운다.
- **충돌 규약(T15c):** 위험물은 선체 캡슐만, Goal·별·웜홀은 `Reach`(반경 18). **물리 = 등급 표 `scenes/core/BodyClass.gd`.** 링 색을 스테이지에서 덮어쓰면 C10.
- 해법: 1 `[40,220]` 2 `[56,208]` 3 `[150,274]` 4 `[100,190]` 5 `[120,210]` 6 `[100,204]` 7 L276 `[276,376]` 8 `[0,63,294,318]` 9 L208 `[208,289]` 10 `[0,76]`. Replay all true(+items), FlowRunner ok.
- **배치 함정:** 영향권 점선이 "출발" 패널(x 690~1128, y 570~632)을 덮지 않게. HUD 왼쪽 위 x<370, y<100에 출발 위치 금지 — 아이템 목록 위치도 이 둘을 피한다.
- FlowRunner 마지막 `[FLOW]` 줄은 끝난 뒤 몇 초 늦게 `logs_read`에 나온다(BACKLOG T17). 스크린샷: 임시 씬에서 `GameState.replay_mode=true` + 스테이지 instantiate + `items`/`solution_thrust` 지정.
- Godot 실행 파일: `C:\Users\user\Downloads\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe`(`--headless --fixed-fps 60`, `timeout`으로 감싼다). 에디터가 켜져 있으면 headless `--import` 금지(규칙 15).

## 에셋 선택 대기 (사람이 몰아서 고름: `- [T<n>] 파일 — 용도`)
- [T18] `assets/svg/space/wormhole_amber.svg` — Stage 10 두 번째 웜홀 쌍(주황, `wormhole.svg`와 같은 모양). 빨강은 "들어가면 실패"가 그림으로 드러나 피했다
- (참고) [T9] `hazard_ring.svg`, [T11] `star_pickup.svg`는 2026-12-03 사람 승인

## BACKLOG (범위 밖 발견 사항: `- [발견 태스크] 내용`)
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

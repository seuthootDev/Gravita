# T157. 이중 테서랙트 엔진 + sim43 🔍

> PLAN.md "141~149 구간 태스크 표" T157 + 스펙 `docs/superpowers/specs/2026-12-25-stage141-150-ideas.md` 7절이 원본 요구사항이다. 단일 테서랙트 = `T126a-tesseract-engine.md`·`T126b-tesseract-sim.md`. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 한 씬 다섯 층 MAIN1 → 방 A → MAIN2 → 방 B → MAIN3. 테스트 씬(일반 2 직렬)에서 답 조합 = WIN, 틀린 조합 8개(`force_point`) = MAIN3 해법 실패, 리플레이 1~144 + objects 그대로(방 하나인 옛 칸 81~90·134·139·142는 한 줄도 다르게 안 돎), 다섯 층 스크린샷.
- **켜짐:** 스테이지 직속 `TesseractRoom`이 둘 이상일 때(`room_id` 0·1, export 새로 — 기본 0). 하나면 옛 코드 그대로.
- **층:** `Tess` enum(MAIN1·ROOM·MAIN2)은 그대로 두고 `tess_layer`(0~4, 단일은 0~2) 하나를 더한다. MAIN2(중간 본 맵) = `tess_phase` **MAIN1**(문이 열린 본 맵 — 준비 단계·출발·Goal 판정 같음) + `tess_room` = 방 B. `tess_phase == MAIN2`는 늘 "마지막 본 맵"(아이템 바·별·정거장·리플레이 아이템 돌려주기)이라 옛 분기를 안 고친다.
- **주황 블랙홀 `room_id`:** 방 A 짝은 MAIN1부터 열림, 방 B 짝은 MAIN1에 `make_dormant()`(점선 고리 그림 + `closed` — **중력 그룹에 남긴 채** 가속 0을 돌려줘 합산 순서가 안 바뀜) → MAIN2에 `open()`, MAIN3에 `close()`. 강화(`strong`)·달의 그림자는 짝 방 기준.
- **요소·윤곽:** 방마다 따로(`_tess_elements[room_id]`·`_tess_outlines[room_id]`). MAIN1에 두 방의 윤곽 모두(방 B 윤곽은 강화 칠도 방 B 기준). 방 A 포인트 a → MAIN2에 요소 a가 생기고 방 A 다른 요소·윤곽 지움, 방 B 포인트 b → MAIN3에 요소 b(요소 a는 그대로).
- **입력·연료(스펙 "배열" 대신 export 둘 — `tess_solution`이 Dictionary로 추론된 export라 타입을 바꾸면 옛 씬 13개를 다 고쳐야 함):** `tess_solution`(MAIN1+방 A) · 새 `tess_solution_b`(MAIN2+방 B, frame = MAIN2 시작부터) · `solution_thrust`(MAIN3). `tess_answer`(a) · 새 `tess_answer_b`(b). 연료: `tess_fuel_seconds`(탱크 1) · 새 `tess_fuel_seconds_b`(−1 = 탱크 1과 같음) · `fuel_seconds`(MAIN3).
- **조합 번호:** `tess_combo_count()` = nA × nB(단일 = 포인트 수), `tess_answer_combo()` = a × nB + b, `tess_combo()` = 닿은 조합(다 못 닿으면 −1). `force_point = k`(조합 번호)면 `_ready`에서 MAIN2(a) → MAIN3(b)로 바로.
- **층 전환:** 방 A 포인트 → `_start_mid(a)`: 요소 a 넣기 → 방 A 블랙홀 닫기·방 B 블랙홀 열기 → `tess_room` = 방 B → 공통 `_reset_layer(false)`(frame 0·준비 단계·연료 탱크 b·`tess_solution_b`). 방 B 포인트 → `_start_main2(b)`(옛 함수, 리셋은 `_reset_layer(true)`로 묶음 — 단일 칸은 같은 순서·같은 값). 물리 스텝의 "전환 뒤 frame++ 안 함" 조건을 `tess_phase == MAIN2` → `not launched`로(단일에서 같은 뜻).
- **아이템:** 잠금 `is_item_locked` = `tess_layer > 0`·방 아님(단일 = MAIN2와 같음). 출발 기록은 `tess_layer == 0`만(같은 시도). 리플레이 아이템은 MAIN3에서만 돌려줌. 방 안 천체 = 두 방 모두 대상 아님.
- **HUD:** 층 줄 다섯 칸 "본 맵 1/3 › 테서랙트 › 본 맵 2/3 › 테서랙트 › 본 맵 3/3"(새 글자 없음 — 숫자만), 지금 칸 = `tess_layer`. 준비 단계 다시 만들기 = 방이 아닌 층으로 바뀔 때(`tess_layer > 0`). StageAudio: 방에서 나오면 `tess_out`(조건 `ph == MAIN2` → `ph != ROOM`, 단일 같음). 소리 새 파일 없음.
- **ReplayRunner:** `tess_n`·`tess_answer`·`point` = 조합 번호 함수로. `WRONGk` = 틀린 조합 전부. 방치 = 두 tess 해법 모두 비움. 테스트 키 `tess_b`. FlowRunner: 중간 층(phase 0, layer 2)에 `tess_solution_b`로 바꿔 끼움.
- **sim43 = sim42 + 이중 층 도우미**(커널 그대로 — 층마다 frame 0 새 run이라 단일 커널을 층마다 부르면 됨): `D` = dict(base, holes·rooms·points·elems ×2, fuel 셋, G) → `main1(D)`·`main2(D, a)`·`main3(D, a, b)` 배치, `run_double(D, sol1, sol2, sol3)`. 방 B 블랙홀은 MAIN1에서 가속 0이라 배치에서 뺌, MAIN2에서 방 A 블랙홀 뺌. `eq` = sim42와 같은 커널(fails 0).
- **테스트 씬 `scenes/tests/objects/T157_Tess2.tscn`(일반 2 직렬):** T126a 틀 — MAIN1 출발 → 블랙홀 A(700,324) → 방 A(+4000,0, T126a 방 그대로) → 반사판 a0(560,324)이 위로 꺾어 블랙홀 B로 → 방 B(+4000,+2000, 같은 방이지만 번호를 돌림: 밀기 90f = **b2**) → MAIN3 반사판 a0 + 반사판 b2가 위 → 오른쪽 Goal. 답 [0, 2]. 수치는 sim43으로 정하고 엔진 OBJ로 맞춤.
- **변경할 파일:** `StageBase.gd` · `OrangeHole.gd` · `TesseractRoom.gd` · `HUD.gd` · `StageAudio.gd` · `ReplayRunner.gd` · `FlowRunner.gd` · `tools/stage_sim/sim43.py`·`t157.py`(새) · 테스트 씬 · 문서(ARCHITECTURE·GIMMICKS·RULES 없음·PROGRESS).
- **검증:** checks PASS · `t157.py obj`(sim43 = 엔진 OBJ 줄) · 헤드리스 ReplayRunner objects + 테서랙트 칸(81~90·134·139·142) + 1~144 구간 회귀 · 테스트 씬 다섯 층 스크린샷.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: [본 맵 1 준비](../screenshots/T157-double-tesseract.png) · [본 맵 2 준비](../screenshots/T157-main2.png) · [방 B](../screenshots/T157-roomB.png) · [본 맵 3 비행](../screenshots/T157-main3.png).
- 본 맵 1: 층 줄 다섯 칸(첫 칸 주황), 방 A 문(700,324) 열림 + 방 B 문(560,70) 흐린 몸체 + 점선 고리, 후보 윤곽 여섯. 처음엔 방 A·B 윤곽이 같은 밝기·같은 기호라 어느 방 것인지 안 보였다 → 방 B 윤곽 알파 0.4로 고침(본 맵 2에서 1.0).
- 방 A·B: 테스트라 같은 방(번호만 돌림). 위쪽 포인트(y 30)가 층 줄과 겹침 — T126a 때와 같은 테스트 배치 문제, 스테이지 방은 포인트 y ≥ 80(T127 메모 그대로).
- 본 맵 2: 반사판 a0이 주황 + 격자 테로 생김, 방 A 문 흐린 고리(닫힘), 방 B 문 열림(주황 링), 준비 패널·아이템 바 다시, 층 줄 셋째 칸. 본 맵 3: 반사판 둘(a0·b2) + 두 문 흐림, 우주선이 위 → 오른쪽 Goal.
- **검토한 대안 → 추천안 → 이유:**
  - 층 표현: enum에 MAIN2_MID·ROOM_B를 더함 vs **enum 그대로 + `tess_layer`** → 후자. `tess_phase == MAIN2`를 "마지막 본 맵"으로 읽는 곳이 StageBase·HUD·ChargeStation·RescueCapsule·StarPickup·FlowRunner 여럿이라 enum을 바꾸면 옛 칸을 건드림. 중간 본 맵은 "문 열린 본 맵" = MAIN1과 규칙이 같다.
  - 방 B 문 숨기기: 중력 그룹에서 빼기 vs **그룹에 두고 가속 0** → 후자. 다시 넣으면 그룹 끝으로 가 합산 순서가 바뀜(시뮬과 비트 어긋날 수 있음). 0을 더하면 값이 같다.
  - 입력 형식: 스펙의 `tess_solution` 배열 vs **export 셋 더함(`_b`)** → 후자. `tess_solution`은 Dictionary로 추론된 export라 타입을 바꾸면 옛 테서랙트 씬 전부를 고쳐야 함.
  - sim43: 커널에 층 셋을 넣기 vs **층마다 단일 커널 run** → 후자. 엔진이 층마다 frame 0 새 시작이라 같은 결과, 엔진 OBJ 15줄과 프레임까지 일치.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. `StageBase`(`tess_rooms`·`tess_layer`·`tess_point_b`·export `_b` 셋·`_start_mid`·`_open_tess_element`·`_reset_layer`·`is_double_tess`·`tess_layer_count`·`tess_combo*`·`TESS_LATER_ALPHA`), `OrangeHole`(`room_id`·`make_dormant`·`open`·점선 고리 `_draw`), `TesseractRoom.room_id`, `HUD`(다섯 칸·층 번호), `StageAudio`(방에서 나오면 `tess_out`), `FlowRunner`(중간 층 입력), `ReplayRunner`(조합·`tess_b`·OBJ 15줄), `sim43.py`·`t157.py`, 테스트 씬 `T157_Tess2.tscn`.
- **테스트 수치(sim43 = 엔진):** MAIN1 코어 254 → 방 A [255,345] = a0 → MAIN2 출발 0, 반사판 a0이 위로 → 방 B 문 코어 265 → 방 B [266,356] = b2(번호 돌림: [265,275] = b0, [265,310] = b1) → MAIN3 [0,60] WIN 300. force 0~8: 답 2만 WIN, 나머지 MAP_OUT 285·282·371·313·313·354·350·350. 방 B 방치 TIMEOUT 7200(point −1).
- **회귀:** 헤드리스 ReplayRunner 1~60(+objects)·61~105·106~125·126~149 모두 DONE true(81~90·129·134·139·142 `WRONGk` 포함), `t157.py eq` 2,300 runs fails 0, checks PASS, 편집기 실행 게임 로그 에러 0.
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(OBJ) · 회귀 ✓
- **알려진 한계:** 정거장·구조 캡슐·별이 방 A 요소면 본 맵 2에서 아직 `_tess_wait`(본 맵 3에서 나타남) — 146~149에서 방 A 요소로 쓰려면 그 칸에서 `tess_layer`로 깨우기. 방 A·B 그림이 같음(방 이름 글자 없음) — 스테이지에서 방 안 천체가 달라 구별됨, 필요하면 146 리뷰에서.

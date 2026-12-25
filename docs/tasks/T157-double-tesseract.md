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
- (마감 때)

## 구현 결과 (마감 시 작성)
- (마감 때)

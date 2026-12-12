# T126a. 테서랙트 엔진 (주황 블랙홀 + 방 + 오렌지 요소) 🔍

> PLAN.md T126a + 스펙 `docs/superpowers/specs/2026-12-13-stage81-90-ideas.md` 1·2·5절이 원본 요구사항이다. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 한 씬 두 층(본 맵 1 → 방 → 본 맵 2). 테스트 씬에서 맞는 포인트 = WIN, 틀린 포인트 둘 = 본 맵 해법 실패(`WRONGk`), 리플레이 1~80 + objects 그대로, 세 층 스크린샷.
- **켜짐:** 스테이지 직속 자식 `TesseractRoom`이 있을 때만(`StageBase.tess_room`). 없으면 지금 코드와 한 줄도 다르게 돌지 않는다(`tess_phase` = MAIN2 취급, 모든 분기는 `tess_room != null`).
- **층 `tess_phase`:** `MAIN1`(0) · `ROOM`(1) · `MAIN2`(2).
  - **MAIN1:** 준비 단계로 시작. 연료 = `tess_fuel_seconds`. 리플레이 입력 = export `tess_solution`(`{"launch_frame": int, "thrust": [A,B,…]}`, 프레임 = 스테이지 시작부터). 오렌지 요소는 트리에서 빼 둔다(그룹·물리 없음) — 자리는 `TessOutline`(주황 점선 윤곽 + 포인트 기호)만.
  - **주황 블랙홀 `OrangeHole.gd`(`BlackHole_Orange.tscn`):** 중력 = `BodyClass.BLACK_HOLE` 그대로, 영향권 링 보라 그대로(`apply_viz`), 몸체만 주황 SVG. KillZone 없음. 코어 판정 = **StageBase 기하**(적분 뒤 접촉 자리, 우주선 중심 거리 < `hitbox(body)`) → `_enter_room()`(실패 아님). MAIN2에서 닫힘: 중력 그룹에서 빠지고 흐린 고리 그림.
  - **ROOM:** 우주선 = `room.global_position + entry_pos`, 속도 `entry_vel`(들어간 상태와 무관), `frame` 이어짐, 입력·연료 탱크 1 이어짐, 준비 단계 없음. 맵 밖 = `room_bounds`(방 로컬 → 전역) + `bounds_margin`. 방 안 천체 = 기존 프리팹(먼 좌표라 본 맵 영향권 밖 → 중력 합산 무변경). 포인트 판정 = StageBase 기하(중심 거리 < `TESS_POINT_R` 26 + Reach 18 = Goal과 같은 44) → `tess_point = index` → MAIN2.
  - **MAIN2:** 고른 포인트의 요소를 트리에 다시 넣고(주황 `modulate` + `orange_veil` 테), 윤곽 셋 지움. `frame` = 0, `sim_time` = 0, `launched` = false, 우주선 = 시작 자리·`hold()`, 연료 = `fuel_seconds`(+ 우주선 아이템), 입력 = `solution_thrust`/`launch_frame`(기존 그대로, MAIN2 시작부터). 열·잠김·빙결·궤적·추진 기록·`_frb_prev` 초기화. 시그널 `tess_main2` → HUD가 준비 패널 + 아이템 바를 다시 만든다.
  - **아이템:** `arm_item`/`arm_ship_item`은 테서랙트 스테이지에서 MAIN2 아닐 때 거절, HUD 아이템 바도 MAIN2에서만.
  - **`force_point` export(-1):** 0 이상이면 `_ready`에서 바로 MAIN2(그 포인트)로 — ReplayRunner `WRONGk`·테스트용.
- **방 `TesseractRoom.gd`:** Node2D, export `room_size`(1152×648)·`entry_pos`·`entry_vel`. 자식 `TesseractPoint`(export `index`·`element` NodePath(본 맵 요소)). 그림 = 빛 줄 격자(코드, ③-5) + 포인트 기호(●▲◆) + 생길 요소 작은 이름. 방 안 천체는 방 자식.
- **카메라:** 작은 맵 = 우주선 Camera2D limit을 층 사각형으로(+ `reset_smoothing`). 큰 맵 = `StageCamera.set_bounds(rect)`. 방에서는 Goal 화살표 숨김.
- **HUD 층 표시:** 위 가운데 점 셋 "본 맵 · 테서랙트 · 본 맵"(지금 층 밝게), 테서랙트 스테이지만.
- **리플레이:** ReplayRunner — `tess_solution`이 있으면 기본·별·아이템 해법이 같은 `tess_solution`을 쓰고 `stage.tess_point == tess_answer`여야 WIN으로 센다(줄에 `point=k`). IDLE = 두 해법 모두 비움. `<id> WRONGk`(k = 답 아닌 포인트) = `force_point = k`로 기본·별·아이템 해법 → 모두 실패여야 함 → DONE 줄 끝 `wrong_fails=`. 프레임 = MAIN2 프레임.
- **에셋(추천안 적용 + ASSETS "사람 선택 대기"):** `space/blackhole_orange.svg`(후보 2) · `effects/orange_veil.svg`(빛 줄 격자 테). 포인트 기호·격자·윤곽·층 표시는 코드 그림.
- **테스트 씬 `scenes/tests/objects/T126a_Tess.tscn`:** 작은 맵, 출발 → 주황 블랙홀, 방(+4000)에 행성 M + 포인트 셋(0 반사판 = 답 · 1 행성 S · 2 바람 띠). OBJ 줄: 맞는 포인트 WIN · `force_point` 1·2 실패 · 방에서 다른 길이 → 다른 포인트. 수치는 엔진 헤드리스 훑기로 정함(시뮬 sim32는 T126b).
- **변경할 파일:** `StageBase.gd` · `OrangeHole.gd` + `BlackHole_Orange.tscn` · `TesseractRoom.gd`·`TesseractPoint.gd`·`TessOutline.gd` + 프리팹 · `HUD.gd` · `StageCamera.gd`(`set_bounds`) · `ReplayRunner.gd` · `GameState`(문구 없음 — 실패 코드 안 늘어남) · SVG · 테스트 씬 · `AssetPreview` · 문서(ARCHITECTURE·GIMMICKS·ASSETS·RULES·PROGRESS).
- **검증:** checks PASS · 헤드리스 ReplayRunner 1~80 + objects true(T126a OBJ 줄 포함) · 테스트 씬 세 층 스크린샷(본 맵 1 윤곽·방·본 맵 2 요소).

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: [본 맵 1 준비](../screenshots/T126a-main1.png) · [방](../screenshots/T126a-room.png) · [본 맵 2 준비](../screenshots/T126a-main2.png) · [본 맵 2 비행](../screenshots/T126a-main2-flight.png).
- 본 맵 1: 주황 블랙홀(보라 링 그대로) + 후보 셋 윤곽(원 = 행성, 사각 = 바람 띠, 선분 = 반사판) + 기호 ●▲◆, 위 가운데 층 표시 첫 칸 밝음, 아이템 바 없음. 테스트 배치라 반사판·바람 띠 윤곽이 같은 자리에 겹침(스테이지에서는 자리를 나눔).
- 방: 빛 줄 격자(72px 칸 + 굵은 줄) + 주황 테, 진입 고리·화살촉, 포인트 고리 + 기호 + 요소 이름, Goal 화살표 숨김. 위쪽 포인트(y 30)가 층 표시 줄과 가까움 → 스테이지 방은 포인트를 y ≥ 80에 둔다(T127 메모).
- 본 맵 2: 반사판이 주황 + 격자 테로 생기고 다른 윤곽은 사라짐, 블랙홀 흐린 고리(물리 없음), 연료 100%(2.00초), 아이템 바·SHIP 패널이 다시 나옴, 층 표시 셋째 칸.
- **검토한 대안 → 추천안 → 이유:**
  - 요소 숨기기: `visible`/`process_mode` 끄기 vs **트리에서 빼기**(remove_child) → 빼기. 그룹 합산(중력·접촉·능력·바람)이 모두 트리 그룹을 보므로 빼면 한 곳도 안 고쳐도 물리가 0. 다시 넣으면 그룹이 그대로 돌아온다(`_ready` 재실행 없음).
  - 코어 판정: KillZone Area 시그널 vs **기하**(적분 뒤 중심 거리) → 기하. Area는 한 프레임 늦고(T23 반사판 이유) 시뮬 sim32와 프레임을 맞추기 쉽다.
  - 오렌지 외형: 요소마다 새 SVG vs **주황 modulate + 공용 테** → 공용 테(스펙 5절). 새 기믹이 오렌지 후보가 돼도 그림을 안 늘린다.
  - 층 표시: 점 셋만 vs **점 + 글자** → 글자. "테서랙트"가 처음 나오는 기믹이라 이름이 보이는 편이 낫다(작은 글자, 지금 층만 주황).

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. `OrangeHole.gd` + `BlackHole_Orange.tscn`, `TesseractRoom.gd`·`TesseractPoint.gd`·`TessOutline.gd`, `StageBase`(`tess_*` export·`_setup_tesseract`·`_tess_step`·`_enter_room`·`_start_main2`·`_orangeify`·`_set_layer_view`·`_layer_rect`·`has_tesseract`, win/별/아이템/출발 기록 MAIN2 규칙), `StageCamera.set_bounds`, `HUD`(층 표시·MAIN2 준비 다시), `ReplayRunner`(답 포인트 확인·`WRONGk`·`wrong_fails`·OBJ `point`/`force_point`/`tess`), `BodyClass.TESS_POINT_R`, SVG 2 + 후보 1, `AssetPreview`, GIMMICKS PNG 2, 테스트 씬 `T126a_Tess.tscn` + OBJ 7줄.
- **테스트 수치(엔진 헤드리스 훑기):** 출발 0, 방치로 코어에 닿는 frame 254(본 맵 1 추진 없음). 방 = 진입 (120,324)·(150,0), 얼음 행성 M (600,160). 방 밀기 [254, 254+N]: N 90 = P0 반사판 (1000,60) · N 10 = P1 행성 S (265,78) · N 45 = P2 바람 띠 (772,30) · 안 밀면 행성 둘레를 계속 돎(TIMEOUT). 본 맵 2 해법 [0,60] = P0 WIN 179 / P1 MAP_OUT 313 / P2 MAP_OUT 350(force_point도 같은 프레임).
- **리플레이 1~80 + objects:** 헤드리스 전체 DONE 모두 true(all_win·deterministic·idle_fails·all_star·base_no_star·items·objects_ok·wrong_fails — 1~80에 테서랙트 칸이 없어 `WRONGk` 줄은 아직 없음).
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(테스트 씬 OBJ) · 회귀 ✓
- **알려진 한계:** 시뮬(sim32)·엔진 일치·틀린 포인트 격자 도구는 T126b. 방 진입 순간 화면이 바로 바뀜(페이드 없음 — 스펙의 "페이드 0.5초"는 MAIN2 쪽이었는데 이것도 아직 없음, T127a 화면 보고 판단). 큰 맵 카메라 `set_bounds`는 테스트 씬(작은 맵)에서 안 돌려 봄 — 85·90(큰 맵) 때 확인. 오렌지 요소 후보 중 웜홀 짝(두 노드)은 포인트 하나 = 노드 하나라 아직 못 씀(85 때 `element`를 여러 개로).

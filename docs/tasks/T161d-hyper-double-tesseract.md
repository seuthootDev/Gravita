# T161d. 초강화 이중 테서랙트: 칠 + 문 B 삼킴 (150) 🔍

> PLAN T161 줄 + 아이디어 문서 `docs/superpowers/specs/2026-12-25-stage141-150-ideas.md` 9절 "이중 테서랙트(강화 2) → 초강화 이중 테서랙트" 줄 + 설계 문서 `2026-12-25-stage150-collapse-design.md` 끝 절(그림 목업 A)이 원본 요구사항이다. 엔진 틀 = `T157-double-tesseract.md`, 삼킴 = `T161a-collapse-hole.md`. 150줄 이내.

## 설계 (구현 전에 작성)
- **강화판 대비 더 센 것(한 줄):** 문 B가 가만히 있지 않다 — 본 맵 2(층 2) 진입 순간부터 붕괴 블랙홀 쪽으로 **점점 빨리 끌려가다 지평선에 닿으면 삼켜진다**(그 뒤 방 B로 갈 길 없음). 방 포인트 요소는 스테이지가 초강화판 기믹을 고름(150 = T162). 원본 규칙(문 → 방 → 포인트 → 요소)은 그대로.
- **켜짐:** `TesseractRoom.hyper`(export, 칠 + 끌림). 붕괴 블랙홀이 없으면 끌림 없음(칠만).
- **끌림 식(층 2 진입 기준 → 출발 ±6f에도 같은 길):** 층 frame f(본 맵 2 시작 = 0, 준비 단계에도 감) → `s = min(f / pull_f, 1)²`, 문 자리 `p = p0 + (c − p0)·s`(c = 붕괴 블랙홀 중심). `pull_f = round(TesseractRoom.pull_seconds × 60)`, 시작안 8초(`BodyClass.TESS_HYPER_PULL_S`). 방 B 층(frame 이어짐)에서도 계속 끌림(방은 맵 밖이라 물리 영향 없음).
- **삼킴:** 끌리는 동안 `collapse_body()` = 블랙홀 등급 몸체(그 밖엔 −1e9 → 안 삼킴: 본 맵 1 흐린 문 B·문 A·옛 칸 그대로). 일반 규칙 그대로 `중심 거리 − 몸체 ≤ 지평선`이면 `_swallow`(모든 그룹에서 빠짐 → 중력·코어 없음). s = 1이면 중심에 있으므로 늦어도 pull_f에 삼켜짐.
- **판정 순서(엔진 = 시뮬):** `_apply_collapse`(sim_tick 뒤·중력 앞)에서 먼저 문 자리 → 삼킴 → 중력 합산(이 프레임 자리) → 적분 → `_tess_step` 코어 판정(같은 자리). 시뮬 sim44: `tess['pull'] = 초`일 때 문 줄(종류 12) BBP[f] = 끌린 자리, 삼킴 줄에 종류 12(끌리는 문) 더함, 코어 판정이 BBP[f]·삼킴 마스크를 씀. pull 없으면 sim44 그대로(비트 같음, `t161a.py eq`).
- **그림(목업 A):** 문 = SVG `space/blackhole_tess_collapse.svg` — 검은 코어 + 주황 ACC 테 + **기운 정사각 두 겹(테서랙트 입방체 윤곽)** — 붕괴 블랙홀(기운 납작 타원 원반)과 모양으로 갈림. 중력 링·흐린 문 고리 = ACC 주황. 방 = 검은 바탕 + ACC 격자·빛 줄·테. 포인트 = ACC 고리 + 흰 기호. 오렌지 요소 = 초강화판 자체 칠(검은 몸 + 주황)을 지우지 않게 modulate 그대로(흰), 격자 베일·중력 링 주황만. 윤곽(TessOutline)은 주황 그대로.
- **끌림 보이기:** 끌리는 문 뒤로 블랙홀 쪽 짧은 주황 점선 꼬리(문 → 블랙홀 방향 60px, 그림만) — "끌려간다"가 정지 화면에서도 읽히게.
- **테스트 씬 `T161d_HyperTess.tscn`:** `T157_Tess2` 복사 + 두 방 `hyper` + 붕괴 블랙홀(맵 밖, 영향권이 맵에 안 닿는 작은 값 — 본 맵 1·3 길은 T157과 같음). 본 맵 2 해법은 sim44로 새로 찾음(끌린 문에 닿는 밀기).
- **OBJ 줄(`t161d.py obj` = 엔진):** 답(WIN) · 본 맵 2 늦게 출발 → 문이 이미 삼켜짐 → 방 B 못 감(실패) · T157 옛 본 맵 2 해법(문이 움직여 빗나감) · 블랙홀 없음(문 안 움직임 → 옛 해법 WIN).
- **바꿀 파일:** `TesseractRoom.gd` · `OrangeHole.gd` · `TesseractPoint.gd` · `StageBase.gd`(`_setup_tesseract`·`_start_mid`·`_apply_collapse`·`_orangeify`) · `BodyClass.gd` · SVG 하나 · `sim44.py` · `t161d.py`(새) · 테스트 씬 · `ReplayRunner.gd` OBJ 줄 · GIMMICKS 1·3절 · ASSETS 대기 · PROGRESS.
- **검증:** checks PASS · `t161a.py eq` fails 0(배경 ~7분) · OBJ 엔진 = 시뮬 · 리플레이 1~149 + objects true(옛 테서랙트 칸 81~90·129·134·139·142·144·146~149 그대로) · 스크린샷(본 맵 1 칠 · 본 맵 2 끌리는 문 · 삼킨 뒤).

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷(에디터 실행 `_tmp/t161d_shot.tscn` = 테스트 씬 리플레이, 본 맵 2 늦은 출발 460): [본 맵 1](../screenshots/T161d-hyper-tess-main1.png) · [방 A](../screenshots/T161d-hyper-tess-room.png) · [본 맵 2 f330 끌리는 문 B](../screenshots/T161d-hyper-tess-pull.png) · [f470 삼킨 뒤](../screenshots/T161d-hyper-tess-swallowed.png). 테두리·헤일로 없음, `<filter>` 없음, 게임 로그 에러 0, 새 제목 글자 두부 없음.
- **문 그림:** 대안 A 붕괴 블랙홀처럼 검은 몸 + 기운 주황 원반(일반 문 모양 그대로 색만) → 왼쪽 위 붕괴 블랙홀과 같은 모양이라 어느 쪽이 문인지 안 읽힘 / **B 원반 대신 기운 정사각 두 겹 + 모서리 줄(테서랙트 입방체, 적용)** — 본 맵 1에서 붕괴 블랙홀(타원 원반)과 바로 갈리고 "방으로 가는 문"이 모양에서 읽힘 / 대안 C 흰 테(테마 어긋남).
- **요소 칠:** 대안 A 옛 주황 modulate(1, .72, .42) → 초강화판의 검은 몸·주황 테가 짙은 갈색으로 뭉개짐 / **B modulate 흰 + 격자 베일·중력 링만 ACC(적용)** — 테스트 씬 반사판은 원본이라 파랗게 보이지만 150 요소는 초강화판 자체 칠이라 테마가 맞음.
- **끌림 식:** 대안 A 일정 속도(직선) → 삼켜질 때가 갑작스럽지 않고 "빨려 듦"이 약함 / **B s²(점점 빨리, 적용)** — 앞부분은 천천히 움직여 출발 판단이 쉽고 끝에 빨려 듦. 대안 C 블랙홀 크기에 묶음 → 층마다 frame 0으로 블랙홀도 작아지는 T161a 한계와 엮여 T162 전엔 못 정함.
- **보이기:** 정지 화면에선 꼬리 점선이 작게만 보임(f330) — 150 실제 화면에서 약하면 T162가 꼬리를 길게.
- **테스트 배치 한계:** 붕괴 블랙홀이 HUD 제목과 겹침·방 포인트가 층 줄과 겹침 — 테스트 씬 배치 문제(스테이지는 피함, T157 메모와 같음).

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** `TesseractRoom.hyper`·`pull_seconds` + ACC 그림 · `TesseractPoint.hyper` 그림 · `OrangeHole.make_hyper`·`start_pull`·`is_pulled`·`pull_update`·`collapse_body`·꼬리 그림 · `StageBase`(`_setup_tesseract` hyper 칠, `_start_mid` 끌림 시작, `_apply_collapse` 맨 앞 `pull_update`, `_orangeify`·`_orange_fields` hyper) · `BodyClass.TESS_HYPER_PULL_S` · SVG `space/blackhole_tess_collapse.svg` + GIMMICKS PNG · `sim44.py` `tess['pull']` · `t161d.py` · 테스트 씬 `tests/objects/T161d_HyperTess` · ReplayRunner OBJ 4줄 · 글꼴 다시 자름(테스트 씬 제목).
- **엔진 = 시뮬(OBJ 4줄, 처음 한 번에 같음):** `htess_answer` WIN 300(본 맵 2 idle이 끌린 문에 232에 닿음 → 방 B 밀기 [233,323] = b2) · `htess_late` 본 맵 2 출발 460 → 문 452에 삼킴 → MAP_OUT 1153 · `htess_miss` 밀기 [0,100](고정 문이면 155에 닿음) → MAP_OUT 204 · `htess_no_hole` 블랙홀 뺌 = 문 그대로(T157 답 265) WIN 300.
- **sim44 pull 없음 = 그대로:** `t161a.py eq 0 6` 71,622 run fails 0.
- **회귀:** 헤드리스 ReplayRunner 1~60(+objects)·61~105·106~125·126~149 모두 DONE all_win·objects_ok·wrong_fails true(옛 테서랙트 칸 81~90·129·134·139·142·144·146~149 포함), checks PASS, 편집기 실행 게임 로그 에러 0(편집기 로그 에러는 옛 `_tmp/t157_mid.gd`뿐).
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(테스트 씬 OBJ) · 회귀 ✓
- **알려진 한계(T162):** ① 끌림은 층 2 frame 기준이고 붕괴 블랙홀은 층마다 frame 0으로 작아짐(T161a ②) — 150에서 층마다 이어 자라게 하면 문 삼킴 때도 다시 잼. ② 시뮬은 출발 전 삼킴을 출발 frame으로 셈(`swf`만 다름, T161a ③ — late 줄 엔진 452 / 시뮬 460). ③ 문 B 삼킴 뒤 본 맵 3 흐린 문은 없음(삼킨 자리 그림 꺼짐). ④ 방 A 문(층 1)은 끌리지 않음(설계 시작안 그대로 — 원하면 T162에서 문 A도).

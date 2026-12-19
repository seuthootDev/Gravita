# T141b. 강화판 D — 반복 FRB · 캐링턴 폭풍 · 플라즈마 허리케인 (116~120용) 🔍

> PLAN.md T141b + 스펙 `docs/superpowers/specs/2026-12-18-stage111-120-ideas.md` 1·7절이 원본 요구사항이다. T136a/b·T141a와 같은 방식. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 원본(FRB·지자기 폭풍·플라즈마 폭풍)과 같은 규칙에 박자·범위만 더한 강화판 셋. 원본 수치·프리팹·동작은 그대로. 능력 무효 아이템은 강화판을 **원본 수준까지만** 내린다. 시뮬 `sim37` = sim36 + 강화판 D, 강화판 D가 없으면 sim36과 비트까지 같음(eq fails 0). 테스트 씬 3 + ReplayRunner OBJ 줄 = sim37. SVG 둘(반복 FRB 행성·허리케인) 추천안 → ASSETS "사람 선택 대기(나중에)", 캐링턴 = 코드 그림. GIMMICKS 1절로 옮기고 3절 그림 칸 + 나란히 스크린샷.
- **수치(BodyClass 강화판 D 표 한 곳):**
  - 반복 FRB(`AbilityPlanet` FRB + `strong`): 원본 박자(180f)마다 파면 `FRB_REPEAT` 3겹, 겹 i는 `FRB_REPEAT_GAP` 30f × i 늦게 출발(세기·속도·사라짐 같음). 파면 하나에 한 번 = 겹마다 따로 셈(겹 i 번호 = (f + shift − 30i) // 180). 겹 0은 원본과 같은 식.
  - 캐링턴 폭풍(`GeoStorm` + `strong`): 반주기 프레임 = round(원본 반주기 프레임 ÷ `CARRINGTON_DIV` 2), 위상 프레임 그대로. 도는 세기 = spin × `CARRINGTON_TURN` 1.5(× MAG_TURN). 영역 반경 그대로.
  - 플라즈마 허리케인(`PlasmaHurricane.gd` = PlasmaStorm 상속): 위험 반경 = `radius` × `HURR_SCALE` 1.3(판정 = 기존 hitbox 식). **바깥 회전 고리** = 중심 거리 < `radius` × `HURR_RING` 2.2 이면 자기장처럼 속도를 spin × `HURR_MULT` 2 × MAG_TURN(= 2.4 rad/s) 돌림(속력 그대로). spin 기본 −1(반시계, 소용돌이 그림 도는 방향과 같음).
  - **고리 회전 세기를 자기장 × 2로 바꿈(시작안 "자기장처럼"):** 고리 폭이 좁다(radius 40 → 위험 52, 고리 88). MAG_TURN 1.2면 속력 150에서 곡률 반경 125 — 고리를 스치고 지나갈 뿐 119 "반 바퀴 타고 돌아 나간다"가 안 됨. 2.4면 곡률 반경 ≈ 62로 고리 안을 돌 수 있다(OBJ 테스트로 확인).
- **능력 무효(원본 수준):** 반복 FRB → 한 겹(원본 FRB, 밀기 남김). 캐링턴 → 원본 반주기·세기 1(영역 남김, 지자기 폭풍 색). 허리케인 → 원본 폭풍(위험 반경 `radius`, 고리 없음). 시뮬 전역 `ability_on=False` = 원본이 전역 끔일 때와 같음(FRB·지자기 없음, 허리케인 = 원본 폭풍).
- **엔진 회전 합:** `_apply_abilities`의 `turn`을 float로(값은 그대로 — 정수 합 × MAG_TURN과 같은 수). 순서 = 행성 → 지자기(캐링턴 × 1.5) → 허리케인 고리(× 2). 시뮬 커널도 같은 순서.
- **노드:** `AbilityPlanet`(FRB `strong` → `frb_push` 겹마다, `_keeps_ability`에 FRB 포함, `_draw_frb` 겹 3) + `Planet_FrbRep.tscn`. `GeoStorm`(`strong` export, `spin_at`·`turn_mult`·붉은 오로라 그림) + `GeoStorm_Carrington.tscn`. `PlasmaHurricane.gd`(그룹 `hurricane`·`item_target`, `is_ability_object`, `ability_on` 세터가 hitbox, `ring_turn(pos)`, 고리 그림 = 코드) + `PlasmaHurricane.tscn`. 원본 스크립트의 원본 동작은 바꾸지 않는다.
- **시뮬 `sim37`:** sim36 복사 + `FRBf` 6칸(겹 수), `frb_last` (nF, 3) · `GEOf` 6칸(세기 배율, 설치탄 자기장 = 1) · 반주기 ÷2 · `storm` 항목 `strong=True` = `ST_r` × 1.3 + `HUf`(폭풍 번호, 고리 반경, spin × 2) 줄(자리 = `stp[j, f]`). lag 폴백 막음.
- **변경할 파일:** `BodyClass.gd`, `AbilityPlanet.gd`, `GeoStorm.gd`, `StageBase.gd`(_apply_abilities), 새 `PlasmaHurricane.gd` + 프리팹 3, SVG 2(`planets/frb_rep.svg`·`space/plasma_hurricane.svg`), `tools/stage_sim/sim37.py`·`t141b.py [eq|obj]`, 테스트 씬 3(`T141b_FrbRep`·`T141b_Carrington`·`T141b_Hurricane`) + `ReplayRunner.OBJECT_TESTS`, `AssetPreview`, 문서(ARCHITECTURE·GIMMICKS·ASSETS·RULES 확인).
- **검증 방법:** checks PASS, `t141b.py eq` fails 0, `t141b.py obj` = ReplayRunner OBJ(결과·프레임·민 횟수), objects 전부 true, 리플레이 1~115 true(StageBase·AbilityPlanet·GeoStorm을 건드렸으므로). 스크린샷: 원본·강화판·무효를 나란히 둔 진열 씬.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷(임시 진열 씬 `_tmp/showcase_d0/d1.tscn` + `showcase_d.gd`, 커밋 안 함, d0은 `freeze` 프레임 고정): `docs/screenshots/T141b-strong-d-frb.png`(FRB → 반복 FRB → 무효, 첫 파면 나이 45f) · `T141b-strong-d.png`(위 지자기 → 캐링턴 → 무효 · 아래 폭풍 → 허리케인 → 무효).
- 반복 FRB 파면: 대안 A 세 겹을 같은 색 → 겹이 원본 잔물결 링(파면 뒤 14px 두 줄)과 섞여 "몇 번째 겹"이 안 읽힘 / **B 뒤 겹을 푸른 청록(`C_FRB_REP`)으로 + 몸체 둘레 얇은 링을 겹 수만큼(적용)**. 한 화면에 파면은 최대 둘(첫 겹이 54f에 영향권에서 사라진 뒤 셋째가 60f에 나옴) — 스크린샷에서 원본 옆에 둘째 겹이 바로 보임. 무효는 원본과 같은 그림.
- 캐링턴(코드 그림): 대안 A 커튼 전체를 붉게 → 지자기 색(초록 = 시계·보라 = 반시계) 규칙이 사라져 방향이 안 읽힘 / **B 방향 색 커튼은 그대로, 아랫단만 붉은 커튼 + 바깥 붉은 링(적용)**. 반주기가 반이라 위쪽 남은 초 점이 2개(원본 3개) — 박자가 빠른 게 점 수로도 보임.
- 허리케인: 나선 팔 5개·진한 분홍 SVG(위험 원 × 1.3) + 바깥 고리(옅은 띠·경계 링·도는 호 8개와 화살촉). 화살촉 방향 = 우주선이 꺾이는 방향(자기장 그림과 같은 말투). 무효는 원본 크기 그림·고리 없음. 테스트 씬 창 실행(HUD 포함)도 확인 — 겹침·글자 잘림 없음.
- **고리 회전 × 2 확인(설계 줄):** 시뮬 sim37 — 반시계 고리를 위로 스치면 최대 94° 꺾여 빠져나감(`hurricane_ring`), 시계 고리(`spin` 1)를 위로 스치면 v 220·y 238~244에서 149° 꺾임(거의 U턴, 위험 원 안 닿음). 119 "반 바퀴 타고 돌아 나간다"는 띠가 좁으니(6px) 스테이지 바퀴가 속력·자리를 맞추고 robust로 잰다.
- 결함 확인: 테두리·헤일로 없음, `<filter>` 없음, 겹침 없음.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. `BodyClass` 강화판 D 표, `AbilityPlanet`(FRB `strong`: `frb_reps`·겹별 `frb_push`·`_draw_frb_wave`, `_keeps_ability`에 FRB), `GeoStorm`(`strong`·`half_frames`·`turn_mult`·`_draw_red`), 새 `PlasmaHurricane.gd`, 프리팹 3(`Planet_FrbRep`·`GeoStorm_Carrington`·`PlasmaHurricane`), SVG 2, `StageBase._apply_abilities`(float `turn` + 캐링턴 배율 + 허리케인 고리), `sim37.py`·`t141b.py`, 테스트 씬 3 + OBJ 10줄, `AssetPreview` 2, GIMMICKS PNG 4(반복 FRB·허리케인 SVG 변환 + 지자기·캐링턴 스크린샷 자름), 글꼴 서브셋(테스트 씬 이름 글자).
- **엔진 = 시뮬(헤드리스 OBJ, 첫 시도 일치):** frb_rep_push WIN 307 밂 1 · frb_rep_second(L 140, 원본은 0번 밂) MAP_OUT 415 밂 1 · frb_rep_ability_off MAP_OUT 508 밂 0(= 원본) · carrington_flip(L 0, 원본 WIN 123) MAP_OUT 360 · carrington_window(L 110) WIN 246 · carrington_ability_off WIN 123(= 원본) · hurricane_hit(원본 MAP_OUT) STORM 137 · hurricane_ring(y 290, 원본 STORM) MAP_OUT 273 · hurricane_cw MAP_OUT 313 · hurricane_ability_off MAP_OUT 360(= 원본). `t141b.py orig`로 같은 배치 원본 값 확인.
- **sim37 = sim36:** `t141b.py eq 0 8` 85배치 35,280 run fails 0.
- **리플레이 1~115 + objects:** 헤드리스 1~115 전부 DONE `all_win=true`, false 0개(1~40 · 41~80 · 81~115) · objects 줄 전부 true(`objects_ok=true`).
- **스크린샷:** [`T141b-strong-d-frb.png`](../screenshots/T141b-strong-d-frb.png) · [`T141b-strong-d.png`](../screenshots/T141b-strong-d.png)
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(테스트 씬) · 회귀 ✓
- **알려진 한계:** 반복 FRB 겹은 한 프레임에 하나만 민다(겹 사이 120px라 실제로 둘이 겹칠 일 없음). 허리케인 고리 판정은 우주선 중심·이 프레임 폭풍 자리(자기장과 같은 말투), 고리 안 위험 원은 그대로 `STORM`. 설치탄 `Payload` 폭풍은 원본 폭풍 그대로(허리케인 아님). 캐링턴 장식(`decor`)은 원본 그림.

# T136a. 강화판 A — 용암 행성 · 액체질소 행성 · 가속 반사판 (101~105용) 🔍

> PLAN.md T136a + 스펙 `docs/superpowers/specs/2026-12-16-stage101-110-ideas.md` 1·7절이 원본 요구사항이다. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 원본(화염·얼음·반사판)과 같은 규칙에 수치만 센 강화판 셋. 원본 수치·프리팹은 그대로. 능력 무효 아이템은 강화판을 **원본 수준까지만** 내린다(끄지 않음). 시뮬 `sim34` = sim33 + 강화판, 강화판이 없으면 sim33과 비트까지 같음(eq fails 0). 테스트 씬 + ReplayRunner OBJ 줄 = sim34. 새 SVG 셋 추천안 적용 → ASSETS "사람 선택 대기(나중에)", GIMMICKS 1절로 옮김. C13에 강화판 겹침 검사.
- **수치(BodyClass 강화판 표 한 곳, 스펙 1절 시작안 그대로):**
  - 용암 = 화염 + `strong`: 열 영역 반경 = (몸체 + HEAT_MARGIN) × `STRONG_ZONE` 1.3, 열 오름 = HEAT_RATE × `LAVA_HEAT` 2(식힘은 화염과 같음).
  - 액체질소 = 얼음 + `strong`: 서리 영역 반경 = (몸체 + FROST_MARGIN) × 1.3, 감속 = ICE_DRAG × `LN2_DRAG` 2.
  - 여럿이 겹치면 센 값 하나(감속·열 오름 모두 프레임당 한 번, 센 쪽). 서리·열 상쇄(김)는 원본 규칙 그대로 — 영역만 커진 것.
  - 가속 반사판: 튕긴 뒤 속도 × `REFLECTOR_BOOST` 1.2(원본은 × REFLECTOR_DAMP 0.9), 그 뒤 우주선 `max_speed`로 자름(스테이지 상한 그대로).
- **능력 무효:** 강화판 행성은 `ability_on=false`여도 능력이 남고 강화만 빠진다(`strong_active() = strong and ability_on`). 그림도 원본(영역 크기·색)으로. 가속 반사판은 `is_ability_object` + 그룹 `item_target`(HUD 대상), 능력 무효면 원본 반사판(× 0.9). 중력 아이템은 반사판에 안 먹음(중력원 아님).
- **노드:** `AbilityPlanet` export `strong`(bool, ICE·FIRE에만 뜻) + 프리팹 `Planet_Lava.tscn`(ability FIRE, strong)·`Planet_Ln2.tscn`(ICE, strong). `ReflectorBoost.gd`(Reflector.gd 상속, 튕김 배율만 바꿈) + `Reflector_Boost.tscn`. Reflector.gd는 튕긴 뒤 속도를 `_bounce_out()`으로 뺌(원본 동작 같음).
- **시뮬 `sim34`:** sim33 복사 + `planets` 항목 `strong=True`(ab ice/fire), `refl` 항목 `boost=True`. `item='ability_off'`가 강화판에 걸리면 원본으로 남김(행성 목록에서 빼지 않음). 영역 판정·감속·열 오름 위 식. 반사 = 배율 뒤 `vm`으로 자름.
- **C13:** `tools/mag_overlap.py`에 강화판 겹침 추가 — 용암 영역이 다른 열 영역(화염·용암)과, 액체질소 영역이 다른 서리 영역(얼음·액체질소)과 겹치면 실패. 왜: 같은 종류가 겹치면 어느 수치가 걸리는지 안 보인다(강화판은 "원본과 차이"를 읽는 기믹). 용암 × 액체질소(김)는 허용.
- **변경할 파일:** `BodyClass.gd`, `AbilityPlanet.gd`, `StageBase._apply_abilities`, `Reflector.gd` + `ReflectorBoost.gd`, 프리팹 3, SVG 3(`planets/lava.svg`·`planets/ln2.svg`·`space/reflector_boost.svg`), `tools/stage_sim/sim34.py`·`t136a.py [eq|obj]`, 테스트 씬 3(`T136a_Lava`·`T136a_Ln2`·`T136a_Boost`) + `ReplayRunner.OBJECT_TESTS`, `AssetPreview`, `mag_overlap.py`, 문서(ARCHITECTURE·GIMMICKS·ASSETS·RULES).
- **검증 방법:** checks PASS, `t136a.py eq` fails 0, `t136a.py obj` = ReplayRunner OBJ(결과·프레임), objects 전부 true, 리플레이 1~100 true(원본 코드 경로가 바뀌므로). 스크린샷: 원본과 강화판을 나란히 둔 진열 씬.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: `docs/screenshots/T136a-strong-a.png`(임시 진열 씬 `_tmp/showcase.tscn`, 지움 안 함·커밋 안 함): 위 줄 화염 S → 용암 S → 얼음 S → 액체질소 S, 아래 줄 능력 무효 용암·액체질소(원본 영역·색으로 내려감) · 반사판 / 가속 반사판 · 능력 무효 가속 반사판(회청).
- 용암 몸체: A 검은 다각형 판 타일 → 작게 보면 **축구공**처럼 읽힘(첫 스크린샷) / B 밝은 용암 바다 + 둥근 지각 덩이 → **B 적용**. 화염(밝은 주황)보다 붉고 어둡고, 화산(가는 금)과도 갈린다. A는 ASSETS 대기에 커밋 해시로.
- 액체질소 냉기: 코드 `_draw`에서 흘러내리는 반투명 원 → 검은 배경 위에서 **회색 연기 얼룩**으로 보여 버림. SVG 안 냉기 원 겹만 남김.
- 강화 표시: 판정 링 바깥 6px 끊긴 링(16조각) + 링 굵기 2.5 + 원판 진하게. 대안(색만 바꿈)은 원본 옆에서 "더 센 것"이 안 읽힘. 판정 링 자체는 둥근 실선 그대로(경계 = 판정).
- 용암 열기 호·불씨가 2배 빨리 돎 = 열이 2배 빨리 오름. 가속 반사판은 금 테 + 화살 무늬(속도가 붙는다), 튕김 섬광은 원본 그대로.
- 가속 반사판 배율: 스펙 "× 1.2"를 원본 × 0.9 **대신** × 1.2로 읽음(무효 = 보통 반사판 × 0.9, 스펙 표 "일반 반사판"). 대안(원본 × 0.9 × 1.2 = 1.08)은 차이가 작아 "속도가 붙음"이 안 보인다.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. `BodyClass` 강화판 표, `AbilityPlanet`(`strong`·`strong_active`·`ice_drag`·`heat_rate`·`_keeps_ability`·`_draw_strong_mark`), `StageBase._apply_abilities`(센 값 하나), `Reflector._bounce_out` + `ReflectorBoost.gd`, 프리팹 3, SVG 3, `sim34.py`·`t136a.py`, 테스트 씬 3 + OBJ 8줄, `AssetPreview`, C13(`mag_overlap.py` 강화판 겹침), GIMMICKS PNG 3.
- **엔진 = 시뮬(헤드리스 OBJ, 첫 시도 일치):** lava_orbit_heat HEAT 127(화염 187) · lava_ability_off HEAT 187 · lava_fast_pass HEAT 111(화염이면 WIN 121) · ln2_drag PLANET 161(얼음 235) · ln2_ability_off PLANET 235 · boost_bounce WIN 245(보통 270) · boost_ability_off(아이템) WIN 270 · boost_cap(상한 250, 출발 밀기 60f) WIN 197 peak 250.
- **sim34 = sim33:** `t136a.py eq 0 20` 71배치 29,512입력 fails 0.
- **리플레이 1~100 + objects:** 헤드리스 전부 DONE, false 0개(1~50·51~100 각 약 4분).
- **스크린샷:** `docs/screenshots/T136a-strong-a.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(테스트 씬) · 회귀 ✓
- **알려진 한계:** 전역 시뮬 인자 `ability_on=False`(탐색 대조용)는 강화판도 완전히 끈다 — 아이템 효과는 `item='ability_off'`로 잰다. 101 스테이지는 원본 화염을 용암 옆에 둬야 함(스펙 1절). 가속 반사판의 상한은 피날레 안이면 피날레 상한(엔진 `ship.max_speed`, 시뮬 `FINf[5]`).

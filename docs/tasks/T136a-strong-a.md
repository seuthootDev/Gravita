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
- **노드:** `AbilityPlanet` export `strong`(bool, ICE·FIRE에만 뜻) + 프리팹 `Planet_Lava.tscn`(ability FIRE, strong)·`Planet_Ln2.tscn`(ICE, strong). `ReflectorBoost.gd`(Reflector.gd 상속, 튕김 배율만 바꿈) + `Reflector_Boost.tscn`. Reflector.gd는 배율을 `_bounce_mult()`로 뺌(원본 동작 같음).
- **시뮬 `sim34`:** sim33 복사 + `planets` 항목 `strong=True`(ab ice/fire), `refl` 항목 `boost=True`. `item='ability_off'`가 강화판에 걸리면 원본으로 남김(행성 목록에서 빼지 않음). 영역 판정·감속·열 오름 위 식. 반사 = 배율 뒤 `vm`으로 자름.
- **C13:** `tools/mag_overlap.py`에 강화판 겹침 추가 — 용암 영역이 다른 열 영역(화염·용암)과, 액체질소 영역이 다른 서리 영역(얼음·액체질소)과 겹치면 실패. 왜: 같은 종류가 겹치면 어느 수치가 걸리는지 안 보인다(강화판은 "원본과 차이"를 읽는 기믹). 용암 × 액체질소(김)는 허용.
- **변경할 파일:** `BodyClass.gd`, `AbilityPlanet.gd`, `StageBase._apply_abilities`, `Reflector.gd` + `ReflectorBoost.gd`, 프리팹 3, SVG 3(`planets/lava.svg`·`planets/ln2.svg`·`space/reflector_boost.svg`), `tools/stage_sim/sim34.py`·`t136a.py [eq|obj]`, 테스트 씬 3(`T136a_Lava`·`T136a_Ln2`·`T136a_Boost`) + `ReplayRunner.OBJECT_TESTS`, `AssetPreview`, `mag_overlap.py`, 문서(ARCHITECTURE·GIMMICKS·ASSETS·RULES).
- **검증 방법:** checks PASS, `t136a.py eq` fails 0, `t136a.py obj` = ReplayRunner OBJ(결과·프레임), objects 전부 true, 리플레이 1~100 true(원본 코드 경로가 바뀌므로). 스크린샷: 원본과 강화판을 나란히 둔 진열 씬.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- (작성 예정)

## 구현 결과 (마감 시 작성)
- (작성 예정)

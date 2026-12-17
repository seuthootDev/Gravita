# T136b. 강화판 B — 밀리초 펄서 · 태양풍 폭풍 · 청색 거성 (106~110용) 🔍

> PLAN.md T136b + 스펙 `docs/superpowers/specs/2026-12-16-stage101-110-ideas.md` 1·7절이 원본 요구사항이다. T136a와 같은 방식. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 원본(펄서·바람 띠·태양)과 같은 규칙에 수치만 센 강화판 셋. 원본 수치·프리팹·동작은 그대로. 능력 무효 아이템은 강화판을 **원본 수준까지만** 내린다(끄지 않음). 시뮬 `sim35` = sim34 + 강화판 B, 강화판이 없으면 sim34와 비트까지 같음(eq fails 0). 테스트 씬 3 + ReplayRunner OBJ 줄 = sim35. 새 SVG 둘(밀리초 펄서·청색 거성) 추천안 적용 → ASSETS "사람 선택 대기(나중에)", 태양풍은 코드 그림. GIMMICKS 1절로 옮기고 3절 "그림 (원본 → 강화판)" 칸 + 나란히 스크린샷 `![]()`.
- **수치(BodyClass 강화판 B 표 한 곳, 스펙 1절 시작안 그대로):**
  - 밀리초 펄서: 켜짐·꺼짐 프레임 = 원본 프레임 ÷ `MS_PULSAR_DIV` 3(반올림, 원본 2초/2초 = 120f → 40f), 위상 프레임은 그대로(스테이지가 정함). 세기·영향권·코어 같음.
  - 태양풍 폭풍: 띠 가속 = `accel` × `SOLAR_WIND` 2(기본 120 → 240). 판정·방향 같음.
  - 청색 거성: `BLUE_GIANT` 줄 = 몸체 80 × `GIANT_SCALE` 1.4 = 112, 영향권 340 × 1.4 = 476, 세기 1,750만, min_dist 60. 코로나 여유 = CALM·FLARE × 1.4(28·98 → 반경 140·210), 플레어 켜짐 프레임 × `GIANT_FLARE` 1.5(주기 그대로).
- **능력 무효(원본 수준):**
  - 밀리초 펄서 → 원본 박자(÷3 없음). 그림도 원본 펄서처럼(빛줄기 색만 원본, 강화 표시 끔).
  - 태양풍 폭풍 → 일반 바람 띠(120, 원본 그림). 원본 띠는 예전처럼 무효 = 바람 없음.
  - 청색 거성 → 태양 수치(세기 1,600만·영향권 340·코로나 여유 20·70·플레어 원본 길이). **몸체 그림 크기는 그대로(112)** — 코로나만 줄어듦(스펙 표). 코로나 반경 = 112 + 20(> 몸체라 몸체 충돌 따로 없음 규칙 그대로).
- **노드:** 밀리초 펄서 = `PulsarMs.gd`(Pulsar 상속, `on_frames()`·`off_frames()` 덮어씀, `is_ability_object`, 그룹 `item_target`은 필요 없음 — 이미 중력원) + `Pulsar_Ms.tscn`. 청색 거성 = `BlueGiant.gd`(Sun 상속, `ability_on` 세터가 세기·영향권·코로나 여유·플레어 길이를 바꿈, `is_ability_object`) + `BlueGiant.tscn`. 태양풍 = `WindBelt` export `strong`(@tool) + 프리팹 `WindBelt_Solar.tscn`. 원본에 `is_ability_object`를 더하지 않으려고(원본 펄서·태양에 무효 아이템이 걸리면 아무 효과 없는 칸이 생김) 상속 스크립트로 나눈다(T136a 가속 반사판과 같은 이유).
- **원본 리팩터(동작 같음):** `Pulsar`에 `on_frames()`·`off_frames()`, `Sun`에 `corona_calm`·`corona_flare`·`flare_on_frames()` 변수/함수 — 원본은 지금 값 그대로.
- **강화 표시:** T136a처럼 판정 링 바깥 끊긴 링(펄서·거성), 태양풍은 띠 긴 변 바깥 6px 끊긴 줄 + 화살 간격 ½·흐름 ×2. 능력 무효면 표시 끔.
- **시뮬 `sim35`:** sim34 복사 + `pulsar` 항목 `strong=True`(켜짐 표 = ÷3, `item='ability_off'`면 원본), `wind` 항목 `strong=True`(acc × 2, 무효면 원본 acc로 **남김**), `sun` 항목 `strong=True`(BB 줄 = 거성 수치, 코로나 표 = 거성 식, 무효면 태양 수치 + 몸체 112). 전역 `ability_on=False`는 예전처럼(바람은 전부 끔, 펄서·거성 = 원본 수준 — 거성 코로나만). lag 폴백에는 강화판 B 막음(assert).
- **C13:** 강화판 B는 영역 겹침 대상 없음(펄서·태양은 영역 기믹 아님, 바람 띠는 겹치면 더함 — 원본 규칙). 바꾸지 않음.
- **변경할 파일:** `BodyClass.gd`, `Pulsar.gd`·`PulsarMs.gd`, `Sun.gd`·`BlueGiant.gd`, `WindBelt.gd`, 프리팹 3, SVG 2(`space/pulsar_ms.svg`·`space/blue_giant.svg`), `tools/stage_sim/sim35.py`·`t136b.py [eq|obj]`, 테스트 씬 3(`T136b_MsPulsar`·`T136b_Solar`·`T136b_Giant`, 원본 T23_Pulsar·T74_Belt·T58_Sun 배치에서 오브젝트만 바꿈) + `ReplayRunner.OBJECT_TESTS`, `AssetPreview`, 문서(ARCHITECTURE·GIMMICKS·ASSETS·RULES).
- **검증 방법:** checks PASS, `t136b.py eq` fails 0, `t136b.py obj` = ReplayRunner OBJ(결과·프레임), objects 전부 true, 리플레이 1~105 true(원본 코드 경로를 리팩터했으므로). 스크린샷: 원본과 강화판을 나란히 둔 진열 씬.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- (마감 때)

## 구현 결과 (마감 시 작성)
- (마감 때)

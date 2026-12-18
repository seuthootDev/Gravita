# T136b. 강화판 B — 밀리초 펄서 · 태양풍 폭풍 · 청색 거성 (106~110용) 🔍

> PLAN.md T136b + 스펙 `docs/superpowers/specs/2026-12-16-stage101-110-ideas.md` 1·7절이 원본 요구사항이다. T136a와 같은 방식. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 원본(펄서·바람 띠·태양)과 같은 규칙에 수치만 센 강화판 셋. 원본 수치·프리팹·동작은 그대로. 능력 무효 아이템은 강화판을 **원본 수준까지만** 내린다(끄지 않음). 시뮬 `sim35` = sim34 + 강화판 B, 강화판이 없으면 sim34와 비트까지 같음(eq fails 0). 테스트 씬 3 + ReplayRunner OBJ 줄 = sim35. 새 SVG 둘(밀리초 펄서·청색 거성) 추천안 적용 → ASSETS "사람 선택 대기(나중에)", 태양풍은 코드 그림. GIMMICKS 1절로 옮기고 3절 "그림 (원본 → 강화판)" 칸 + 나란히 스크린샷 `![]()`.
- **수치(BodyClass 강화판 B 표 한 곳, 스펙 1절 시작안 그대로):**
  - 밀리초 펄서: 켜짐·꺼짐 프레임 = 원본 프레임 ÷ `MS_PULSAR_DIV` 3(반올림, 원본 2초/2초 = 120f → 40f), 위상 프레임은 그대로(스테이지가 정함). 세기·영향권·코어 같음.
  - 태양풍 폭풍: 띠 가속 = `accel` × `SOLAR_WIND` 2(기본 120 → 240). 판정·방향 같음.
  - 청색 거성: `BLUE_GIANT` 줄 = 몸체 80 × `GIANT_SCALE` 1.4 = 112, 영향권 340 × 1.4 = 476, 세기 1,750만, min_dist 60. 코로나 여유 = CALM·FLARE × 1.4(28·98 → 반경 140·210), 플레어 켜짐 프레임 × `GIANT_FLARE` 1.5(주기 그대로).
- **능력 무효(원본 수준):**
  - 밀리초 펄서 → 원본 박자(÷2 없음). 그림도 원본 펄서처럼(빛줄기 색만 원본, 강화 표시 끔).
  - 태양풍 폭풍 → 일반 바람 띠(120, 원본 그림). 원본 띠는 예전처럼 무효 = 바람 없음.
  - 청색 거성 → 태양 수치(세기 1,600만·영향권 340·코로나 여유 20·70·플레어 원본 길이). **몸체 그림 크기는 그대로(112)** — 코로나만 줄어듦(스펙 표). 코로나 반경 = 112 + 20(> 몸체라 몸체 충돌 따로 없음 규칙 그대로).
- **노드:** 밀리초 펄서 = `PulsarMs.gd`(Pulsar 상속, `on_frames()`·`off_frames()` 덮어씀, `is_ability_object`, 그룹 `item_target`은 필요 없음 — 이미 중력원) + `Pulsar_Ms.tscn`. 청색 거성 = `BlueGiant.gd`(Sun 상속, `ability_on` 세터가 세기·영향권·코로나 여유·플레어 길이를 바꿈, `is_ability_object`) + `BlueGiant.tscn`. 태양풍 = `WindBelt` export `strong`(@tool) + 프리팹 `WindBelt_Solar.tscn`. 원본에 `is_ability_object`를 더하지 않으려고(원본 펄서·태양에 무효 아이템이 걸리면 아무 효과 없는 칸이 생김) 상속 스크립트로 나눈다(T136a 가속 반사판과 같은 이유).
- **원본 리팩터(동작 같음):** `Pulsar`에 `on_frames()`·`off_frames()`, `Sun`에 `corona_calm`·`corona_flare`·`flare_on_frames()` 변수/함수 — 원본은 지금 값 그대로.
- **강화 표시:** T136a처럼 판정 링 바깥 끊긴 링(펄서·거성), 태양풍은 띠 긴 변 바깥 6px 끊긴 줄 + 화살 간격 ½·흐름 ×2. 능력 무효면 표시 끔.
- **시뮬 `sim35`:** sim34 복사 + `pulsar` 항목 `strong=True`(켜짐 표 = ÷2(2026-12-18 ÷3에서 바꿈), `item='ability_off'`면 원본), `wind` 항목 `strong=True`(acc × 2, 무효면 원본 acc로 **남김**), `sun` 항목 `strong=True`(BB 줄 = 거성 수치, 코로나 표 = 거성 식, 무효면 태양 수치 + 몸체 112). 전역 `ability_on=False`는 예전처럼(바람은 전부 끔, 펄서·거성 = 원본 수준 — 거성 코로나만). lag 폴백에는 강화판 B 막음(assert).
- **C13:** 강화판 B는 영역 겹침 대상 없음(펄서·태양은 영역 기믹 아님, 바람 띠는 겹치면 더함 — 원본 규칙). 바꾸지 않음.
- **변경할 파일:** `BodyClass.gd`, `Pulsar.gd`·`PulsarMs.gd`, `Sun.gd`·`BlueGiant.gd`, `WindBelt.gd`, 프리팹 3, SVG 2(`space/pulsar_ms.svg`·`space/blue_giant.svg`), `tools/stage_sim/sim35.py`·`t136b.py [eq|obj]`, 테스트 씬 3(`T136b_MsPulsar`·`T136b_Solar`·`T136b_Giant`, 원본 T23_Pulsar·T74_Belt·T58_Sun 배치에서 오브젝트만 바꿈) + `ReplayRunner.OBJECT_TESTS`, `AssetPreview`, 문서(ARCHITECTURE·GIMMICKS·ASSETS·RULES).
- **검증 방법:** checks PASS, `t136b.py eq` fails 0, `t136b.py obj` = ReplayRunner OBJ(결과·프레임), objects 전부 true, 리플레이 1~105 true(원본 코드 경로를 리팩터했으므로). 스크린샷: 원본과 강화판을 나란히 둔 진열 씬.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷(임시 진열 씬 `_tmp/showcase_b0/b1.tscn` + `showcase_b.gd`, 커밋 안 함): `docs/screenshots/T136b-strong-b.png`(왼쪽 원본 → 가운데 강화판 → 오른쪽 능력 무효 강화판, 위 펄서 · 아래 바람 띠) · `T136b-strong-b-giant.png`(태양 → 청색 거성 → 무효, 플레어 중).
- 밀리초 펄서: 원본 실루엣 + 흰 가는 빛줄기·청록 겹 → 원본 옆에서 "더 날카롭고 밝음"이 읽힘(→ 2026-12-17 사람: 원본과 거의 같아 보임 — 아래 "다시 그림" 줄). 빛줄기 회전 3배(박자 3배와 같은 말투). 영향권 링 바깥 끊긴 링 = 강화 표시(용암과 같음). 대안(빛줄기 색만 바꿈)은 작은 크기에서 원본과 안 갈림. 두 번째 프레임에서 원본은 켜짐·밀리초는 꺼짐 — 박자 차이가 한 화면에 보임.
- 태양풍 폭풍: 대안 A 띠 색을 주황으로 바꿈 → 바람 띠라는 정체(보라 띠 + 초록 울타리)가 흐려짐 / **B 띠는 그대로, 화살만 금빛·간격 ½·흐름 ×2 + 긴 변 바깥 끊긴 금 줄(적용)** → "같은 바람, 더 셈"이 읽힘. 무효면 원본 띠 그림 그대로(바람 120).
- 청색 거성: 흰-파랑 몸체가 태양보다 1.4배, 코로나·영향권 링도 큼. 코로나 바깥 끊긴 링 = 강화 표시. 무효(오른쪽)는 영향권 링·코로나만 태양 크기로 줄고 몸체는 그대로(스펙 표 "크기는 그대로 — 코로나만 줄어듦"). 코로나 빛이 검은 배경에서 약간 회청으로 보임 — 테두리·헤일로 결함은 없고 흰-파랑 별로 읽혀 그대로 둠.
- 결함 확인: 테두리·헤일로 없음, 글자 없음, 겹침 없음.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. `BodyClass` 강화판 B 표(`MS_PULSAR_DIV`·`SOLAR_WIND`·`GIANT_SCALE`·`GIANT_FLARE`·`BLUE_GIANT`), `PulsarMs.gd`·`BlueGiant.gd`, `WindBelt` `strong`, 원본 리팩터(`Pulsar`·`Sun`, 동작 같음), 프리팹 3, SVG 2, `sim35.py`·`t136b.py`, 테스트 씬 3 + OBJ 9줄, `AssetPreview` 2, 글꼴 서브셋(테스트 씬 제목 "청색" 글자), GIMMICKS PNG 3.
- **엔진 = 시뮬(헤드리스 OBJ, 첫 시도 일치):** ms_pulsar_window MAP_OUT 353(÷3 때 394, 원본 펄서 WIN 445) · ms_pulsar_launch0 MAP_OUT 493(÷3 때 253, 원본 336 — ÷2 고침은 T138에서 OBJ 줄 갱신) · ms_pulsar_ability_off WIN 445(= 원본) · solar_tail WIN 159(원본 183) · solar_ability_off WIN 183(= 원본 띠, 원본 띠 무효는 267) · solar_cap(상한 200) WIN 218 · blue_giant_calm CORONA 64(태양 WIN 174) · blue_giant_ability_off WIN 174(= 태양) · blue_giant_flare CORONA 241(태양 257).
- **sim35 = sim34:** `t136b.py eq 0 20` 79배치 32,808 run fails 0.
- **리플레이 1~105 + objects:** 헤드리스 전부 DONE, false 0개(1~30·31~62·63~92·93~105).
- **스크린샷:** [`T136b-strong-b.png`](../screenshots/T136b-strong-b.png) · [`T136b-strong-b-giant.png`](../screenshots/T136b-strong-b-giant.png)
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(테스트 씬) · 회귀 ✓
- **알려진 한계:** 원형 바람(금성) 강화판은 안 만듦(원형 바람은 스테이지에서 뺐음, PLAN T74 절). 설치탄 `Payload` 바람 띠에 `strong`을 켜도 동작은 하지만 시뮬 `dep` 항목에는 strong 없음(쓰려면 sim에 더할 것). 밀리초 펄서 위상은 프레임 그대로라 스테이지는 `phase_seconds`를 ÷3 박자 기준으로 고른다. 편집기 로그의 `BlueGiant.gd corona_calm` 컴파일 에러·SVG 로드 실패는 파일을 디스크에 먼저 쓴 순서 탓(import·재로드 뒤 실행 정상).
- **다시 그림(2026-12-17 INBOX 15:35):** `pulsar_ms.svg` = 빛줄기 4줄기 X(가늘고 밝음) + 시계 방향 잔상 호 3 + 흰 코어 → 자홍. `PulsarMs.C_MS`(끊긴 링) 자홍, 능력 무효면 `_tint()`가 텍스처를 원본 `pulsar.svg`로 바꿈(전엔 색만). 물리·크기·영향권 그대로. 스크린샷 `T136b-strong-b.png`·`T137f-stage106.png` 다시 찍음, `docs/gimmicks/space_pulsar_ms.png` 갱신.

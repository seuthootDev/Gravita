# T145a. 강화판 E — 강화 블루 제트 · 초거대 제트 · 강화 TGF (121~123용) 🔍

> PLAN.md T145a + 스펙 `docs/superpowers/specs/2026-12-20-stage121-130-ideas.md` 1절이 원본 요구사항이다. T141a/b와 같은 방식. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 원본 번개 제트 셋(T80 블루·자이언트·TGF)과 같은 규칙에 범위·세기·박자만 더한 강화판 셋. 원본 수치·프리팹·동작은 그대로. `AbilityPlanet` BLUE/GIANT/TGF + `strong`(T136a 얼음·화염, T141b FRB와 같은 스위치). 능력 무효 아이템은 강화판을 **원본 수준까지만** 내린다(`_keeps_ability`에 셋 추가). 시뮬 `sim38` = sim37 + 강화판 E, 없으면 sim37과 비트까지 같음(eq fails 0).
- **수치(BodyClass 강화판 E 표 한 곳, 스펙 시작안 그대로):**
  - 강화 블루 제트: 빔 반폭 `BLUE_STRONG_HALF_W` 26(원본 20), 끝 = 영향권 × `BLUE_STRONG_REACH` 0.9(0.6), 가속 `BLUE_STRONG_ACCEL` 450(300).
  - 초거대 제트: 반폭 `SUPER_JET_HALF_W` 32(20), 끝 = 영향권 × `SUPER_JET_REACH` 1.3(1.0), 예고 `SUPER_JET_WARN_F` 30f(60, 그림만), 켜짐 90f·주기 240 그대로, 실패 `JET`.
  - 강화 TGF: 영역 = 몸체 + `TGF_STRONG_MARGIN` 135(90), 잠김 `TGF_STRONG_LOCK_F` 120f(60), 섬광 12f 그대로.
- **잠김 합치기:** `_apply_tgf`가 `tgf_lock_until = max(지금, frame + 잠김)`. 원본만 있으면 지금 값 ≤ frame + 59라 옛 식과 같음(eq로 확인). 봉인탄은 옛 식 그대로(덮어씀). `TgfLock` 호 = 남은 / 잠김 시작 길이(원본 60 그림 같음).
- **능력 무효(원본 수준):** 강화 블루 → 원본 블루(반폭 20·0.6·300), 초거대 → 원본 자이언트(예고 60f 그림 포함), 강화 TGF → 원본 TGF(90·60f). 시뮬 전역 `ability_on=False` = 원본이 전역 끔일 때와 같음(제트 없음).
- **노드:** `AbilityPlanet`(`jet_strong()`, `jet_half_w()`, `beam_end()`, `blue_accel`·`giant_hits`·`tgf_hits` 강화 값, `tgf_lock_f()`, `zone_radius`, `_draw_blue/_draw_giant/_draw_tgf` 강화 그림) + 프리팹 `Planet_JetBlueStrong`·`Planet_JetSuper`·`Planet_TgfStrong`. 원본 그림·동작은 바꾸지 않는다.
- **그림(스펙):** 강화 블루 = 원뿔 빔 더 굵고 흼(SVG 몸체 원뿔 둘) · 초거대 = 기둥 두 겹(자두 → 진홍, 바깥 진홍 테두리) · 강화 TGF = 섬광 별 더 큼 + 고리 두 겹(SVG + 코드 영역 링 두 겹). SVG 3: `planets/jet_blue_strong.svg`·`jet_super.svg`·`jet_tgf_strong.svg`.
- **시뮬 `sim38`:** sim37 복사 + `JETf` 13칸(8 반폭, 9 끝 배율, 10 블루 가속, 11 TGF 여유, 12 잠김). 원본 줄은 모듈 상수 그대로 넣어 같은 곱셈. TGF `lku = max(lku, f + 잠김)`. lag 폴백 막음.
- **테스트:** `T145a_BlueStrong`(T80 블루 배치, 원본 = 충돌, 강화 = 벗어남) · `T145a_Super`(T80 자이언트 배치, 원본 통과 길이 넓은 빔에 걸림) · `T145a_TgfStrong`(T80 TGF 배치, 넓은 영역·긴 잠김) + ReplayRunner OBJ 줄 = `t145a.py obj`.
- **변경할 파일:** `BodyClass.gd`, `AbilityPlanet.gd`, `StageBase.gd`(_apply_tgf), `TgfLock.gd`, 프리팹 3, SVG 3, `tools/stage_sim/sim38.py`·`t145a.py`, 테스트 씬 3 + `ReplayRunner.OBJECT_TESTS`, `AssetPreview`, 문서(ARCHITECTURE·GIMMICKS·ASSETS·PROGRESS·PLAN).
- **검증 방법:** checks PASS, `t145a.py eq` fails 0, `t145a.py obj` = ReplayRunner OBJ, objects 전부 true, 리플레이 1~120 true. 스크린샷 = 원본·강화판·무효 진열.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷(임시 진열 씬 `_tmp/showcase_e30/e225.tscn` + `showcase_e.gd`, 커밋 안 함, `freeze` 프레임 고정, 줄 = 블루 · 자이언트/초거대 · TGF, 열 = 원본 → 강화 → 강화(무효)): [`T145a-strong-e.png`](../screenshots/T145a-strong-e.png)(f 30: 기둥 켜짐·섬광) · [`T145a-strong-e-warn.png`](../screenshots/T145a-strong-e-warn.png)(f 225: 예고).
- 강화 블루: 대안 A 빔 색만 흰색 → 원본과 "같은 것"이 안 읽힘 / **B 원본 파랑 면 그대로 + 흰 심(뿌리 → 끝 가늘어짐) + 바깥 흰 테두리 + 화살촉 한 줄 더(적용)**. 길이 × 1.5·폭 × 1.3이 나란히 놓으면 바로 보임.
- 초거대: 대안 A 기둥 전체를 진홍 → 자이언트 색 규칙(붉은-보라 = 위험 기둥)이 사라짐 / **B 원본 기둥 그대로 + 바깥 진홍 겹·굵은 진홍 테두리, 꺼짐 점선도 진홍(적용)**. 예고 프레임(f 225)에서 원본은 기둥 75%까지 차오르고 초거대는 50% — "예고가 짧다"가 같은 순간에 보임. 영향권 링 밖까지 닿는 기둥 끝은 테스트 씬(HUD 포함) 창 실행으로도 확인(글자 잘림 없음).
- 강화 TGF: 영역 링이 1.33배 + 안쪽 끊긴 고리(12조각)가 천천히 돎 = 스펙 "고리 두 겹". 섬광 때는 면이 하얘져 안쪽 고리는 거의 안 보이지만 영역 크기 차이가 충분히 읽힘.
- SVG 3(후보 하나씩, 원본 실루엣 + 스펙 그림 줄) → ASSETS "사람 선택 대기(나중에)". 결함 확인: 테두리·헤일로 없음, `<filter>` 없음, 겹침 없음, 로그 에러 0.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. `BodyClass` 강화판 E 표 8줄, `AbilityPlanet`(`jet_strong`·`jet_half_w`·`beam_end`·`tgf_margin`·`tgf_lock_f`, `_keeps_ability` 제트 셋, 그림 셋, `zone_radius` GIANT = `beam_end`), `StageBase._apply_tgf`(max), `TgfLock`(시작 길이), 프리팹 3, SVG 3 + GIMMICKS PNG 3, `sim38.py`·`t145a.py`, 테스트 씬 3 + OBJ 10줄, `AssetPreview` 3, 글꼴 서브셋(테스트 씬 이름 넓·둥).
- **엔진 = 시뮬(헤드리스 OBJ, 결과·프레임 첫 시도 일치):** blue_strong_push WIN 197(원본 충돌 186) · blue_strong_wide(y 347) MAP_OUT 262(원본 충돌 142) · blue_strong_ability_off 충돌 186(= 원본) · super_off_pass WIN 303(= 원본) · super_reach(y 170, L 120) JET 250(원본 MAP_OUT 480) · super_shield / super_ability_off MAP_OUT 480 · tgf_strong_lock 충돌 91 잠김 91(원본 90·71) · tgf_strong_wide(L 216) 충돌 366 잠김 126(원본 WIN 388) · tgf_strong_ability_off WIN 388. 카운터 셋은 충돌 프레임을 엔진이 하나 더 셈(시뮬 113·90·125, `blue_gravity_up`과 같은 이유) → 엔진 값으로 적고 주석.
- **sim38 = sim37:** `t145a.py eq 0 4` 42,284 run + `eq 1 20` 48,876 run fails 0(T80 제트 배치·봉인탄 배치 포함).
- **리플레이 1~120 + objects:** 헤드리스 1~120 전부 `all_win=true … objects_ok=true`, false 0개.
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(테스트 씬) · 회귀 ✓
- **알려진 한계:** 봉인탄 잠김은 옛 식(덮어씀)이라 강화 TGF 120 잠김 중 봉인탄에 맞으면 60으로 줄 수 있음(스테이지 바퀴가 둘을 겹치면 BACKLOG 대신 배치로 피함). 초거대 기둥 끝은 영향권 밖이라 C13 같은 겹침 검사 대상 아님(빔은 원이 아님).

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
- (작성 예정)

## 구현 결과 (마감 시 작성)
- (작성 예정)

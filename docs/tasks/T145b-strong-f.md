# T145b. 강화판 F — 거대 요정 · 거대 플레어 마그네타 · 자기꼬리 행성 (126~128용) 🔍

> PLAN.md T145b + 스펙 `docs/superpowers/specs/2026-12-20-stage121-130-ideas.md` 1절이 원본 요구사항이다. T145a와 같은 방식. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 원본 붉은 요정(T58)·마그네타(T91)·자기장 행성(T42)과 같은 규칙에 범위·세기·박자만 더한 강화판 셋. 원본 수치·프리팹·동작은 그대로.
  `AbilityPlanet` SPRITE/MAGNETAR/MAG + `strong`(T145a와 같은 스위치). 능력 무효는 강화판을 **원본 수준까지만** 내린다(`_keeps_ability`에서 셋을 뺌 → 남김).
  시뮬 `sim39` = sim38 + 강화판 F, 없으면 sim38과 비트까지 같음(eq fails 0).
- **수치(BodyClass 강화판 F 표 한 곳, 스펙 시작안 그대로):**
  - 거대 요정: 부채꼴 반각 `GIANT_SPRITE_HALF_ANGLE` 60°(원본 40), 급유 그대로, 열 × `GIANT_SPRITE_HEAT` 2(0.8 → 1.6). 겹치면 센 값 하나.
  - 거대 플레어 마그네타: 평소 SGR 링 박자 그대로, **링 차례 c = (나이 계산의 몫)이 `posmod(c, 3) == 2`인 차례는 거대 링**(작은 링 대신):
    `FLARE_STEP` 10 px/f(× 2), 반폭 `FLARE_HALF_W` 16(× 2), 끝 = 영향권 × `FLARE_REACH` 1.6. 예고 `FLARE_WARN_F` 90f(그림·소리만). 실패 `FLARE`(보호막이 막음 — SGR과 같은 띠 위험).
  - 자기꼬리 행성: 영역 = 원(몸체 + MAG_MARGIN 90 = R) + 꼬리. 꼬리 방향 = `tail_dir_deg`(배치 값), 끝 = 중심에서 R + `MAGTAIL_LEN` 260,
    끝 반폭 `MAGTAIL_END` 30. 판정: Ls = R + 260 − 30, t = clamp(rel·d / Ls, 0, 1), 반경 r = R + (30 − R)·t, |rel − d·t·Ls| < r(가늘어지는 캡슐 = 물방울).
    회전 = spin × `MAGTAIL_TURN` 1.25 × MAG_TURN(1.2 → 1.5).
- **능력 무효(원본 수준):** 거대 요정 → 원본 요정(40°·0.8) · 거대 플레어 → 원본 마그네타(거대 링 없음, 작은 링 매 차례) · 자기꼬리 → 원형·1.2·원본 그림.
- **실패 사유 `FLARE`:** 결과 패널 문구 번역 키 + 13언어(SGR 줄 옆), 소리 = 충돌음 재사용, 시뮬 코드 20.
- **노드:** `AbilityPlanet`(`f_strong()`, `sprite_half()`, `sprite_heat()`, `flare_cycle(f)`, `sgr_hits` 거대 링 → `flare_hits`, `mag_turn_mult()`, `in_zone` 물방울, 그림 셋) + 프리팹
  `Planet_SpriteGiant`·`Planet_MagnetarFlare`·`Planet_Magtail`. `StageBase._apply_abilities`(요정 열 센 값·꼬리 회전 배율)·`_apply_hazards`/`_update_shield`(FLARE).
- **C13:** `tools/mag_overlap.py`가 자기꼬리 물방울(꼬리 방향·길이)을 다른 자기장 영역(마그네타·자기장 행성·자기꼬리)과 겹침 검사(물방울을 점 표본으로 근사). 자기장 행성끼리 원래 안 봄 → 자기꼬리가 낀 쌍은 봄.
- **그림(스펙):** 거대 요정 = 번개 가닥 더 많음, 진홍 · 거대 플레어 = 부푼 몸체 + 흰 굵은 링 · 자기꼬리 = 자기력선 겹 + 오로라 빛 꼬리 + 바깥 끊긴 링.
  SVG 3: `planets/sprite_giant.svg`·`magnetar_flare.svg`·`magtail.svg`(원본 실루엣, 색 더 극단·겹 하나 더, `<filter>` 없음). 부채꼴·링·꼬리 영역은 코드.
- **테스트:** `T145b_SpriteGiant`(T58 배치 + strong: 원본은 지나는 부채꼴을 넓은 부채꼴이 덮어 급유/열) · `T145b_Flare`(T91 Ring 배치: 거대 링 차례에 걸림/보호막/무효) · `T145b_Magtail`(T42 배치 + 꼬리: 원본 원 밖을 꼬리가 감음/무효) + OBJ = `t145b.py obj`.
- **변경할 파일:** `BodyClass.gd`, `AbilityPlanet.gd`, `StageBase.gd`, HUD/결과 패널 번역(FLARE), 프리팹 3, SVG 3, `sim39.py`·`t145b.py`, 테스트 씬 3 + `ReplayRunner.OBJECT_TESTS`, `mag_overlap.py`, `AssetPreview`, 문서.
- **검증:** checks PASS, `t145b.py eq` fails 0, `t145b.py obj` = ReplayRunner OBJ, objects 전부 true, 리플레이 1~120 true. 스크린샷 = 원본·강화판·무효 진열.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷(임시 진열 씬 `_tmp/showcase_f.gd` + `showcase_f620.tscn`(freeze 612)·`showcase_f555.tscn`, 커밋 안 함, 줄 = 요정 · 마그네타 · 자기장, 열 = 원본 → 강화 → 강화(무효)): [`T145b-strong-f.png`](../screenshots/T145b-strong-f.png)(f 612: 거대 링 나이 12) · [`T145b-strong-f-warn.png`](../screenshots/T145b-strong-f-warn.png)(f 555: 거대 링 45f 전 예고).
- 거대 요정: 대안 A 부채꼴 색만 진하게 → 넓이 차이가 안 읽힘 / **B 원본 부채꼴 색 그대로 + 반각 60°·번개 가닥 더 많음 + 진홍 테두리 두 줄(적용)**. 나란히 놓으면 부채꼴이 1.5배 넓은 게 바로 보이고, 무효 열은 원본과 같다.
- 거대 플레어: 대안 A 거대 링도 작은 링 색(자홍) → 작은 링과 구분 안 됨 / **B 흰 굵은 링 + 자홍 바깥 겹, 끝(영향권 × 1.6)은 옅은 점선(적용)**. 예고 프레임에서 원본은 평소 작은 링 예고, 강화판은 몸체가 부풀고 흰 테 — "큰 링이 온다"가 같은 순간에 구분된다. 거대 링 끝 점선이 이웃 행성까지 닿는 크기라 스테이지 배치 때 겹침 주의(진열 씬 간격 660에서도 겹침).
- 자기꼬리: 원 영역(노랑) + 청록 꼬리 물방울 + 오로라 줄무늬, 바깥 끊긴 청록 링 = 강화 표시. 물방울 끝 반폭 30이 화면에서 둥글게 닫혀 판정 모양과 같다. 무효 열은 원형만.
- SVG 3(후보 하나씩) → ASSETS "사람 선택 대기(나중에)". 몸체 SVG 차이(특히 자기꼬리 몸체)는 작아서 구분은 주로 코드 그림(부채꼴·링·꼬리)이 맡는다 — 사람이 바꿀 때 참고. 결함 확인: 테두리·헤일로 없음, `<filter>` 없음, 로그 에러 0.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로(커밋 15d7434). `BodyClass` 강화판 F 표, `AbilityPlanet`(`f_strong`·`sprite_half_deg`·`sprite_heat`·`flare_cycle`·`flare_hits`·`mag_turn_mult`·물방울 `in_zone`, 그림 셋), `StageBase`(요정 열 센 값·꼬리 회전·`FLARE`), 실패 키 `FAIL_FLARE` 13언어 + 글꼴 서브셋, 프리팹 3, SVG 3 + GIMMICKS PNG 3, `sim39.py`·`t145b.py`, 테스트 씬 3 + OBJ 10줄, `mag_overlap.py`(C13 물방울), `AssetPreview` 3.
- **엔진 = 시뮬(OBJ 10줄, `ReplayRunner.OBJECT_TESTS` T145b 절):** sprite_giant_refuel HEAT 187(원본 해법 WIN) · sprite_giant_linger HEAT 62 · sprite_giant_ability_off WIN 281 · flare_hit FLARE 25 · flare_after(출발 120) WIN 270 · flare_shield / flare_ability_off WIN 150 · magtail_catch 충돌 165 · magtail_ability_off MAP_OUT 359 · magtail_side(꼬리 0°) WIN 235.
- **sim39 = sim38:** `t145b.py eq` 99,400 run fails 0(T145a OBJ 배치 포함).
- **리플레이 1~120 + objects:** 헤드리스(`_tmp/rrloop.sh 1 120`) 120줄 전부 `all_win=true … objects_ok=true`, false 0개.
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(테스트 씬) · 회귀 ✓
- **알려진 한계:** 거대 플레어 예고는 그림만(소리 없음, 충돌음은 실패 때만). 거대 링 끝(영향권 × 1.6)은 C13 겹침 검사 대상이 아님(초거대 기둥과 같음) — 126~128 배치 바퀴가 거대 링이 다른 행성·Goal을 덮는지 직접 볼 것.

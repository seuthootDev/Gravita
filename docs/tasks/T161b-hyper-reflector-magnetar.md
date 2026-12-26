# T161b. 초가속 반사판 + 붕괴 마그네타 (150 초강화판 둘) 🔍

> PLAN T161 줄 + 아이디어 문서 9절(추천 🅰) + 설계 `docs/superpowers/specs/2026-12-25-stage150-collapse-design.md` 끝 절(그림)이 원본 요구사항이다.
> T161b는 일이 커서 다시 나눈다(T161a 문서 머리): **T161b = 초가속 반사판 + 붕괴 마그네타 + 중력원이 아닌 기믹 삼킴 틀**,
> T161c = 붕괴 웜홀·빨려 드는 혜성·조석 거성, T161d = 초강화 이중 테서랙트(그림 + 문 B 삼킴). 150줄 이내.

## 설계 (구현 전에 작성)
- **고른 까닭:** 다섯 중 이 둘은 이미 있는 강화판(가속 반사판 T136a·거대 플레어 마그네타 T145b)에 수치 한 겹 + 그림만 더하면 됨 → 한 바퀴에 엔진 = 시뮬까지 닫힘. 웜홀·혜성·거성은 움직임 모양(나선·물방울)이 새로 필요해 T161c.
- **초가속 반사판(`ReflectorBoost` + export `hyper`):** 튕긴 뒤 × `REFLECTOR_HYPER` 1.4(가속 1.2 대신) → 상한 자름 그대로, 판 길이 × `REFLECTOR_HYPER_LEN` 1.25(`eff_length()`, endpoints·그림 가로 scale이 씀). 능력 무효 = 원본 반사판(× 0.9, 길이 × 1). 프리팹 `Reflector_Hyper.tscn`.
- **붕괴 마그네타(`AbilityPlanet` MAGNETAR + strong + export `hyper`):** 거대 링이 SGR 차례 **2번에 1번**(`FLARE_HYPER_EVERY` 2, 강화 3), 거대 링 속력 × 1.3(`FLARE_HYPER_STEP` 13, 강화 10), 예고 × 2/3(`FLARE_HYPER_WARN_F` 60, 강화 90 — 아이디어 문서 "45 → 30"은 옛 수치 착오, 비율만 따름). 반폭·끝(영향권 × 1.6) 그대로. 능력 무효 = 강화판과 같음(능력 꺼짐). 거대 링 색 = 주황 ACC. 프리팹 `Planet_MagnetarCollapse.tscn`.
- **삼킴(공통 규칙 🅰):** 붕괴 마그네타는 행성이라 T161a 틀(`collapse_body()` = 몸체)로 이미 삼켜짐 — 그룹에서 빠져 SGR·거대 링·자기장 영역이 꺼짐. 반사판은 중력원이 아니므로 새 그룹 **`collapse_prey`**(StageBase `COLLAPSE_PREY_GROUP`)를 둬서 `_apply_collapse`가 Gravity 그룹과 함께 돈다. 초가속 반사판만 이 그룹(`collapse_body()` = 유효 길이/2, 중심 거리 − 그 값 ≤ 지평선). T161c 기믹도 이 그룹을 쓴다.
- **그림(설계 문서 끝 절):** 검은 몸 + 주황 ACC (255,165,80) 테두리. `space/reflector_hyper.svg`(128×24, 검은 판 + 주황 테두리·겹화살 셋), `planets/magnetar_collapse.svg`(검은 중성자별 몸 + 주황 자기력선·극 빛). `<filter>` 없음, 글로우는 반투명 겹. 무효 = 원본 반사판 색(기존 `_tint`) / 마그네타는 기존처럼 그림 그대로(능력 꺼짐 표시는 링이 없어짐).
- **시뮬 sim44:** `refl` 항목 `hyper=True` → RFf 줄 배율 1.4·길이 × 1.25(무효면 원본). RFf 6 → 8칸(6 = 반길이, 7 = 삼킴 대상). 붕괴 블록에서 대상 반사판이 닿으면 `rdead`(그 프레임부터 접촉 없음, `sw_f`도 셈). planets `hyper=True`(ab magnetar + strong) → MGRf 6 → 9칸(6 = BB 번호, 7 = every, 8 = step). ABf 14 → 15칸(14 = BB 번호) — 삼킨 행성의 자기장 영역·SGR·거대 링 끔. 능력 행성 assert는 **magnetar만 풀기**(나머지 능력 행성은 T161c 이후). 없으면 sim42와 비트까지 같음(`t161a.py eq`).
- **테스트:** 씬 `T161b_Reflector`·`T161b_Swallow` + `T145b_Flare`(props hyper) 줄 = `t161b.py obj`: 초가속 반사판 튕김(WIN·속력이 가속판보다 큼) · 무효 반사판 · 붕괴 마그네타 거대 링에 맞음(FLARE) · 삼킨 마그네타 자리를 지나 WIN · 삼킨 반사판(튕기지 못하고 지나침). ReplayRunner OBJ 줄로 엔진 = 시뮬.
- **검증:** checks PASS · `t161a.py eq` fails 0 · OBJ 엔진 = 시뮬 · 리플레이 1~149 + objects true · 스크린샷(둘의 그림·거대 링).

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: [붕괴 블랙홀 곁 — 붕괴 마그네타·초가속 반사판](../screenshots/T161b-hyper-before.png) · [둘 다 삼켜진 뒤](../screenshots/T161b-hyper-swallowed.png) (테스트 씬 `T161b_Swallow`). 테두리·헤일로 없음, `<filter>` 없음, 게임 로그 에러 0.
- **마그네타 링 색:** 첫 화면에서 SVG는 검은 몸 + 주황인데 SGR 작은 링·자기장 화살이 강화판 자홍 그대로라 150 테마("위험 범위선도 주황")와 어긋남 → 대안 A 자홍 유지(강화판과 같은 링이라 "한 단계 더"가 안 보임) / **B 링·화살 주황(적용)** — SGR 링·거대 링 바깥 겹 = 짙은 주황 `C_SGR_C`, 거대 링 심·예고 = `COLLAPSE_ACC`, 자기장 화살 = `COLLAPSE_ACC`. 붕괴 블랙홀 주황 점선과 같은 색이라 겹치면 헷갈릴 수 있음 — 150 배치에서 마그네타를 영향권 점선과 떼어 놓을 것(T162).
- **반사판 그림:** 금색 가속판과 검은 판 + 주황 테두리가 한눈에 다름. 겹화살 셋이 "더 셈"을 보여 줌. 무효면 원본 반사판 색(기존 `_tint`)·길이 120으로 줄어듦(그림 scale도 같이).
- **삼킴 기준(반사판):** 대안 A 판 끝점 중 하나가 지평선 안 / **B 판 가운데 거리 − 반길이 ≤ 지평선(적용)** — 행성과 같은 "몸 반지름" 식이라 엔진·시뮬 한 줄, 판 방향과 무관(수평 판이 끝만 닿아도 삼킴 — 둥근 근사).
- **예고 길이:** 아이디어 문서 "45f → 30f"는 실제 강화판 예고(90f)와 다름 → 비율(×2/3)을 따라 60f.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** `BodyClass` `REFLECTOR_HYPER`·`REFLECTOR_HYPER_LEN`·`FLARE_HYPER_*` · `Reflector.eff_length()`(endpoints·섬광이 씀) · `ReflectorBoost.hyper`(배율·길이·그림·`collapse_prey`·`collapse_body`) · `AbilityPlanet.hyper`(`flare_every/step/warn_f`, 주황 그림) · `StageBase.COLLAPSE_PREY_GROUP`(`_apply_collapse`가 함께 돎) · 프리팹 `Reflector_Hyper`·`Planet_MagnetarCollapse` · SVG 둘 + GIMMICKS PNG · `sim44`(RFf 8칸·MGRf 9칸·ABf 15칸, 삼킴, magnetar assert 풂) · `t161b.py` · 테스트 씬 `T161b_Reflector`·`T161b_Swallow` · ReplayRunner OBJ 14줄(마그네타 넷은 `T145b_Flare` + props hyper).
- **엔진 = 시뮬(OBJ 14줄):** hyper_bounce WIN 161 · boost 비교 167 · 무효 183 · 판 끝 161 / 무효면 MAP_OUT 302 · cmag_l0 WIN 150(강화판은 FLARE 25) · cmag_flare FLARE 310(강화판 WIN) · 보호막·무효 WIN 350 · swallow_flare FLARE 317 · swallow_bounce MAP_OUT 571 swf 331 · swallow_pass WIN 807 · no_hole MAP_OUT 872 · no_refl WIN 511. 첫 실행에서 `hyper_edge_off`만 1f 달랐음 — 자유 비행이 맵 밖 경계에 303.0f 딱 맞는 float 동점(엔진 float32) → 출발 x 103으로 옮겨 해결(로직 차이 아님).
- **sim44 = sim42:** `t161a.py eq 0 6` 71,622 run fails 0.
- **회귀:** 리플레이 1~149 네 구간 모두 all_win·objects_ok true(objects 단독 실행도 true). checks PASS.
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(테스트 씬 OBJ) · 회귀 ✓
- **알려진 한계:** ① 붕괴와 함께 쓰는 능력 행성은 마그네타만(sim44 assert) — 조석 거성(태양 줄)·혜성·웜홀은 T161c가 삼킴 줄을 더함. ② 반사판 삼킴은 둥근 근사(판 방향 무시). ③ 출발 전 삼킴은 시뮬 `sw_f`가 출발 frame(T161a 한계 ③ 그대로) — 결과는 같음. ④ 거대 링 바깥 겹·SGR 링이 붕괴 블랙홀 영향권 점선과 같은 주황 계열(리뷰 절).

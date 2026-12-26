# T161e. 빨려 드는 혜성 (150 초강화판) 🔍

> PLAN T161 줄 + 아이디어 문서 9절(추천 🅰 "혜성 → 빨려 드는 혜성") + 설계 `docs/superpowers/specs/2026-12-25-stage150-collapse-design.md` 끝 절(그림)이 원본 요구사항이다.
> T161e는 처음에 혜성·조석 거성 둘이었으나 둘 다 움직임·판정 모양이 새로 필요해 한 바퀴에 엔진 = 시뮬까지 못 닫는다(T161c와 같은 까닭) → **T161e = 빨려 드는 혜성**, **T161i = 조석 거성**(T161f 앞에 함). 150줄 이내.

## 설계 (구현 전에 작성)
- **규칙(`Comet` + export `hyper`, `hole_path`):** 혜성 머리가 붕괴 블랙홀 중심 C로 **휘어 드는 나선**을 돈다. 씬 위치 P0 = 출발점, r0 = |P0 − C|, θ0 = P0 방향.
  s = posmod(t + drift_phase, drift_period), u = s / drift_period → r = r0·(1 − u), θ = θ0 − spin·ln(1 − u). 자리 = C + r·(cosθ, sinθ).
  속도 ∝ −r̂ + spin·θ̂(반지름·접선 속력이 둘 다 일정 = r0/주기, 가까울수록 빨리 감김) → 꼬리 = 그 반대 방향.
- **꼬리 ×1.5:** `BodyClass.COMET_HYPER_TAIL` 1.5 → 길이 210(반폭 10 그대로). 능력 무효 = 꼬리 없음(원본 혜성 무효와 같음), 나선 움직임은 그대로(길이 아니라 기믹의 몸이 가는 길).
- **삼킴 = 흐름이 짧아짐:** 매 프레임 `r − 14(몸) ≤ 지평선`이면 그 주기의 남은 동안 **삼켜짐**(보이지 않음, 몸은 C에 둠 — 지평선 안이라 닿을 수 없음, 꼬리 판정 없음). 주기가 돌아오면 P0에서 새 혜성. r은 주기 안에서 줄고 지평선은 자라기만 하므로 상태 없이 매 프레임 식 하나로 같음 → 블랙홀이 클수록 흐름(보이는 나선)이 짧아짐.
  StageBase `_apply_collapse`가 `update_state` 뒤 `comet` 그룹의 `collapse_update(h)`를 부름(sim_tick은 그 전이라 이번 프레임 지평선을 못 봄). 영구 삼킴(`_swallow`)은 쓰지 않음.
- **블랙홀이 없으면:** `hole_path`가 비면 원본 혜성(직선 표류)과 같음.
- **그림:** 머리 `space/comet_collapse.svg`(검은 핵 + 주황 ACC (255,165,80) 테두리, comet.svg와 같은 크기, `<filter>` 없음). 꼬리 띠 색 = 흰 주황 → 주황 → 짙은 적갈(청록 대신), 코마 주황. 무효 = 꼬리 없음.
- **시뮬 sim44:** comet 항목 `hyper=True`(+ `period`·`phase`·`spin`, lay['collapse'] 필수) → astp·CTP를 나선으로 미리 계산. astp 3칸(2 = r − 14, 나머지 1e18), CTP 6칸(4 = r − 14, 5 = 꼬리 길이). 몸·꼬리 검사에서 `has_col and 값 ≤ ch`면 없음. 새 키가 없으면 sim42와 비트까지 같음(`t161a.py eq`).
- **테스트 씬 `T161e_Comet`:** 붕괴 블랙홀 (800,480)(세기 1 = 중력 거의 없음, 지평선 24 → 300 / 30초) + 빨려 드는 혜성 하나(P0 (800,−150), 주기 8초, spin 0.3). 직선 출발 (100,150) → Goal (1050,150)을 나선이 건넘 — 출발 박자에 따라 몸(HAZARD)·꼬리(COMET)·틈(WIN), 무효 = 꼬리 없어 통과, 지평선이 커지면 머리가 먼저 삼켜져 꼬리가 길에 못 닿음 = WIN, 지평선이 안 자라면(body1 24) 같은 출발이 COMET, 블랙홀 없음 = 출발점에 멈춘 혜성(화면 밖). OBJ 줄 = `t161e.py obj`.
- **검증:** checks PASS · `t161a.py eq` fails 0 · OBJ 엔진 = 시뮬 · 리플레이 1~149 + objects true · 스크린샷(나선 흐름·삼킴).

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: [흐름 셋이 휘어 듦(spin 1.0)](../screenshots/T161e-infalling-comet.png) · [블랙홀이 자란 뒤 — 흐름이 짧아짐](../screenshots/T161e-infalling-comet-short.png) (테스트 씬 + 위상 8/3·16/3초 혜성 둘, 별도 창 `_tmp/t161e_shot.gd`, HUD 뺌). 테두리·헤일로 없음, `<filter>` 없음, 게임 로그 에러 0.
- **감김(spin):** 대안 A 0.3(테스트 씬 값 — 거의 곧게 떨어져 "나선"이 안 읽힘) / **B 1.0(적용, 프리팹 기본값)** — 흐름 둘 이상이 보이면 휜 줄이 그림에서 읽힘. 한 번에 한 혜성만 보이는 배치는 휨이 약하게 보이므로 T162는 흐름(위상 나눈 혜성 2~3)으로 놓을 것.
- **머리 그림:** 원본 혜성 실루엣 그대로 검은 핵 + 주황 테 — 150 테마와 같고 붉은 위험 점선 링(소행성 공통)이 그대로라 "닿으면 죽음"도 그대로 읽힘.
- **다시 나옴:** 주기가 돌면 출발점에 새 혜성이 갑자기 나타남 → 출발점은 화면 밖에 둘 것(소행성 표류 주기와 같은 약속, T162).

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** `BodyClass` `COMET_HYPER_TAIL`·`COMET_HYPER_BODY` · `Comet.hyper`·`hole_path`·`spin`(나선 sim_tick·`tail_len()`·`collapse_update()`·주황 꼬리) · `StageBase._apply_collapse`가 `comet` 그룹 `collapse_update(h)` · 프리팹 `Obstacle_CometCollapse` · SVG `space/comet_collapse.svg` + GIMMICKS PNG · `sim44`(`comet_hyper`, astp 3칸·CTP 6칸) · `t161e.py` · 테스트 씬 `tests/objects/T161e_Comet` · ReplayRunner OBJ 13줄.
- **엔진 = 시뮬(OBJ 13줄):** 꼬리·틈·무효·삼킴 경계(1036 COMET / 1037 WIN)·안 자람·블랙홀 없음 11줄은 프레임까지 같음. **몸(HAZARD) 두 줄만 엔진이 시뮬보다 1f 이름**(body 222 vs 223, 머리/꼬리 경계 L 10/11 vs 시뮬 11/12) — 시뮬 몸 판정은 우주선을 원(HULL_R)으로 근사(소행성 공통), 위에서 떨어지는 머리가 실제 선체 모양에 먼저 닿음. 로직 차이 아님 → OBJ 기대값은 엔진 값.
- **sim44 = sim42:** `t161a.py eq 0 6` 71,622 run fails 0.
- **회귀:** 리플레이 1~149 네 구간(`rrseg.sh` 1~60·61~105·106~125·126~149) 모두 all_win·objects_ok true(OBJ 전부 포함). checks PASS.
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(테스트 씬 OBJ) · 회귀 ✓
- **알려진 한계:** ① 몸 판정 ±1f(시뮬 원 근사, 위). ② 나선은 정해진 길(중력으로 움직이지 않음) — 블랙홀이 커져도 길은 같고 짧아지기만 함. ③ 블랙홀 없는 hyper 혜성은 원본 직선 표류(프리팹 drift_velocity 0이면 멈춤).

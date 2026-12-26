# T161a. 붕괴 블랙홀 (150 중심 초강화판) 🔍

> PLAN T161 줄 + 설계 `docs/superpowers/specs/2026-12-25-stage150-collapse-design.md` "중심 초강화판"·"루프에게 맡긴 판단"·끝 절(그림)이 원본 요구사항이다.
> T161은 일이 커서 나눈다: **T161a = 붕괴 블랙홀 + sim44 커널**, T161b = 초강화판 다섯(붕괴 웜홀·빨려 드는 혜성·조석 거성·초가속 반사판·붕괴 마그네타) + 초강화 테서랙트 칠 + 그 기믹들의 삼킴. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 판 시작(frame 0)부터 커지는 블랙홀. 지평선·영향권·세기가 함께 커지고, 지평선에 닿은 중력 천체는 사라지며(중력·충돌 꺼짐), 제한 시간 안에 피날레에 못 들어가면 `COLLAPSE` 실패. 피날레 진입 뒤 성장은 **진입 프레임 기준**(출발 ±6f에도 같은 느려짐). Goal에 다가가면 화면이 하얗게 번짐(실패하면 되돌림).
- **성장 식(한 곳: `BodyClass.COLLAPSE` 표, 시뮬 sim44 상단과 같아야 함):** 나이 `u` → `k = u / limit_f`. 지평선 `h = body0 + (body1 − body0)·k`, 영향권·세기도 같은 k로 선형. min_dist 40.
  - 피날레 전: `u = frame`, k ≤ 1(준비 단계에도 자람 — 모든 움직이는 것 frame 0부터, PLAN 게임 규칙).
  - 피날레 진입 다음 프레임부터: `u = finale_u + (frame − 진입 frame)`, k ≤ `grow_max`. `finale_u`는 스테이지 export(설계한 진입 나이) → 진입이 몇 프레임 달라도 뒤 구간은 같다.
  - 시작안: body 24 → 150, 영향권 390 → 1100, 세기 2,700만(초대질량) → 9,000만, limit 60초, grow_max 1.6. 수치는 export(스테이지가 바꿈), T162가 시뮬로 정함.
- **판정(엔진 = 시뮬 순서):** 프레임마다 sim_tick 뒤 `StageBase._apply_collapse()`가 상태를 정하고 삼킴을 처리(출발 전에도). 중력 합산에서 붕괴 블랙홀은 Gravity 그룹 그대로(씬에서 첫 중력 자식 — 시뮬도 첫 항). `_apply_hazards` 끝: 우주선 중심 거리 < h → `BLACK_HOLE`, 그 밖에 피날레 전 `frame ≥ limit_f` → `COLLAPSE`(새 사유, 번역 키 `FAIL_COLLAPSE`, 보호막 못 막음).
- **삼킴(T161a 범위):** `collapse_body()`가 있는 중력 천체(행성·위성·블랙홀·초대질량)만 — 중심 거리 − 몸체 ≤ h면 그 프레임부터 모든 그룹에서 빠지고 Area 꺼짐. 그림은 20f 동안 블랙홀 쪽으로 끌려가며 작아짐(sim 프레임 기준). Goal·피날레 길·테서랙트 방은 삼키지 않음. 나머지 기믹 삼킴은 T161b가 초강화판마다 더한다.
- **능력 무효:** 붕괴 블랙홀은 아이템 대상이 아님(판의 시계 — 무효로 멈추면 제한 시간이 사라짐). 리뷰 절 참고.
- **그림(목업 A):** 검은 몸 + 강착원반 주황 ACC (255,165,80) 테두리·소용돌이 선 SVG(`space/blackhole_collapse.svg`, 몸 반지름 100으로 그림, scale = h/100). 영향권은 주황 점선(GravityViz 반경 갱신). **남은 시간 = 크기:** 다 자란 지평선(body1) 자리에 옅은 주황 점선 원.
- **흰 번짐:** `WhiteoutLayer`(CanvasLayer + 흰 ColorRect, 그림만). 피날레 중 Goal 거리 d로 α = 1 − (d − GR)/(whiteout_dist − GR) 를 0~1로. 실패하면 `_process`에서 0으로 되돌림(그림만). TC가 이걸 받아 크레딧으로 넘김.
- **시뮬 sim44** = sim42 커널 + `lay['collapse'] = dict(p, body0, body1, r0, r1, s0, s1, limit, fin_u, kmax)`: 중력 첫 항, BB 줄 삼킴 마스크(중력·몸 충돌 끔), 검사 끝 지평선(5) · 시간 초과(21 COLLAPSE). 출력 `sw_f`(첫 삼킴 frame). 없으면 sim42와 비트까지 같음(`t161a.py eq`). 삼킴 대상 아닌 기믹이 함께 있으면 assert(T161b가 품).
- **테스트:** `T161a_Collapse.tscn`(행성 M 둘 — 하나는 삼켜짐) OBJ 줄 = `t161a.py obj`: 출발 직후 밀어 Goal(WIN) · 늦게 출발해 시간 초과(COLLAPSE) · 블랙홀 쪽으로 떨어짐(BLACK_HOLE) · 삼켜진 행성 자리를 지나는 길(삼킴 없으면 충돌).
- **검증:** checks PASS · eq fails 0 · OBJ 엔진 = 시뮬 · 리플레이 1~149 + objects true · 스크린샷(작을 때·다 자랄 때·삼키는 중).

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: [작을 때 — 행성 M·영향권·다 자랄 자리 점선](../screenshots/T161a-collapse-early.png) · [다 자람 — 행성 삼켜짐](../screenshots/T161a-collapse-full.png) (진열 씬 `_tmp/show_collapse.tscn` = 테스트 씬 + 제한 40초, 커밋 안 함). 테두리·헤일로 없음, `<filter>` 없음, 게임 로그 에러 0.
- **남은 시간 보이기:** 대안 A 숫자/막대 HUD → 설계 문서가 "숫자 대신 크기"로 정함 / **B 다 자랄 지평선 자리에 옅은 짧은 점선 원(적용)**. 영향권 점선(밝고 긴 점선)과 같은 주황이라 겹쳐 보일 수 있어 투명도 0.45·두께 2로 낮춤. 150 실제 맵에서 헷갈리면 T162가 색을 흰빛으로 바꿀 것.
- **능력 무효:** 대안 A 초대질량 수준으로 내림(자람 멈춤) → 제한 시간이 통째로 사라져 판이 무너짐 / B 원본(블랙홀) 수준 → 같은 문제 / **C 아이템 대상 아님(적용)** — 150의 시계라서. 설계 문서 "능력 끄기 = 원본 모습"은 다른 초강화판(T161b)에 그대로 적용.
- **피날레 뒤 성장:** 대안 A 진입 순간 크기에서 이어 자람 → 진입이 늦으면 뒤 구간이 달라져 출발 ±6f에 느려짐이 다름 / **B 진입 다음 프레임부터 나이 = `finale_u` + 진입 뒤 프레임(적용)** — 설계 문서 "진입 순간 기준". 진입 때 크기가 한 번 살짝 튈 수 있음(진입 나이 ≠ `finale_u`일 때) — T162가 `finale_u`를 해법 진입 나이에 맞춘다.
- **삼킴 기준:** 중심 거리 − 몸체 ≤ 지평선(닿는 순간). 그림은 20f 동안 블랙홀 쪽 60%까지 끌려가며 작아짐(판정은 닿은 프레임에 바로 꺼짐).

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** `CollapseHole.gd/.tscn`(아이템 대상 아님, 그룹 `gravity_source`·`collapse`), `BodyClass.COLLAPSE` 표·`COLLAPSE_SWALLOW_F`·`COLLAPSE_ACC`, `StageBase._apply_collapse`·`_swallow`·`_apply_hazards` 끝 두 판정, `collapse_body()`(PlanetGravity·NaturalSatellite·BlackHole), `scenes/ui/Whiteout.gd`, `GameState` `COLLAPSE → FAIL_COLLAPSE`(13언어 + 글꼴 서브셋), SVG + GIMMICKS PNG, `sim44.py`·`t161a.py`, 테스트 씬 `T161a_Collapse`, ReplayRunner OBJ 5줄 + `swf` 칸.
- **엔진 = 시뮬(OBJ 5줄, 처음 한 번에 같음):** `collapse_planet` PLANET_COLLISION 89 · `collapse_swallowed` WIN 442 swf 362 · `collapse_timeout` COLLAPSE 600 swf 362 · `collapse_horizon` BLACK_HOLE 503 · `collapse_no_planet` WIN 211. 프레임 규약: 지평선·COLLAPSE = fr − 1(DISK와 같음).
- **sim44 = sim42:** `t161a.py eq 0 6` 71,622 run fails 0.
- **회귀:** 리플레이 1~149 네 구간 모두 all_win·objects_ok true. checks PASS(191).
- **튜닝 값:** 테스트 씬 = 영향권 200 → 520, 세기 100만 → 300만, 제한 10초(기본 표보다 약하게 — 기본 2,700만이면 1152×648에서 바로 빨려 듦). 150 수치는 T162.
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(테스트 씬 OBJ) · 회귀 ✓
- **알려진 한계:** ① 피날레 진입 기준 성장·흰 번짐은 OBJ로 재지 않음(테스트 씬에 피날레 없음) — T162가 150 리플레이 + 엔진 화면으로 처음 잰다. ② 테서랙트 층이 바뀌면 frame이 0으로 돌아가 블랙홀도 다시 작아짐 — 150 설계(층마다 이어 자람?)는 T162가 정함(필요하면 나이 오프셋 export). ③ 출발 전에 삼킨 천체는 시뮬이 출발 frame에 삼킴으로 셈(결과 같음, `swf`만 다름). ④ 능력 행성·태양·포대 등은 아직 안 삼킴(시뮬 능력 행성 assert) — T161b. ⑤ 지평선·COLLAPSE와 맵 밖·Goal이 같은 프레임이면 엔진·시뮬 판정 순서가 다를 수 있음(테스트에선 안 겹침).

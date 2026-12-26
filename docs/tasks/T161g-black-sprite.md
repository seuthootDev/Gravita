# T161g. 검은 요정 (150 초강화판) 🔍

> PLAN T161 줄 + 설계 문서 `docs/superpowers/specs/2026-12-25-stage150-collapse-design.md` "검은 요정 추가" 절 + INBOX 2026-12-27 01:00·01:30 이 원본 요구사항이다. 150줄 이내.

## 설계 (구현 전에 작성)
- **규칙(`AbilityPlanet` SPRITE + strong + `hyper`):** 거대 요정(T145b) 위에 한 겹 더. 부채꼴 반각은 거대 요정 그대로(60°), 영역 반경도 그대로(몸 + 30 ~ 영향권).
  **급유 = SPRITE_FUEL × BLACK_SPRITE_FUEL 4**(0.25 → 1.0 초/초), **열 = HEAT_RATE × SPRITE_HEAT × BLACK_SPRITE_HEAT 5**(거대 요정 × 2 → × 5 = 2.4/s, 0에서 HEAT까지 약 25f). 스치면 연료를 크게 받지만 반 초 머물면 HEAT = "사실상 피할 장애물".
- **겹침:** 원본과 같은 "센 값 하나"(열·급유 각각 max). StageBase `_apply_abilities`가 `p.sprite_fuel()` max를 써서 원본은 `SPRITE_FUEL * DT` 그대로(비트 같음).
- **능력 무효:** 거대 요정과 같음(강화판 무효 = 능력 꺼짐, `f_strong()` false → 영역 없음·그림 없음).
- **블랙홀 없음:** 동작 같음(hyper는 수치·칠. 블랙홀과 엮이는 것은 삼킴뿐).
- **삼킴:** 행성이라 Gravity 그룹 `collapse_body()` = 몸체(T161a 틀 그대로) — 삼키면 planets 그룹에서 빠져 부채꼴이 꺼짐.
- **그림:** 몸 `planets/sprite_black.svg`(sprite_giant 실루엣을 검은 몸 + 주황 ACC 테, 번개 가닥 = 검은 선 + 주황 외곽선, `<filter>` 없음). 부채꼴 = 검은 반투명 면 + 주황 경계선, 번개 가닥(코드) = 주황 굵은 선 위에 검은 가는 선(INBOX 01:20 "검은 번개 + 주황 외곽선"), 헤일로 호 주황.
- **이름:** 번역 키 `TESS_LBL_SPRITE_BLACK` 13언어(테서랙트 방 이름표가 쓰는 키 줄, 거대 요정 `TESS_LBL_SPRITE_GIANT` 옆). 글꼴 다시 자름.
- **시뮬 sim44:** planets `hyper=True`(ab sprite + strong) → `_fx` 열 배율 BLACK_SPRITE_HEAT, ABf 15 → 16칸(15 = 프레임당 급유, 0 = 원본 `k_spr_fuel`). 커널: 요정 영역 안이면 sfm = max, 급유 = sfm 있으면 sfm 아니면 k_spr_fuel. `run` 머리 assert "능력 행성 삼킴은 마그네타만"을 마그네타·요정으로 풂(엔진도 같은 그룹 규칙). 새 키가 없으면 sim42와 비트까지 같음(`t161a.py eq`).
- **테스트 씬 `T161g_BlackSprite`:** T145b_SpriteGiant 배치(행성 (576,220) cls 1 부채꼴 아래, 출발 (110,400) v (100,0), 연료 0.4, 해법 추진 SOL) + 붕괴 블랙홀 (576,1100)(맵 밖, 영향권이 맵에 안 닿음). OBJ 줄 = `t161g.py obj`(급유 → 더 이른 HEAT · 머묾 · 무효 · 블랙홀 없음 · 스침 = 연료를 받고 WIN · 삼킴).
- **검증:** checks PASS · `t161a.py eq` fails 0 · OBJ 엔진 = 시뮬 · 리플레이 objects true · 스크린샷(원본 거대 요정과 나란히).

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: [검은 요정(왼쪽) + 원본 거대 요정(오른쪽)](../screenshots/T161g-black-sprite.png) (별도 창 `_tmp/t161g_shot.gd`, HUD 뺌, frame 140) + 에디터 실행(HUD 포함) 확인. 테두리·헤일로 없음, `<filter>` 없음, 게임 로그 에러 0.
- **수치:** 대안 A 열 × 3(거대 × 2와 차이가 작아 "피할 장애물"이 안 읽힘, 머묾 ≈ 40f) / **B 열 × 5 · 급유 × 4(적용)** — 머묾 24f(거대 62f)에 HEAT, 해법 길(SOL)에서 연료가 탱크 가득(거대 0.263 → 0.4)까지 찬 뒤 149f에 HEAT(거대 187f) = "주지만 죽인다" / 대안 C 열 × 8(스쳐도 죽어 급유가 의미 없음).
- **반각:** 거대 요정 60° 그대로(적용) — 넓히면 웜홀 출구 실패길(T162)을 놓을 자리가 좁아짐. 대안 = 75°.
- **번개 그림:** 대안 A 검은 선만(검은 바탕에 안 보임) / **B 주황 5px 외곽선 + 검은 2.5px 심(적용, 사람 01:20 지시)** — 검은 부채꼴 면(0.42) 위에서도 가닥 하나하나가 읽힘. 바깥 경계 주황 2.5px 한 겹(거대 요정의 금빛 겹 자리).
- **T162에게:** 검은 요정 부채꼴은 붕괴 웜홀 실패 출구 바로 앞에 두면 25f 안에 HEAT. 스치기(10f 안팎)는 연료 ≈ 0.17초를 줌 — 정석 루트는 지나지 않음(설계 문서).

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** `BodyClass` `BLACK_SPRITE_FUEL`·`BLACK_SPRITE_HEAT` · `AbilityPlanet`(`sprite_heat` hyper 가지·`sprite_fuel`·`black_sprite`, `_draw_sprite` 검은 가지) · `StageBase._apply_abilities` 요정 급유 센 값 하나(`spark_fuel`) · 프리팹 `Planet_SpriteBlack` · SVG `planets/sprite_black.svg` + GIMMICKS PNG `gimmicks/sprite_black.png` · 번역 키 `TESS_LBL_SPRITE_BLACK` 13언어 + 글꼴 다시 자름 · `sim44`(ABf 16칸·급유 sfm·요정 삼킴 assert 풂) · `t161g.py` · 테스트 씬 `tests/objects/T161g_BlackSprite` · ReplayRunner OBJ 5줄.
- **엔진 = 시뮬(OBJ 5줄):** 급유 HEAT 149(거대 187) · 머묾 HEAT 24(거대 62) · 무효 MAP_OUT 524 · 블랙홀 없음 HEAT 149 · 삼킴(swf 0) MAP_OUT 327 — 모두 첫 시도에 프레임까지 같음.
- **sim44 = sim42:** `t161a.py eq 0 6` 71,622 run fails 0.
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(테스트 씬 OBJ) · 회귀 ✓(eq + 리플레이 1~75 · 76~145 · 146~149 + objects 모두 true)
- **알려진 한계:** ① 테스트 씬 제목 "다섯"의 "섯"이 에디터 실행에서 두부(□)로 보였음(글꼴 다시 자름·reimport 뒤에도, 원인 못 찾음 — `subset.py`는 tscn을 모으고 C17 PASS) → 제목을 이미 있는 글자 "×4·×5"로 바꿈. 새 한글이 화면에 나오는 칸은 실행 화면으로 꼭 확인. ② 검은 요정 이름표는 키만 있음(테서랙트 방 이름표로 쓰일 때 T161d/T162가 붙임).

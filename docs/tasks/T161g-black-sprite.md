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

## 구현 결과 (마감 시 작성)

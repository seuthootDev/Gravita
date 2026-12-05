# T30. 능력 행성: 얼음·화염 + 특수 효과 + 열 게이지 🔍

> PLAN.md T30 + 설계 `docs/superpowers/specs/2026-12-04-units-2-3-design.md` "단원 3" 표가 원본 요구사항이다.

## 설계 (구현 전에 작성)
- **목표:** 얼음 행성(서리 영역 드래그)·화염 행성(열 영역 누적·냉각, 100% → `HEAT` 실패 + 폭발 연출) 프리팹, 능력 수치 한 표, 열 게이지 HUD(화염 행성 스테이지만), 특수 효과(보이기만), 시뮬 `sim12` = 엔진 프레임 일치, 테스트 씬 리플레이(얼음 감속·화염 폭발·빨리 통과 생존·능력 끄면 결과가 바뀜). 1~15 리플레이 그대로.
- **변경할 파일:**
  - `scenes/core/BodyClass.gd` — 능력 표: `FROST_MARGIN`·`ICE_DRAG`, `HEAT_MARGIN`·`HEAT_RATE`·`HEAT_COOL`. 영역 반경 = 등급 몸체 반경 + 여유(등급이 크면 영역도 크다).
  - `scenes/objects/planets/AbilityPlanet.gd` — `PlanetGravity.gd`를 상속(중력·충돌·등급 그대로). export `ability`(ICE/FIRE), 변수 `ability_on`(T36 능력 무효 아이템이 끈다). 그룹 `ability_planet`. `in_zone(pos)`. 특수 효과를 `_draw`로(서리 링 + 얼음 결정 / 일렁이는 열기 링 + 불씨), `sim_tick(t)`에서만 움직인다(규칙 6).
  - `Planet_Frost.tscn`·`Planet_Blaze.tscn` + 새 SVG `planets/frost.svg`·`planets/blaze.svg`(R_svg 112, 기존 ice·volcanic과 다른 그림) → 에셋 선택 대기.
  - `scenes/stages/StageBase.gd` — `ship_contact` 다음에 `_apply_abilities()`: 서리 영역 안(얼음 행성 하나라도)이면 `velocity *= 1 − ICE_DRAG·DT`(프레임당 한 번), 열 영역 안이면 `heat += HEAT_RATE·DT` 밖이면 `−HEAT_COOL·DT`(0~1). `heat >= 1` → 우주선 폭발 + `game_over("HEAT")`. 열은 스테이지에 하나(여러 화염 행성이 한 게이지를 공유).
  - `Ship_Player.gd` — `show_ability(frost, heat)`(선체 색: 서리 = 하늘빛 흰색, 열 = 붉게), `explode()`(선체 숨김 + 폭발 그림, 결과 뒤 연출이라 Tween).
  - `GameState.FAIL_TEXT` + ARCHITECTURE 표 — `HEAT` "과열로 폭발했습니다".
  - `scenes/ui/HUD.gd` — 화염 행성이 있으면 연료·정보 줄 아래 "열" 게이지 줄.
  - `tools/stage_sim/sim12.py` (= sim11 + 능력), `t30.py`(테스트 씬 배치를 시뮬로 돌려 프레임 출력).
  - `scenes/tests/objects/T30_Ice.tscn`·`T30_Fire.tscn` + `ReplayRunner.OBJECT_TESTS`(테스트별 `thrust`, `ability_off` 키 추가).
- **접근 방법:**
  - 드래그·열은 Area2D가 아니라 StageBase 루프 안 거리 판정(T23 `ship_contact`와 같은 이유: 시그널 지연 없이 시뮬과 같은 식). 순서: 중력 → `sim_step` → `ship_contact` → 능력(드래그는 다음 프레임 이동부터 영향) → 맵 밖.
  - `HEAT`는 `frame++` 전 판정 → 엔진 frames = 시뮬 fr − 1(MAP_OUT과 같음). 같은 프레임이면 HEAT가 맵 밖보다 먼저.
  - 영역은 우주선 **중심** 기준(Reach·선체 아님): 링이 그려진 곳 = 판정이 바뀌는 곳.
  - 특수 효과는 판정에 영향이 없고 `ability_on=false`면 그리지 않는다.
- **검증 방법:** checks.sh PASS. `t30.py` 결과·프레임 = ReplayRunner `OBJ` 줄. `objects_ok=true`, 1~15 `all_win=true` 등 DONE 줄 전부 true. 스크린샷: 얼음 영역 통과(선체 서리), 화염 영역(열 게이지·붉은 선체), 폭발 + 실패 패널.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: `docs/screenshots/T30-ice.png`(서리 영역 안, 선체 서리), `T30-abilities.png`(대표: 열 84%, 붉은 선체, 게이지), `T30-heat-burst.png`(HUD 숨기고 폭발), `T30-heat-fail.png`(실패 패널) + AssetPreview(새 SVG 2종).
- 열기 링: sin 일렁임 polyline(진폭 2.5 의도)이 화면에서 ±15px 덩어리 모양으로 보였다 → **둥근 링(밝기 맥동) + 안쪽에서 도는 짧은 호 12개** → 링이 곧 판정 경계라 둥글어야 "여기부터 뜨겁다"가 읽힌다. 재촬영에서 둥글게 확인.
- 영역 표시: 링만 / 링 + 옅은 원판(α 0.07) → **링 + 원판** → 중력 점선 링(더 큼)과 겹쳐도 "안쪽 면적"이 영역임이 보인다. 얼음 = 하늘빛 실선 2겹 + 결정, 화염 = 주황 링 + 불씨 → 중력 링(파랑 점선)과 색·선 모양이 다르다.
- 새 그림: frost = 눈송이 마크 + 결정 면(일반 ice의 금 간 얼음과 구별). blaze는 처음에 붉은 띠라 AssetPreview에서 gas 행성(주황 띠)과 닮아 보였다 → **띠를 밝은 노랑-흰색(빛나는 플라스마)으로** → 재촬영에서 "타는 별"로 읽힌다. 실루엣은 R 112 원 그대로(충돌 = 그림).
- 우주선 상태: 서리 = 선체 하늘빛으로 밝게(modulate ×(0.8,1.1,1.35)), 열 = 열에 비례해 붉게(최대 85%). 열 게이지는 70% 이상이면 위험색 → 화면 두 곳(선체·HUD)에서 같은 신호.
- 폭발은 실패 패널에 가려질 수 있다(패널이 바로 뜸). 패널 지연은 다른 실패와 흐름이 달라져 하지 않았다 → 패널 문구 "과열로 폭발했습니다"가 원인을 말한다.
- 열 게이지 자리: 정보 줄 아래 4번째 줄(y≈100~118) → HUD 금지 영역이 화염 스테이지에서는 y<130으로 늘어난다(ARCHITECTURE에 적음).

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** `AbilityPlanet.gd`(PlanetGravity 상속, `ability` ICE/FIRE, `ability_on`, `in_zone`, 특수 효과 `_draw`), 프리팹 `Planet_Frost`·`Planet_Blaze`, SVG `planets/frost.svg`·`blaze.svg`, `BodyClass` 능력 표, `StageBase._apply_abilities`·`heat`·`has_heat_planet`, `Ship_Player.show_ability`·`explode` + `HeatBurst.gd`, `HEAT` 문구, HUD 열 게이지, 시뮬 `sim12.py`·`t30.py`·`t30s.py`(테스트 배치 탐색), 테스트 씬 `T30_Ice`·`T30_Fire`, `ReplayRunner.OBJECT_TESTS` 5줄(테스트별 `thrust`·`ability_off` 키 추가).
- **튜닝 값·수치:** 서리 영역 = 몸체 + 60(S 100·M 110·L 122), 드래그 0.6/s(초당 약 45% 감속). 열 영역 = 몸체 + 80(S 120·M 130·L 142), 쌓임 0.6/s(계속 안이면 1.67초에 폭발), 식음 0.3/s. 영역 안에서 근점 속도로 스쳐 지나가는 데 0.3~0.7초 → 한 번 통과는 열 20~45%, 궤도를 돌면 터진다.
- **엔진 = 시뮬 (ReplayRunner OBJ, 두 번 같음, 궤적은 소수 4자리까지 같음):**
  - 얼음 Small (576,380), 출발 (110,270)·(210,0): 방치 → 서리 113프레임 → PLANET 235(시뮬 fr 234, 몸 충돌 = fr + 1) / 능력 끔 → WIN 209.
  - 화염 Medium 같은 자리, 출발 (250,0): 방치 → 궤도 → HEAT 187(시뮬 fr 188, frame++ 전 판정 = fr − 1) / 능력 끔 → 궤도에 머물러 TIMEOUT 7200 / 추진 [0,90] 빨리 통과 → 최대 열 44%로 WIN 121.
- **스크린샷:** `docs/screenshots/T30-abilities.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(1~15 그대로 + objects_ok) · 회귀 ✓(ReplayRunner. FlowRunner는 흐름 변경이 없어 돌리지 않음 — 1~15 씬에는 능력 행성이 없어 HUD·StageBase 새 경로가 안 탄다)
- **알려진 한계·BACKLOG:** 폭발이 실패 패널에 가려질 수 있다. 얼음 결정·불씨는 `_draw`라 매 물리 프레임 다시 그린다(행성 2~3개면 문제없음). T36 능력 무효 아이템은 `ability_on=false`만 넣으면 효과·판정이 함께 꺼진다.

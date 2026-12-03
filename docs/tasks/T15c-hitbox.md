# T15c. 관대한 충돌 판정 (보기에 안 닿았으면 살린다)

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** 위험 판정(행성·위성·블랙홀 코어·장애물)은 그림이 확실히 겹칠 때만 난다. Goal·별·웜홀 판정은 줄이지 않는다. 해법은 다시 찾지 않는다.
- **문제:** 우주선 충돌 원(반경 18)이 Goal·별·웜홀 판정에도 쓰인다. 그대로 줄이면 유리한 판정까지 줄어든다.
- **접근 방법 — 우주선 판정을 둘로 나눈다:**
  - `BodyCollision`(CharacterBody2D 모양, 층 1) = **선체(Hull)**. 반경 18 → `BodyClass.SHIP_HULL_RADIUS`(10). 위험물(마스크 1)만 이것을 본다.
  - 새 자식 `Reach`(Area2D, 층 3 = 비트 4, 반경 18 그대로) = **닿기 판정**. Goal·별·웜홀은 마스크 4로 이 Area를 보고 `area_entered`로 반응한다. 반경이 예전과 같으므로 해법 경로의 Goal·별·웜홀 시점이 바뀌지 않는다.
  - `StageBase.launch()`의 "출발 순간 겹침 다시 알리기"는 몸(`overlaps_body`)과 Reach(`overlaps_area`)를 둘 다 본다.
- **천체 판정:** `BodyClass.HITBOX_SCALE`(0.85) 한 줄. 행성 `BodyCollision`, 위성 `Hazard`, 블랙홀 `KillZone` 반경 = 그림 반경 × 0.85(코드에서 넣는다).
- **장애물 프리팹:** 그림 반경 × 약 0.85로 손으로 맞춘다(소행성 13.6→11 유지, 잔해 7→6, 인공위성 12→10). 프리팹 tscn 값.
- **변경할 파일:** `BodyClass.gd`, `Ship_Player.tscn`, `StageBase.gd`, `StarPickup.gd/.tscn`, `WormholeEndpoint.gd`, 스테이지 Goal 마스크(`stage*/*.tscn`, Sandbox), `PlanetGravity.gd`, `NaturalSatellite.gd`, `BlackHole.gd`, 장애물 tscn 2개, ARCHITECTURE.
- **검증:** ReplayRunner 1~7(all_win·deterministic·idle_fails·all_star), FlowRunner ok=true(Stage3 HAZARD 위상 포함), 임시 디버그 씬으로 판정 원을 그려 스크린샷 확인.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷:
- 검토한 대안 → 추천안 → 이유:

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:**
- **튜닝 값·수치:**
- **스크린샷:** `docs/screenshots/T15c-hitbox.png`
- **DoD:**
- **알려진 한계·BACKLOG로 보낸 것:**

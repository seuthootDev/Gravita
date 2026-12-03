# T15c. 관대한 충돌 판정 (보기에 안 닿았으면 살린다)

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** 위험 판정(행성·위성·블랙홀 코어·장애물)은 그림이 확실히 겹칠 때만 난다. Goal·별·웜홀 판정은 줄이지 않는다. 해법은 다시 찾지 않는다.
- **문제:** 우주선 충돌 원(반경 18)이 Goal·별·웜홀 판정에도 쓰인다. 그대로 줄이면 유리한 판정까지 줄어든다.
- **접근 방법 — 우주선 판정을 둘로 나눈다:**
  - `BodyCollision`(CharacterBody2D 모양, 층 1) = **선체(Hull)**. 원 18 → 처음엔 원 10, INBOX(사람 결정)로 **캡슐**(반지름 5, 길이 28, 앞코-꼬리 축). 위험물(마스크 1)만 이것을 본다.
  - 새 자식 `Reach`(Area2D, 층 3 = 비트 4, 반경 18 그대로) = **닿기 판정**. Goal·별·웜홀은 마스크 4로 이 Area를 보고 `area_entered`로 반응한다. 반경이 예전과 같으므로 해법 경로의 Goal·별·웜홀 시점이 바뀌지 않는다.
  - `StageBase.launch()`의 "출발 순간 겹침 다시 알리기"는 몸(`overlaps_body`)과 Reach(`overlaps_area`)를 둘 다 본다.
- **천체 판정:** `BodyClass.HITBOX_SCALE`(0.85) 한 줄. 행성 `BodyCollision`, 위성 `Hazard`, 블랙홀 `KillZone` 반경 = 그림 반경 × 0.85(코드에서 넣는다).
- **장애물 프리팹:** 그림 반경 × 약 0.85로 손으로 맞춘다(소행성 13.6→11 유지, 잔해 7→6, 인공위성 12→10). 프리팹 tscn 값.
- **변경할 파일:** `BodyClass.gd`, `Ship_Player.tscn`, `StageBase.gd`, `Ship_Player.gd`, `StarPickup.gd`, `WormholeEndpoint.gd` (Goal 마스크는 `StageBase._ready`가 넣어 스테이지 씬은 그대로), `PlanetGravity.gd`, `NaturalSatellite.gd`, `BlackHole.gd`, 장애물 tscn 2개, ARCHITECTURE.
- **검증:** ReplayRunner 1~7(all_win·deterministic·idle_fails·all_star), FlowRunner ok=true(Stage3 HAZARD 위상 포함), 임시 디버그 씬으로 판정 원을 그려 스크린샷 확인.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: `docs/screenshots/T15c-hitbox.png` (`scenes/tests/HitboxDebug.tscn` = Sandbox + 판정 선: 빨강 위험, 초록 Reach·Goal·별·웜홀, 노랑 선체 캡슐)
- 확인: 빨강 원이 행성·블랙홀 코어·소행성·인공위성 그림 안쪽에 있다 → 그림이 확실히 겹쳐야 실패. 노랑 캡슐은 선체 그림 안쪽(날개는 밖).
- 우주선 판정 → **선체 캡슐 + Reach Area**. 대안 ① 원 하나를 줄이기 → Goal·별·웜홀도 줄어 PLAN 위반, 앞코·꼬리가 파묻혀도 안 죽음. ② 작은 원 + Goal·별·웜홀 반경 키우기 → 모든 스테이지 Goal 값을 바꾸고 새 스테이지도 기억해야 함. 캡슐은 바퀴 도중 사람이 INBOX로 정했다(처음 커밋 9df57f7은 원 10).
- 배율 0.85(PLAN 0.85~0.9 중 관대한 쪽): "억울함"이 가장 큰 불만. 더 줄이면 스쳐도 안 죽어 위험이 안 느껴진다.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** `BodyClass`에 `HITBOX_SCALE`·`SHIP_HULL_RADIUS/LENGTH/OFFSET_X`·`SHIP_REACH_RADIUS`·`REACH_LAYER`·`hitbox()`. 우주선 `Reach`(Area2D), 선체 캡슐은 `Ship_Player._ready`가 표 값으로 넣는다. Goal(StageBase)·별·웜홀은 `area_entered`. `launch()` 겹침 재알림은 몸·Reach 둘 다. 판정 보기 씬 `scenes/tests/HitboxDebug.tscn`(+`HitboxOverlay.gd`, `stage_path` export).
- **튜닝 값·수치:** 선체 캡슐 r5·길이 28·중심 x+1.5(그림 x −13.8~17.4, y ±5.7). Reach 18(옛 몸 원과 같음). 천체 = 그림 × 0.85(행성 S/M/L 34/42.5/52.7, 위성 8.5/11.9/15.3, 블랙홀 코어 20.4). 잔해 7→6, 인공위성 12→10, 소행성 11 유지(그림 13.6).
- **리플레이:** 1~7 all true. 해법 경로·연료 그대로, WIN 프레임이 1 줄었다(stage5 2): Area-Area 감지가 Body-Area보다 1프레임 빠르다(유리한 쪽). IDLE 실패 사유 동일(1~3프레임 늦음).
- **FlowRunner:** Stage3 위험 위상 390이 이제 소행성을 비껴 FAIL → 엔진 스캔으로 위험 창 324~372·1248~1296(원 10·캡슐 같음) → 검사 값 348 → ok=true. 스테이지 배치는 안 바꿈.
- **스크린샷:** `docs/screenshots/T15c-hitbox.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓ · 회귀 ✓(FlowRunner ok=true)
- **알려진 한계·BACKLOG:** Stage3 소행성 위험 창이 약 1초×2로 좁아졌다. `tools/stage_sim/simb.py`는 옛 판정(18 + 그림 반경) — T16 전에 맞춘다. 에디터 `star_pickup.svg` loop_sync 로그 4회째(기존 BACKLOG).

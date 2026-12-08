# T65. 지자기 폭풍 + 오로라 🔍

> PLAN.md T65 + 아이디어 문서 `docs/superpowers/specs/2026-12-08-stage31-40-ideas.md` 5절이 원본 요구사항이다. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 원형 자기장 영역(중력·충돌 없음)인데 회전 방향이 `flip_seconds`마다 뒤집힌다(시계 ↔ 반시계). 커튼 색 = 지금 방향(초록 시계 · 보라 반시계), 깜빡임·점 개수 = 다음 뒤집힘까지 남은 초. 오로라 단독(`decor`) = 물리 없는 띠 장식. 테스트 씬 리플레이(두 위상에서 다른 방향), 능력 무효, 시뮬 = 엔진, 스크린샷 자체 리뷰, 리플레이 1~34 그대로(35는 ⏸).
- **변경할 파일:**
  - `scenes/objects/space_objects/GeoStorm.gd` + `GeoStorm.tscn`(Node2D, 그룹 `geo_storm`·`item_target`·`sim_mover`) — export `radius`(기본 100), `flip_seconds`(반주기, 기본 3), `phase_seconds`, `decor`(true = 오로라 장식, 판정·그룹 없음), `decor_size`. `spin_at(frame)` = `posmod(frame + round(phase×60), 2h) < h ? +1 : −1`(h = round(flip×60), 프레임 정수, 펄서와 같은 꼴). `in_zone(pos)` = 중심 거리 < radius(능력 꺼짐·decor면 false). `ability_on`·`is_ability_object()`·`body_radius`(가스 구름과 같은 규약 → 능력 무효 아이템 대상).
  - `scenes/stages/StageBase.gd` `_apply_abilities` — 자기장 행성 다음에 `geo_storm` 그룹을 보고 `turn += spin_at(frame)`, `mag = true`(전기 불꽃). 회전 식은 자기장과 같다(`MAG_TURN`). 길 위(T64)에서는 이미 건너뜀.
  - `tools/stage_sim/sim16.py`(= sim15 + `geo=[dict(p, r, flip, phase, item)]`, `geo_on=False` = 끔, 출력 `geo_f` = 영역 안 프레임) + `t65.py`(테스트 배치 결과·프레임).
  - `scenes/tests/objects/T65_GeoStorm.tscn` + `ReplayRunner.OBJECT_TESTS`. `AssetPreview`는 SVG가 없어 그대로(새 SVG 없음 — 오로라는 코드 그림, 아이디어 11절).
- **접근 방법:**
  - 새 등급·새 물리 없이 단원 4 자기장 식(속도 회전, 속력 그대로)을 재사용하고 방향만 박자로 바꾼다 → 시뮬 변경이 작고, 22번(방향 고르기) 감각이 이어진다.
  - 영역은 작게(테스트 r 100, 속력 210이면 통과 약 1초 < 반주기 3초). 뒤집힘이 통과 중에 오는 경우도 엔진 = 시뮬로 확인한다(바늘 창이 생기는 자리라 스테이지 탐색 때 거를 근거).
  - 그림(`_draw`, `sim_tick(t)`만): 원 안을 세로 줄무늬 커튼(아래 진하고 위로 투명해지는 사각형 줄, 줄마다 흔들림) + 림 + 림 위를 spin 방향으로 도는 화살촉 6개(색맹·정지 화면 대비) + 위쪽 남은 초 점(3·2·1). 깜빡임 = 남은 초가 바뀔 때마다 밝게 번쩍, 마지막 0.75초는 빠르게 떨림. 능력 꺼짐 = 회색 옅은 커튼, 화살촉·점 없음.
  - 색: 초록 `#4DFF88`(Goal 민트 `#7CFFB2`보다 진한 초록, 모양도 줄무늬라 구별), 보라 `#B57BFF`(void 림 계열). decor = 초록·보라가 천천히 섞이는 띠(화살촉·점 없음).
- **검증 방법:** checks PASS. `t65.py` 결과·프레임 = ReplayRunner OBJ 줄: 초록 위상 출발(시계, 아래로 휘어 Goal WIN) / 보라 위상 출발(반시계, 위로 맵 밖) / 한 주기 늦게 출발 = 초록과 같은 길 / 통과 중 뒤집힘 / 능력 무효(직진, decor 오로라를 지나도 영향 없음). 기존 OBJ 그대로 `objects_ok=true`. 리플레이 1~34 DONE true. 스크린샷: 초록·보라 두 위상, 능력 무효.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: `docs/screenshots/T65-geostorm.png`(대표: 초록 위상, 영역 안에서 아래로 휘며 전기 불꽃, 남은 초 점 2개), `T65-geostorm-purple.png`(보라 위상, 위로 휨·화살촉 반시계), `T65-geostorm-prep.png`(준비 단계: 아이템 바·SHIP 패널과 안 겹침, 오른쪽 장식 오로라), 능력 무효(회색 옅은 커튼 + 라임 ItemMark 링, 직진, 불꽃 없음, 저장 안 함).
- 커튼 줄: 좁은 진한 줄(7px/11px 간격) / **넓게 겹친 옅은 줄(18px/8px 간격, 줄마다 두 사인으로 높이 일렁임)** → 추천: 뒤. 첫 시도는 바코드처럼 딱딱해 "벽"으로 읽혔다. 겹친 줄은 오로라다운 부드러운 빛이고 판정이 없다는 인상(닿아도 안 죽음)을 준다. 넓은 줄이 원 밖으로 삐져나와 두 옆선을 각자 원 안 높이로 잘랐다.
- 방향 표시: 색만 / **색 + 림을 따라 도는 화살촉 6개** → 추천: 뒤. 색은 멀리서, 화살촉은 정지 화면·색각 차이에서도 방향을 준다(22번 자기장 행성의 도는 화살촉과 같은 말투).
- 남은 시간: 깜빡임만 / **위쪽 점 개수(3·2·1) + 초 경계 번쩍임 + 마지막 0.75초 빠른 떨림** → 추천: 뒤. 정지 화면에서도 "곧 바뀐다"가 읽힌다.
- 색: 초록 `#4DFF88`이 Goal 민트와 같은 계열이지만, 모양(줄무늬 원 + 화살촉)과 Goal(동심원 비콘 + 별)이 달라 헷갈리지 않았다. 보라는 어두운 배경에서 커튼이 초록보다 옅게 보이지만 림·화살촉이 또렷해 방향은 읽힌다(37에서 다시 봄).

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. `GeoStorm.gd/.tscn`(spin_at·frames_to_flip·in_zone, 커튼·화살촉·점, decor 띠), `StageBase._apply_abilities`(`GEO_GROUP`, 자기장 행성 turn에 합산, 전기 불꽃), `sim16.py`·`t65.py`, `T65_GeoStorm.tscn`(장식 오로라 포함) + OBJ 6줄. 새 SVG 없음(에셋 선택 대기에 안 올림).
- **튜닝 값·수치:** 회전 = `BodyClass.MAG_TURN`(1.2 rad/s, 자기장 행성과 같음). 테스트 r 100, 반주기 3초, 속력 210 → 영역 안 52프레임, 약 62° 휨. 뒤집힘 판단 frame = StageBase `frame`(프레임 증가 전) = 시뮬 `f`.
- **엔진 = 시뮬(헤드리스 OBJ, 첫 시도 일치):** 초록 WIN 123 · 보라(L 180) MAP_OUT 424 · 한 주기 늦게(L 360) WIN 483 · 통과 중 뒤집힘(L 100) MAP_OUT 460 · 능력 무효 MAP_OUT 343 · 폭풍 없앰 MAP_OUT 343(장식 오로라만 남아도 직진). 기존 OBJ 그대로 `objects_ok=true`. sim16은 t64 배치에서 sim15와 같은 결과.
- **리플레이 1~34:** 헤드리스 4병렬 18초, DONE 34줄 전부 true.
- **스크린샷:** `docs/screenshots/T65-geostorm.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(1~34 + OBJ 52) · 회귀 ✓(ReplayRunner. FlowRunner는 흐름·HUD 변경이 없어 돌리지 않음)
- **알려진 한계·BACKLOG:** 길 위(T64)에서는 지자기 폭풍도 멈춘다(능력 영역과 같음). 장식 오로라(decor)는 판정이 없으니 위험물·Goal 위에 겹쳐 두지 않는다(읽힘). 37 탐색 때 뒤집힘이 통과 중에 오는 해법은 바늘 창이 되기 쉬우니 거른다.

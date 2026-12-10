# T97. 중력 렌즈 🔍

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** 렌즈(볼록 타원) 구역 안에서 우주선 **그림만** 고정 어긋남 벡터만큼 옮겨 그린다(경계 안쪽 20px 보간). 물리·충돌·Goal·별은 실제 자리. 결과·실패 패널에 실제 궤적 실선. 입문용 준비 단계 예시 점선(export). 시뮬 변경 없음.
- **변경할 파일:**
  - `scenes/objects/space_objects/GravLens.gd` + `GravLens.tscn` (새) — Node2D, 그룹 `grav_lens`·`sim_mover`. export `radii`(타원 반축, 기본 130×90), `shift`(월드 어긋남, 기본 (0,−60)), `preview`(준비 단계 예시 점선). `weight(p)` = 경계에서 중심 쪽 거리(지름 방향 근사 `|p|·(1/ρ − 1)`, ρ = 타원 정규 거리) / 20 → 0~1, `offset_at(p)` = shift × weight. 그림 = 코드(고리 + 안쪽 일렁임 + 고리 위 화살표 = 방향·길이 그대로). 에셋 없음.
  - `scenes/objects/ship/Ship_Player.gd` — `set_lens_offset(world_off)`: 선체·불꽃·전기 불꽃·잠김·보호막 자식 위치를 `world_off.rotated(-rotation)`만큼 옮김(충돌체·Reach·카메라는 그대로).
  - `scenes/stages/StageBase.gd` — 렌즈 목록, 매 물리 프레임 끝 `_update_lens()`(준비·비행·피날레 모두, 보이기만). 출발 뒤 `lens_trail`(실제 위치 기록)·`lens_frames`(weight > 0)·`lens_full_frames`(weight = 1) — 렌즈가 있을 때만.
  - `scenes/ui/LensTrail.gd` (새) + `HUD._open_panel` — 렌즈 스테이지면 어둡게 깐 막 위·패널 아래에 실제 궤적 실선 + 보였던 궤적 점선(캔버스 변환으로 화면 좌표).
  - `scenes/tests/objects/T97_Lens.tscn` + `ReplayRunner.OBJECT_TESTS` — 렌즈 있음/지움 결과·프레임 같음, 보이는 자리의 Goal은 안 닿음, `lensf`·`lensfull` 프레임.
- **접근 방법:** 구름(T42)처럼 "보기만 바꾸는" 오브젝트지만 판정이 필요 없어 `_apply_abilities` 밖에서 처리 → 길 위·피날레에서도 같은 규칙. 어긋남은 월드 고정 벡터라 우주선 회전과 무관하게 같은 방향(로컬로 돌려 넣음). 여러 렌즈가 겹치면 합(배치 규칙상 겹치지 않게 둔다).
- **검증 방법:** checks.sh, 헤드리스 리플레이 1~55 + objects(새 OBJ 포함) 전부 그대로, 테스트 씬 스크린샷(렌즈 안 그림 어긋남·준비 점선·결과 패널 궤적) 직접 보기.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: ![결과 궤적](../screenshots/T97-grav-lens.png) · [비행 중](../screenshots/T97-grav-lens-flight.png) · [준비 예시 점선](../screenshots/T97-grav-lens-preview.png) (모두 테스트 씬 `T97_Lens`)
- 검토한 대안 → 추천안 → 이유:
  - **결과 패널 자리:** 가운데 그대로 → 렌즈(화면 가운데)를 패널이 덮어 실제·보인 길이 갈라지는 곳이 안 보였다(첫 스크린샷) / 궤적을 패널 위에 → 글자와 겹침 / **렌즈 반대쪽 화면 40%로 패널을 비킴(추천)** → 갈라지는 곳이 늘 드러나고 렌즈 없는 스테이지는 그대로.
  - **화살표 자리:** 고리 옆(shift에 수직인 쪽) → 예시 점선과 겹침 / **shift 반대쪽 고리에 꼬리, 안쪽으로 머리(추천)** → 꼬리 = 실제, 머리 = 보임이 렌즈 안에 담기고 점선과 안 겹침. 그래서 `|shift|` < 반축으로 둔다.
  - **예시 점선:** 보인 길을 전 구간 그림 → 렌즈 밖에서 금색이 흰 실제 길을 덮음 / **갈라지는 구간만 금색(추천)**. 결과 궤적도 같은 규칙.
  - **비행 중 실제 자리 표시:** 하지 않음(아이디어 문서 ④ — 하면 기믹이 사라짐).

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** `GravLens`(고리 = 반투명 띠 2겹 + 밝은 2px 고리, 안쪽 일렁임 타원 3개 `sim_time`, 화살표, `preview` 점선), `Ship.set_lens_offset`, `StageBase._update_lens`·`lens_trail`·`lens_frames`·`lens_full_frames`, `LensTrail`(결과·실패 패널), `HUD._open_panel` 패널 비킴, 테스트 씬 `T97_Lens` + OBJ 4줄.
- **튜닝 값·수치:** `EDGE` 20px, 기본 `radii` (130, 90)·`shift` (0, −60). 테스트(210 px/s 직진, 120~150 추진): 렌즈 있음/지움 모두 WIN 217, `lensf` 65·`lensfull` 56(보간 9프레임). Goal을 보인 길 위 (650, 264)로 옮기면 렌즈 있어도 FAIL(MAP_OUT) 294(판정 = 실제 자리).
- **스크린샷:** `docs/screenshots/T97-grav-lens.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(1~55 + objects 56개 모두 all true) · 회귀 ✓
- **알려진 한계·BACKLOG로 보낸 것:** 패널 비킴은 렌즈 노드 중심만 본다(큰 맵에서 렌즈가 화면 밖이면 그쪽 반대로 비킴 — 56~60에서 확인). 렌즈 안 판단 폭 보조 지표("보인 자리로 반응했을 때 WIN인가")는 스테이지 태스크(T98~)에서 센다.

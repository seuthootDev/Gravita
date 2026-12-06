# T48. 큰 맵 카메라 (준비 단계 둘러보기) 🔍

> PLAN.md T48 절과 설계 문서 5절(`docs/superpowers/specs/2026-12-06-stage9-11-ease-and-units-4-5-design.md`)이 원본 요구사항이다.

## 설계 (구현 전에 작성)
- **목표:** `world_bounds`가 화면(뷰포트)보다 크면 준비 단계에서 전체 보기 → 휠 확대·축소, 드래그·방향키 이동, `F` 전체 보기. 출발하면 0.5초 안에 배율 1.0 + 우주선 따라가기, R은 전체 보기. HUD 고정, 화면 밖 Goal은 가장자리 화살표, 큰 맵에서만 둘러보기 안내 줄. 작은 맵은 지금과 똑같다.
- **변경할 파일:**
  - `scenes/core/StageCamera.gd`(새) — 큰 맵 전용 Camera2D. StageBase가 큰 맵일 때만 코드로 만들어 `current`로 둔다(우주선 Camera2D는 `enabled=false`).
  - `scenes/ui/GoalArrow.gd`(새) — 화면 고정 CanvasLayer 안에서 Goal이 화면 밖이면 가장자리에 화살표.
  - `scenes/stages/StageBase.gd` — `is_big_map()`, 큰 맵이면 StageCamera 추가.
  - `scenes/ui/HUD.gd` — 큰 맵 준비 단계에만 둘러보기 안내 줄(출발하면 지움).
  - `scenes/tests/BigMapTest.tscn`(새) — 2304×972 테스트 맵(행성 둘, 멀리 Goal).
  - `scenes/tests/FlowRunner.gd` — `_check_big_map()`(전체 보기 배율, 이동 한계, 클릭 걸기, 출발 뒤 따라가기, R 전체 보기, Goal 화살표) + 작은 맵에 StageCamera 없음.
- **접근 방법:**
  - "큰 맵" = `world_bounds.size`가 뷰포트 크기보다 한 축이라도 큼(크기 하드코딩 없음). 전체 보기 배율 = min(뷰 W/맵 W, 뷰 H/맵 H), 확대 상한 1.0.
  - 카메라 중심은 늘 맵 안으로 묶는다(축마다: 보이는 폭이 맵보다 넓으면 맵 가운데, 아니면 [왼쪽+반폭, 오른쪽−반폭]). 카메라 자체 limit·smoothing은 쓰지 않고 직접 묶는다(배율이 바뀌어도 맞게).
  - 휠은 마우스 아래 세계 점을 고정한 채 ×1.15씩. 드래그는 아무 버튼이나 누른 채 움직이면(왼쪽 클릭 = 아이템 걸기는 HUD가 누름에서 처리, 카메라는 움직임만 본다). 방향키는 화면 기준 초당 900px(배율로 나눔).
  - 출발: 30물리프레임 동안 smoothstep으로 (출발 순간 배율·중심) → (1.0, 우주선 묶인 중심), 그 뒤 지수 따라가기(속도 8/초).
  - 카메라·화살표는 보이는 것만 바꾼다. 시뮬·판정·리플레이 무관. 카메라 움직임은 `_physics_process`(DT)와 입력 처리에서만(③-6 취지: `_process`에서 위치를 바꾸지 않는다). 리플레이 모드에서는 둘러보기 입력을 받지 않는다.
  - 클릭 걸기는 HUD `_to_world`가 이미 canvas transform 역변환이라 배율·이동이 있어도 맞다 → FlowRunner로 확인만.
- **검증 방법:** checks.sh, 리플레이 1~25 + OBJ 그대로(헤드리스), FlowRunner `DONE ok=true`(새 big map 검사 포함), BigMapTest 스크린샷(전체 보기·확대·비행 중 화살표), 작은 맵(Stage 25) 화면 그대로.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- (작성 예정)

## 구현 결과 (마감 시 작성)
- (작성 예정)

# T1. SVG 에셋 킷 ⛳

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** ASSETS.md 필수 에셋 전부를 손으로 쓴 SVG로 만들고, 모든 프리팹의 아틀라스/키잉 참조와 `icon.svg` 임시 텍스처를 SVG로 바꾼다. 행성 프리팹 20개 → 6종.
- **변경할 파일:**
  - `assets/svg/**` — 신규 SVG 22개
  - `scenes/objects/planets/PlanetGravity.gd` — `@tool`, `body_radius` export 추가. 충돌 원(새 CircleShape2D)과 스프라이트 scale을 반경에 맞춘다
  - `Planet_Large.tscn` → `git mv`로 `Planet_Rocky.tscn` (uid 유지 → Stage1·Stage2·StartScreen 참조가 그대로 산다). 나머지 5종은 Rocky를 복제해 텍스처·중력값만 바꾼다
  - 나머지 행성 프리팹 19개 삭제 (참조 0 확인 후)
  - `scenes/objects/ship/*.tscn` — ship.svg + flame.svg, 회전 보정(90°) 제거, material/region 제거
  - `scenes/objects/space_objects/*.tscn` — icon.svg/아틀라스 → 각 SVG
  - `WormholeEndpoint.gd` — 스프라이트 회전을 `_physics_process`에서 (프레임 결정적)
  - `scenes/tests/AssetPreview.tscn` — 모든 SVG를 한 화면에 늘어놓는 검수용 씬
  - 삭제: `Gemini_Generated_Image_*.png(.import)`, `materials/atlas_key_remove.*`, `node_2d.tscn`(참조 없을 때)
- **접근 방법:**
  - **시각 반경 규약:** 원형 오브젝트는 SVG 안 "몸체 원"의 반경 R_svg를 정하고 `scale = 충돌반경 / R_svg`로 맞춘다. 림/글로우는 R_svg 바깥으로 살짝(≤8px) 나가도 된다.
  - 행성 6종은 같은 R_svg=112(256 viewBox)로 그려서 하나의 스크립트 규칙으로 처리한다.
  - 물리 값은 바꾸지 않는다(Planet_Large와 동일: 충돌 46, 중력 260). 게임플레이 회귀를 막기 위해서다.
  - flame 깜빡임은 T2(Ship 리팩터)로 미룬다. Ship_Player.gd를 지금 건드리면 T2와 diff가 겹친다.
- **검증 방법:** `bash loop/checks.sh`, PLAN 수용 grep 0건, AssetPreview·Stage1·Stage2·StartScreen 실행 스크린샷에서 테두리/헤일로/크기 불일치가 없는지 눈으로 확인, 로그 에러 0.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:**
- **튜닝 값·수치:**
- **스크린샷:**
- **DoD:**
- **알려진 한계·BACKLOG로 보낸 것:**

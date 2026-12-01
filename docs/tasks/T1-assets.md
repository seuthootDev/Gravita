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
  - `assets/svg/` 21개 (ASSETS.md 목록 전부). `<filter>` 없음, 배경 rect 없음. 글로우 = 반투명 원 2~3겹.
  - 행성 프리팹 6종 `Planet_{Rocky,Gas,Ringed,Volcanic,Ice,Toxic}.tscn`. Rocky는 옛 `Planet_Large`를 `git mv`한 것(uid `5k5fdfdntne7` 유지).
    Stage1·Stage2는 Rocky, StartScreen은 Ringed를 쓴다. 나머지 19개 행성 프리팹과 `node_2d.tscn` 삭제.
  - `PlanetGravity.gd`: `@tool`, `body_radius` export → 스프라이트 scale과 BodyCollision(인스턴스별 새 Shape, 런타임만)을 맞춘다.
  - 우주선 3종 프리팹: ship.svg + flame.svg, 90° 회전 보정 제거, `Marker_Engine`을 (-18,0)으로.
  - 우주 오브젝트 6종: `icon.svg`/아틀라스 → 각 SVG. 블랙홀 중력 점선을 보라(`void` 림)로.
  - `WormholeEndpoint.gd`: `spin_speed`로 `_physics_process`에서 스프라이트 회전. 기본 tint 흰색(Stage2의 B만 분홍 tint 유지).
  - `scenes/tests/AssetPreview.tscn`: 전 에셋 검수용 씬.
  - 삭제: 아틀라스 PNG(+.import), `materials/atlas_key_remove.*`.
- **튜닝 값·수치 (시각 반경 R_svg → scale = 충돌 반경 / R_svg):**

  | 프리팹 | 충돌 반경 | R_svg | scale |
  |---|---|---|---|
  | 행성 6종 | `body_radius`(기본 46) | 112 | body_radius/112 (자동) |
  | Ship (원형 충돌 18) | 18 | 동체 길이 64 → 38px | 0.6, flame (-31,0) |
  | NaturalSatellite(moon) | 14 | 56 | 0.25 |
  | Asteroid (asteroid_a) | 11 | ~40 | 0.275 |
  | Debris | 7 | ~26 | 0.27 |
  | ArtificialSatellite | 12 | 본체 36×32(패널 제외) | 0.35 |
  | BlackHole 코어(KillZone) | 24 | 40 | 0.6 |
  | Wormhole | 22 | 56(바깥 링) | 0.393 |
  | (ui/goal.svg) | Goal 26 | 44(바깥 링) | 0.59 권장 — T4에서 적용 |

  물리 값(중력 세기·영향권·충돌)은 바꾸지 않았다.
- **스크린샷:** [에셋 미리보기](../screenshots/T1-assets.png), [Stage2 인게임](../screenshots/T1-stage2.png)
- **DoD:** 검사 ✓ · 실행 ✓ (AssetPreview·Stage1·Stage2·StartScreen, 게임 로그 에러 0) · 스크린샷 ✓ · 리플레이 - · 회귀 -
- **알려진 한계·BACKLOG로 보낸 것:** Goal은 아직 `GoalViz` 흰 원(T4), 타이틀은 Label 텍스트(T3, `ui/logo.svg` 준비됨),
  불꽃 깜빡임 없음(T2), `asteroid_b`·star·lock·arrow는 아직 쓰는 곳 없음(T2~T4).

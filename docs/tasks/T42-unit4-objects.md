# T42. 단원 4 오브젝트: 자기장 행성·가스 구름 🔍

> PLAN.md T42 + 설계 `docs/superpowers/specs/2026-12-06-stage9-11-ease-and-units-4-5-design.md` 4절이 원본 요구사항이다. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 자기장 행성(영역 안에서 속도 방향만 회전, 시계/반시계 export, 세기는 능력 표)·가스 구름(물리 없음, 안에 있는 동안 우주선·부스터 불꽃 숨김) 프리팹 + 특수 효과, 시뮬 `sim12` 확장 = 엔진 프레임 일치, 능력 무효 아이템이 둘 다에 걸림, 테스트 씬 리플레이, 1~20 리플레이 그대로.
- **변경할 파일:**
  - `scenes/core/BodyClass.gd` — 능력 표에 `MAG_MARGIN`(영역 = 몸체 + 여유)·`MAG_TURN`(rad/s).
  - `scenes/objects/planets/AbilityPlanet.gd` — `Ability.MAG` 추가, export `spin`(1 = 시계, −1 = 반시계, 화면 y 아래 기준 `rotated(+)` = 시계). `is_fire()`·`is_mag()`·`is_ability_object()`. 특수 효과 `_draw_mag`: 옅은 원판 + 링 + 회전 방향으로 도는 자기력선 호와 화살촉.
  - `Planet_Magnet.tscn` + 새 SVG `planets/magnet.svg`(R_svg 112) → 에셋 선택 대기.
  - `scenes/objects/space_objects/GasCloud.gd` + `GasCloud.tscn` + 새 SVG `space/gas_cloud.svg` → 에셋 선택 대기. export `radius`(숨김 판정 원 = 그림 반경), `ability_on`, 그룹 `gas_cloud`·`item_target`. `hides(pos)`. 흐르는 안개는 `_draw` + `sim_tick(t)`.
  - `scenes/stages/StageBase.gd` — `_apply_abilities`: 서리 → **자기장(영역 안 행성들의 spin 합 × MAG_TURN × DT만큼 속도 회전, 회전 = 속도 방향)** → 열 → **구름(`ship.set_cloaked`, `cloud_frames` 셈)**. `has_heat_planet`는 `is_fire`로(지금은 `not is_ice`라 자기장 행성도 화염으로 셈). 아이템 대상 = 중력원 + `item_target` 그룹(`_is_item_target`).
  - `scenes/core/GameState.gd` `item_fits` — `target: "ability"`는 `is_ability_object`가 있는 노드(능력 행성·구름), 그 밖은 중력원만(구름에 중력 아이템이 걸리지 않게).
  - `scenes/ui/HUD.gd` — 아이템 대상에 `item_target` 그룹, 거절 문구 "능력 행성·가스 구름에만" / "중력이 있는 천체에만".
  - `Ship_Player.gd` — `show_ability(frost, heat, mag)` + 전기 불꽃(`MagSparks.gd`, frame 기준), `set_cloaked(on)`(선체·불꽃·전기 불꽃 숨김). 게임에 궤적 선은 없다(숨길 것 없음).
  - `tools/stage_sim/sim12.py` — `ab='mag'`(+`spin`), `clouds=[dict(p, r)]` → 출력 `cloud_f`·`mag_f`. `t42.py`(테스트 배치 결과·프레임).
  - `scenes/tests/objects/T42_Magnet.tscn`·`T42_Cloud.tscn` + `ReplayRunner.OBJECT_TESTS`(키 추가: `props` = 노드 속성 덮어쓰기(spin 뒤집기), `items` = 아이템 경로로 능력 무효, `hidden` = 기대 `cloud_frames`).
- **접근 방법:**
  - 자기장은 수직 가속을 더하는 대신 **속도 벡터 회전**: 속력이 정확히 유지되고(가속 적분은 속력이 조금씩 는다) 시뮬과 같은 식이 단순하다. 여러 영역이 겹치면 회전각을 더한다(2D 회전은 순서 무관 → 그룹 순서와 상관없이 결정적).
  - 판정은 T30과 같이 우주선 **중심** 거리, 위치 이동 뒤(효과는 다음 프레임 이동부터). 회전 뒤 `ship.rotation`도 속도 방향으로 맞춘다(선체 캡슐·추진 방향이 영역 안에서 늦지 않게, 시뮬도 같게).
  - 구름은 물리 없음 → 시뮬은 숨김 프레임만 센다. 그림은 반투명 안개(아래 별·Goal이 비침), 구름 안·아래 충돌 대상 금지는 스테이지 규칙(PLAN).
  - 능력 무효: `ability_on=false`가 판정·효과를 함께 끈다(T30과 같은 길). 구름은 숨김만 꺼진다.
- **검증 방법:** checks PASS. `t42.py` 결과·프레임 = ReplayRunner OBJ 줄(자기장 시계·반시계·능력 무효, 구름 숨김 N프레임·능력 무효 0프레임). 1~20 `all_win` 등 DONE 줄 전부 true. 스크린샷: 자기장 영역 통과(전기 불꽃), 구름 안(우주선 안 보임, HUD 보임), 준비 단계 아이템 커서.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: `docs/screenshots/T42-magnet.png`(대표: 시계 자기장 영역 안, 전기 불꽃), `T42-cloud.png`(구름 가장자리에 들어가는 우주선), 구름 안 프레임(우주선·불꽃 안 보임, 연료 88%·HUD 보임 — 저장 안 함) + AssetPreview에 새 SVG 2종.
- 자기장 표시: 링만 / **링 + 옅은 원판 + 두 겹의 도는 호와 화살촉** → 화살이 도는 방향 = 우주선이 꺾이는 방향이라 시계·반시계가 한눈에 읽힌다. 색 = 전기 노랑 `#FFF27A`(서리 하늘·열 주황·중력 링 파랑 점선·능력 무효 라임·Goal 민트와 다름). 별(노랑)과는 모양(별 vs 호)으로 구별된다.
- 자기장 물리: 수직 가속을 더함 / **속도 벡터 회전** → 속력이 정확히 유지되고(가속 적분은 매 프레임 조금씩 빨라짐) 시뮬과 식이 같다. 세기 1.2 rad/s: 영역(S 130) 통과 0.8~1.3초 동안 55~90° 꺾인다 → 테스트에서 시계 = 행성 아래로 U턴, 반시계 = 위로 빗겨 나감, 끔 = 아래로 떨어짐(세 결과가 다 다름).
- 행성 그림: 노란 자기력선 + 붉은·파란 극 → Small(지름 80px)에서도 "자석 행성"으로 읽힌다. 영역 원판 위에서 남색 몸체가 묻히지 않게 밝은 림을 둠.
- 구름 그림: 처음 안(겹친 원 + 단단한 바깥 원 r 116)은 화면에서 **보라색 행성처럼** 보였다 → 부딪힐 것처럼 읽혀 "물리 없음"과 어긋난다 → **가장자리가 투명으로 사라지는 방사 그라디언트 덩어리 여럿** → 재촬영에서 부드러운 안개로 읽힌다. 테두리·헤일로 없음.
- 숨김 경계: 링을 그림 / **그리지 않음(진한 부분 ≈ R)** → 점선 링은 중력 링과 헷갈리고, 구름은 "어디서 사라지나"보다 "안에 있으면 안 보인다"가 핵심이다. 구름이 z 5로 우주선 위에 그려져 가장자리에서 기수부터 묻힌다.
- 구름 안에서 숨기는 것: 선체·부스터 불꽃·전기 불꽃. 게임에는 궤적 선이 없다. 연료 바·속도·비행 시간은 그대로 → 누르는 동안 연료가 줄어 "누르고 있다"는 HUD로만 알 수 있다(Stage 23 의도와 맞음).

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. `AbilityPlanet`(MAG·`spin`·`is_fire`·`is_mag`·`is_ability_object`·`_draw_mag`), `Planet_Magnet.tscn`, `GasCloud.gd/.tscn`, `MagSparks.gd`, `Ship.set_cloaked`·`show_ability(..., mag, frame)`, `StageBase._apply_abilities`(서리 → 자기장 → 열 → 구름)·`cloud_frames`·`_is_item_target`, `GameState.item_fits`, HUD 대상·거절 문구(FlowRunner unit3 거절 검사 문구도 "능력 행성·가스 구름에만"으로), `sim12`(mag·clouds), `t42.py`, 테스트 씬 2개 + OBJ 5줄, AssetPreview에 새 SVG 2종.
- **튜닝 값·수치:** `MAG_MARGIN` 90(영역 S 130·M 140·L 152), `MAG_TURN` 1.2 rad/s(초당 약 69°). 구름 `radius`는 스테이지가 정한다(테스트 100).
- **엔진 = 시뮬(헤드리스 ReplayRunner OBJ, 두 번 같음):** `mag_cw_uturn` WIN 240 · `mag_ccw_out`(props spin −1) MAP_OUT 336(시뮬 337) · `mag_item_ability_off`(items 경로) MAP_OUT 325(시뮬 326) · `cloud_hides` WIN 217 숨김 51 · `cloud_item_ability_off` WIN 217 숨김 0. 기존 T23·T30 OBJ 12줄 그대로, `objects_ok=true`.
- **리플레이 1~20:** 스테이지별 헤드리스(`only_stage`) 20번, DONE 줄 전부 true(아이템 6줄 그대로).
- **스크린샷:** `docs/screenshots/T42-magnet.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(1~20 + OBJ 17) · 회귀 △(FlowRunner: 새로 바뀐 unit3 거절 문구 포함 전부 PASS, stage3 delay=0 소행성 위치 검사만 2회 FAIL — BACKLOG [T22]·[T42] 타이밍 문제, T42 경로 밖)
- **겪은 것:** SVG를 디스크에 먼저 쓰고 게임이 도는 중이면, 게임을 멈출 때 에디터가 그 내용을 import한다. 그 뒤 같은 내용으로 `write_text`하면 md5가 같아 다시 import하지 않고 파일 시각만 새로워져 C11이 실패한다 → 내용을 조금 바꿔 `write_text`로 다시 썼다(BACKLOG). ReplayRunner 헤드리스는 DONE 뒤 끝나지 않는다 → DONE 줄을 보면 프로세스를 끈다.
- **알려진 한계·BACKLOG로 보낸 것:** 구름에 건 능력 무효(ItemMark 링 = radius + 9)는 준비 단계 화면으로 아직 안 봤다(구름 스테이지 T45에서 확인). 자기장·구름이 들어간 스테이지 흐름은 T43~ 몫.

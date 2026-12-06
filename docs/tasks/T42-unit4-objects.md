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
- (작성 예정)

## 구현 결과 (마감 시 작성)
- (작성 예정)

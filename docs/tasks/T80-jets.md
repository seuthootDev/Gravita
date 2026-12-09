# T80. 번개 제트 행성 셋: 블루·자이언트·TGF 🔍

> PLAN.md T80 + 아이디어 문서 `docs/superpowers/specs/2026-12-09-stage41-50-ideas.md` 2절이 원본 요구사항이다. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 한 행성 = 한 능력 셋(모두 능력 무효 대상, 중력·등급 그대로). 테스트 씬 리플레이(빔 방향 가속·빔 켜짐 실패/꺼짐 통과·TGF 잠김·능력 무효·보호막), 시뮬 = 엔진, 스크린샷 자체 리뷰, 리플레이 1~45 + objects 그대로.
- **동작(수치는 `BodyClass` 제트 표 한 곳, 시뮬 `sim19.py` 상단과 같게):**
  - **블루(BLUE):** 빔 = 행성 중심에서 `jet_dir_deg` 방향 직사각형, 축 거리 `몸체 ≤ along < 영향권 × 0.6`, `|옆| < 20`. 우주선 **중심**이 안이면 빔 방향 가속 `BLUE_ACCEL` 300 px/s²(바람과 같은 자리 = 적분 전, 상한 그대로, 연료 안 씀).
  - **자이언트(GIANT):** 빔 = `몸체 ≤ along < 영향권`, `|옆| < 20`. 주기 240프레임(4초) 중 앞 90프레임(1.5초) 켜짐, 위상 `jet_phase`(초): `k = (f + round(phase·60)) % 240`, 켜짐 = `k < 90`. 켜진 빔 안이면 실패 `JET`(코로나와 같은 자리 = 적분 뒤 `_apply_hazards`, 보호막이 막음 — 겹친 동안 무적 연장). 예고 = 켜지기 60프레임 전부터 빔 뿌리가 밝아짐.
  - **TGF:** 고리 영역 = 중심 거리 `< 몸체 + 90`. 주기 240 중 앞 12프레임(0.2초) 섬광. **프레임 시작 위치**가 섬광 프레임에 영역 안이면 `잠김 끝 = f + 60`(1초), `f < 잠김 끝`이면 추진 무시(연료도 안 씀). 실패 아님, 보호막 무관. 예고 = 섬광 60프레임 전부터 고리가 위에서 시계로 하얗게 차오름(FRB와 같은 문법). 길 위 프레임은 잠김 판정 안 함(이미 걸린 잠김은 유지).
- **변경할 파일:**
  - `scenes/core/BodyClass.gd` — 제트 표(`BLUE_*`·`GIANT_*`·`TGF_*`·`JET_HALF_W`·`JET_PERIOD_F`·`JET_WARN_F`).
  - `scenes/objects/planets/AbilityPlanet.gd` — `Ability.BLUE/GIANT/TGF`(6·7·8), export `jet_dir_deg`·`jet_phase`, `blue_accel`·`giant_hits`·`tgf_hits`·`beam_local`, `in_zone` = false(영역 능력 분기에 안 걸리게), 그림 `_draw_blue/_giant/_tgf`.
  - `scenes/stages/StageBase.gd` — `_wind_accel`에 블루 합산(`jet_frames`), `_apply_hazards`에 자이언트 `JET`, `_update_shield`에 빔 겹침, `SHIELD_BLOCKS`에 `JET`, 출발 뒤 프레임 시작에 `_apply_tgf`(`tgf_lock_until`, `tgf_locked_frames`).
  - `scenes/objects/ship/Ship_Player.gd` + 새 `TgfLock.gd` — 잠긴 동안 선체 둘레 하얀 끊긴 고리(남은 시간만큼 호, frame 기준).
  - `scenes/core/GameState.gd` `FAIL_TEXT["JET"]`.
  - 프리팹 `Planet_JetBlue/JetGiant/JetTgf.tscn` + 새 SVG `jet_blue.svg`·`jet_giant.svg`·`jet_tgf.svg`(→ 에셋 선택 대기), `AssetPreview`.
  - `tools/stage_sim/sim19.py`(= sim18 + `ab='blue'|'giant'|'tgf'`, `dir`·`phase`, `jet_on=False` 대조, 출력 `jet_f`·`lock_f`) + `t80.py`.
  - `scenes/tests/objects/T80_Blue/Giant/Tgf.tscn` + `ReplayRunner.OBJECT_TESTS`(키 `locked` = `tgf_locked_frames`, `jetf` = `jet_frames`).
- **접근 방법:** 기존 틀 재사용 — 블루 = 바람(가속), 자이언트 = 코로나(위험, 보호막), TGF = 시간 신호 + 입력 차단(새 문법은 이것 하나). 판정은 모두 프레임 정수 + 우주선 중심(관대한 판정)이라 엔진·시뮬이 같은 식. 위상은 FRB처럼 프레임 정수.
- **검증 방법:** checks PASS, `t80.py` = ReplayRunner OBJ(결과·프레임·`locked`·`jetf`), objects_ok=true, 리플레이 1~45 true. 스크린샷: 세 행성(예고·켜짐), 잠김 고리.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- (작성 예정)

## 구현 결과 (마감 시 작성)
- (작성 예정)

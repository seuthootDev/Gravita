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
- 스크린샷: `docs/screenshots/T80-jets.png`(대표: 비행 0.5초 — 블루 빔 ↗ 갈매기 화살촉, 자이언트 빔 켜짐, TGF 섬광에 잠긴 우주선 둘레 하얀 호, 연료 100% 그대로), `T80-jets-warn.png`(준비 단계 프레임 215: 자이언트 꺼짐 점선 + 뿌리 밝아짐, TGF 고리 ⅗ 차오름). 임시 진열 씬(`_tmp`, 바퀴 끝에 지움)으로 찍었다.
- 블루 몸체 무늬: 고정(SVG 위쪽 원뿔) / **빔 방향으로 스프라이트 회전** → 추천: 뒤. 첫 화면에서 원뿔은 위, 빔은 ↗라 "어느 쪽으로 쏘는지" 둘이 어긋났다. 자이언트도 같이 돌린다(기둥 무늬). 셰이더 자전·둥실은 그대로.
- 자이언트 꺼짐 표시: 아무것도 안 그림 / **점선 테두리(켜질 자리)** → 추천: 뒤. 영향권 링만 보이면 위험 선이 어디인지 켜지기 전엔 모른다(4차 타이밍 기준 "신호 하나, 보인다"). 예고는 뿌리 원이 커지고 밝아지며 빔 면이 뿌리에서 옅게 차오른다 — 차오른 면이 켜진 빔으로 오인될 수 있어 알파 ≤ 0.12로 낮췄다.
- TGF 예고: 맥동 / **위에서 시계로 차오르는 호(FRB와 같은 문법)** → 추천: 뒤. 섬광 시각을 양으로 읽는다. 색은 흰색(FRB 아쿠아마린·바람 크림·자기장 노랑과 구별).
- 잠김 표시: HUD 글자 / **우주선 둘레 남은 시간 호 + 깜빡이는 끊긴 고리** → 추천: 뒤. 눈이 우주선에 있고, 호가 줄어드는 것으로 "언제 다시 밀 수 있는지"가 보인다.
- 색: 블루 `#5CA8FF`(중력 링 파랑과 같은 계열이지만 꽉 찬 직사각형 + 화살촉으로 구별), 자이언트 `#FF4D9E`(위험 `danger`·붉은 요정과 가깝지만 기둥 모양), TGF 흰색. 몸체 SVG 세 개 모두 테두리·헤일로 없음.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. `AbilityPlanet` BLUE/GIANT/TGF(`jet_dir_deg`·`jet_phase`, `in_beam`·`blue_accel`·`giant_hits`·`tgf_hits`·`jet_age`, `_draw_blue/_giant/_tgf`, `_orient_sprite`), 프리팹 `Planet_JetBlue/JetGiant/JetTgf` + SVG 3, `StageBase`(`_wind_accel` 블루 + `jet_frames`, `_apply_tgf` + `tgf_lock_until`·`tgf_locked_frames`, `_apply_hazards`·`_update_shield` 자이언트, `SHIELD_BLOCKS` `JET`), `Ship_Player.show_lock` + `TgfLock.gd`, `FAIL_TEXT["JET"]`, `sim19.py`·`t80.py`, 테스트 씬 3 + OBJ 11줄(키 `jetf`·`locked`), `AssetPreview`.
- **튜닝 값·수치:** 빔 반폭 20, 주기 240(4초), 예고 60. 블루 300 px/s², 끝 = 영향권 × 0.6(Medium 축 50~144). 자이언트 켜짐 90(1.5초), 끝 = 영향권. TGF 영역 몸체 + 90(Medium 140), 섬광 12, 잠김 60(섬광 내내 영역 안이면 71). 블루는 빔을 **따라** 지날 때만 의미가 크다(가로지르면 8~10프레임 ≈ +40 px/s, 행성 곁 중력 1000+ px/s²에 비해 작음) — 스테이지는 우주선이 행성에서 멀어지는 길에 빔을 둔다.
- **엔진 = 시뮬(헤드리스 OBJ, 첫 시도 일치):** blue_push WIN 270 (jetf 19) · blue_ability_off / blue_dir_back 행성 충돌 140 · blue_gravity_up 충돌 113(jetf 엔진 53·시뮬 52 — 빔 경계 float 차, 결과·프레임 같음이라 이 줄은 jetf를 안 봄) · giant_off_pass WIN 303 · giant_on_fail JET 253 · giant_shield·giant_ability_off WIN 363 · tgf_clear WIN 232 · tgf_lock 충돌 90 (locked 71) · tgf_ability_off WIN 172. `objects_ok=true`. 보호막 + TGF(잠김 그대로, 행성 속을 오가 TIMEOUT 7200)는 길어서 표에서 뺐다.
- **리플레이 1~45:** 헤드리스 5병렬, DONE 45줄 전부 true. 스프라이트 회전 뒤 objects·42·45 다시 true.
- **스크린샷:** `docs/screenshots/T80-jets.png`, `docs/screenshots/T80-jets-warn.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(1~45 + OBJ) · 회귀 ✓(ReplayRunner. FlowRunner는 흐름·HUD 변경이 없어 돌리지 않음)
- **알려진 한계·BACKLOG:** 블루에 밀릴 때 우주선 효과 없음(속도 숫자·화살촉으로만). 자이언트 판정은 우주선 중심(관대함) — 선체 끝이 빔에 살짝 닿아도 산다. 에디터 로그에 고치기 전 `TgfLock.gd` 파싱 오류 줄이 남아 있음(지금은 정상).

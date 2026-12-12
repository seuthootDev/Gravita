# T118a. 구조 캡슐 + 중력건 (71~75용) 🔍

> PLAN.md T118a + 스펙 `docs/superpowers/specs/2026-12-12-stage61-80-ideas.md` 1·2절이 원본 요구사항이다. T110a·T110b와 같은 방식. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 아군 하나(구조 캡슐 = 선택, 끄는 동안 추진 ×0.75, 저장 `rescued`, 다음 칸 아군 보호)와 적 무기 하나(중력건 = 정해진 선으로 행성에 탄, 닿으면 그 행성 중력 ×1.5/×0.5가 180f, 아이템과 곱). 프레임 정수, 시뮬 sim30 = 엔진, 테스트 씬 리플레이, 새 SVG 추천안 + ASSETS "사람 선택 대기(나중에)", GIMMICKS "구현됨", ReplayRunner 구조 켬 줄, 리플레이 1~70 + objects 그대로.
- **구조 캡슐(`RescueCapsule.gd`, 프리팹 `Rescue_Capsule.tscn`):** export `drift_deg`·`drift_speed`(12 px/s)·`drift_len`(px). 자리 = 시작 자리 + 방향 × speed·frame/60(`sim_time`, 출발 전에도 표류). 표류 거리 ≥ `drift_len`이면 **잃음**(행성에 닿은 것 — 배치에서 끝 = 행성 표면, 사라짐). 중력·충돌·아이템 없음.
  - 잡기: 출발 뒤 프레임 시작 위치(TGF·탄 자리, 탄 판정 다음)와 캡슐 중심 거리 < `RESCUE_HIT`(22)면 끌기 시작(길 위·멈춘 프레임에도). 끄는 동안 추진 가속 ×`RESCUE_THRUST`(0.75)(길 위 속력 추진도). 중력 가속은 그대로. 그림: 캡슐이 우주선 뒤 `RESCUE_TOW`(24px)에 줄로 매달림.
  - 구조 = 끄는 채로 WIN(피날레 경로 모드 진입 포함). `GameState.record_rescue(id)` → `milkyway/stage<n>` 키 `rescued`.
- **구조 보상(아군 보호):** `StageBase.ally_help` = 바로 앞 스테이지(STAGES 순서)를 구조한 적 있음(`GameState.prev_rescued`, 리플레이 모드는 읽지 않고 테스트가 직접 켬). 켜지면: 레이저 **발사 번호 % 3 == 2** 발은 쏘지 않음(포구에 초록 아군 방패 그림), 봉인 잠김 30f·빙결 15f(절반). 발사 번호 = `(frame + posmod(round(phase·60), period)) / period`(시뮬 같은 식).
- **중력건(`Turret.gd` kind 4 `GRAVGUN`, 프리팹 `Turret_Gun.tscn`):** export `gun_up`(true = ×1.5 빨강, false = ×0.5 파랑)·`target`(행성 NodePath). 봉인탄과 같은 탄(예고 30f, 260 px/s, 사거리 = 행성 표면까지). 탄이 사라지는 나이 h = 30 + (18 + 260·a/60 > reach인 첫 a). 효과 = `posmod(나이 − h, period) < GUN_F(180)`(주기 그림과 같음, period ≥ 180 assert). 우주선에 무해(몸체는 HAZARD), 능력 무효 = 안 쏨·효과 없음, 피날레 중 효과 없음. 배율은 `StageBase` 중력 합산에서 아이템 배율과 **곱**.
  - 그림: 몸체 = `turret_shell.svg`(포구 색만 코드, 스펙 5절), 탄 = 빨강/파랑 탄 + 꼬리, 목표 행성 둘레에 색 고리 + 남은 시간 호 + ▲/▼.
- **시뮬 sim30** = sim29 + `lay['rescue']=[dict(p, ang, speed, len)]`·turret kind `'gun'`(`up`, `target` = planets 인덱스)·`run(..., ally=False)`. 출력 `tow_f`(잡은 프레임)·`resc`(끄는 채 WIN)·`gun_f`(건 효과 중 평소 중력 프레임). 새 것이 없으면 sim29와 비트까지 같다(`t118a.py eq`).
- **ReplayRunner:** 스테이지 씬에 구조 캡슐이 있으면 **다음 스테이지**를 `ally_help` 켬으로 기본 해법 ×2(+ 별 해법)를 더 돌려 `<id> ALLY` 줄, all_win·deterministic에 넣음. OBJ 키 `rescued`·`towf`·`gunf`, 테스트 `_run`에 `ally`.
- **moon_titan.svg:** 단원 14 배경 고향 위성(물리 = 위성 등급, 스테이지가 Moon 그림만 바꿔 씀).
- **변경할 파일:** `BodyClass.gd`(구조·건 표) · `Turret.gd` + `Turret_Gun.tscn` · `RescueCapsule.gd` + `Rescue_Capsule.tscn` · `assets/svg/space/rescue_capsule.svg`·`moon_titan.svg`(+ 후보 `_candidates/`) · `Ship_Player.gd`(`tow_mult`) · `StageBase.gd` · `GameState.gd` · `tools/stage_sim/sim30.py`·`t118a.py` · 테스트 씬 `T118a_Rescue.tscn`·`T118a_Gun.tscn` + OBJ 줄(ally = T110a·T110b 씬에 `ally_help` props) · `ReplayRunner.gd` · `AssetPreview`.
- **검증:** checks PASS · `t118a.py eq` fails 0 · `t118a.py obj` = ReplayRunner OBJ · 리플레이 1~70 + objects true · 스크린샷(끌려오는 캡슐·잃는 캡슐·강화된 행성 고리·아군 방패).

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)

## 구현 결과 (마감 시 작성)

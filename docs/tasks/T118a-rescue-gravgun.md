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
- 스크린샷: `docs/screenshots/T118a-rescue.png`(T118a_Rescue 프레임 60: 표류 캡슐 + "!" 말풍선 + 남은 표류 점선 + 잃는 자리 × + 잡는 원), `T118a-tow.png`(프레임 130: 우주선 뒤에 줄로 끌려옴), `T118a-gun.png`(T118a_Gun 프레임 115: 강화된 행성의 빨간 고리 + 남은 시간 호 + ▲ 셋), `T118a-ally.png`(T110a_Laser 출발 480·ally: 셋째 발 창에 포구 초록 육각 방패, 빔 없음).
- **끄는 거리:** 스펙 24px → 48px. 24·34px에서는 캡슐(R≈14 + 테)이 선체 꼬리(중심 뒤 약 25px)에 붙어 "붙은 장식"처럼 보이고 줄이 안 보였다. 48px + 줄을 꼬리(뒤 22px)에 이으면 "끌려온다"가 읽힌다. 그림만이라 시뮬과 무관.
- **잃는 규칙:** 행성 충돌 판정 vs 고정 `drift_len` → `drift_len`. 표류는 중력을 안 받는 직선이라 결과가 같고, 끝을 ×로 미리 보여 줘 "언제 잃는지"가 준비 단계에서 읽힌다. 배치에서 끝 = 행성 표면으로 맞춘다.
- **아군 보호 그림:** 막힌 발 = 포구 초록 방패(빔 없음) vs 우주선 둘레 방패 → 포구. 우주선 쪽이면 보호막 아이템과 헷갈리고, 포구에서 막으면 "이번 발은 안 온다"가 예고 1초 동안 보인다. 11px은 작아 15px로 키움.
- **중력건 효과 표시:** 행성 둘레 색 고리 + 남은 시간 호 + ▲/▼ vs `ItemMark` 재사용 → 코드 고리. ItemMark는 플레이어가 건 아이템 표시라 같은 그림이면 "내가 건 것"으로 읽힌다. 색(빨강/파랑)은 아이템 색과 같게 둬 배율 뜻은 같다.
- 에셋 A/B: ASSETS "사람 선택 대기(나중에)" [T118a] 줄.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. `RescueCapsule.gd` + `Rescue_Capsule.tscn`, `Turret.gd` kind `GRAVGUN` + `Turret_Gun.tscn`(+ `ally_blocked`·`shot_no`, 그림), `StageBase`(`_apply_rescue`·`_gun_mult`·`ally_help`·`_record_rescue`, 카운터 `tow_frame`·`gun_frames`·`rescued`), `Ship.tow_mult`, `GameState.is_rescued/prev_rescued/record_rescue`, `BodyClass` 구조·건 표, `sim30.py`·`t118a.py`, 테스트 씬 2 + OBJ 14줄, ReplayRunner `ALLY` 줄, SVG 2 + 후보 2, `AssetPreview`, GIMMICKS PNG 2.
- **튜닝 값:** 건 = 봉인탄 탄(예고 30·260 px/s) + `GUN_F` 180, ×1.5/×0.5, period ≥ 180(테스트 480). 구조 = 표류 12 px/s, 잡음 22, 추진 ×0.75, 끄는 그림 48px. 아군 = 레이저 번호 %3==2, 봉인 30·빙결 15.
- **엔진 = 시뮬(헤드리스 OBJ, 첫 시도 일치):** rescue_pick WIN 179(towf 91, rescued) · rescue_late_pick WIN 299(212) · rescue_miss WIN 376 · rescue_lost WIN 176 · gun_up_bend WIN 211(gunf 141) · gun_ability_off MAP_OUT 303 · gun_down MAP_OUT 291 · gun_window_missed MAP_OUT 543(gunf 10) · gun_item_down MAP_OUT 295 · ally_laser_third_off LASER 566 · ally_laser_third WIN 677 · ally_laser_first LASER 86 · ally_shell_half WIN 171(locked 30) · ally_freeze_half WIN 287(frozen 15).
- **sim30 = sim29:** `t118a.py eq 0 20` 85배치 27,878입력 · `eq 1 30` 95배치 31,998입력 fails 0(T110a·T110b 표 포함).
- **리플레이 1~70 + objects:** 헤드리스 전체 DONE 모두 true(all_win·deterministic·idle_fails·all_star·base_no_star·items·objects_ok, OBJ 135줄). 끄는 거리·아군 방패 크기를 바꾼 뒤의 화면은 `T118a-tow.png`(48px)만 새로 찍음 — `T118a-ally.png`는 키우기 전 11px 방패
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(테스트 씬) · 회귀 ✓
- **알려진 한계:** ALLY 줄은 앞 칸에 캡슐이 있는 스테이지(72~)가 생겨야 실제로 돈다(지금은 OBJ ally 줄로만 확인). 구조 보상 아군 그림은 막힌 레이저 발·짧아진 잠김 호뿐(HUD 아군 표시 없음 — 72 만들 때 화면에서 판단). 캡슐은 한 번에 하나만 끈다. 중력건 목표는 행성(planets)만(블랙홀·태양 목표는 시뮬 미지원).

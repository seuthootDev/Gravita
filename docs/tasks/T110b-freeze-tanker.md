# T110b. 빙결탄 + 아군 급유선 (66~70용) 🔍

> PLAN.md T110b + 스펙 `docs/superpowers/specs/2026-12-12-stage61-80-ideas.md` 1·2절이 원본 요구사항이다. T110a(`docs/tasks/T110a-turrets.md`)와 같은 방식. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 적 무기 하나(빙결탄 = 맞으면 우주선이 30f 그 자리에 멈춤, 세계는 돎)와 아군 하나(급유선 = 주기 300f로 초록 연료 캡슐을 쏨, 닿으면 연료 + 지급량 25%, 상한 지급량). 정해진 선만, 프레임 정수, 시뮬 sim29 = 엔진, 테스트 씬 리플레이, SVG 추천안 + ASSETS "사람 선택 대기(나중에)", GIMMICKS "구현됨", 리플레이 1~65 + objects 그대로.
- **노드:** `Turret.gd`에 종류 둘 더함 → `Kind { LASER, SHELL, FREEZE, TANKER }`, 프리팹 `Turret_Freeze.tscn`(kind 2)·`Ally_Tanker.tscn`(kind 3). 탄 셋(봉인·빙결·캡슐)은 같은 식(`shell_dist`/`shell_hits`)을 쓰고 종류마다 속도·맞음 반경만 다르다.
  - **빙결탄(적):** 봉인탄과 같음(예고 30f, 260 px/s, 맞음 14, 몸체 HAZARD, 능력 무효 = 안 쏨, 보호막 READY면 대신 깨짐). 효과 = `freeze_until = frame + FREEZE_F(30)`.
  - **급유선(아군):** 주기 `TANKER_PERIOD_F` 300, 예고 30f(초록 포구 반짝임), 캡슐 `CAPSULE_SPEED` 180 px/s(봉인탄보다 느림 = 잡으러 가는 것), 맞음 `CAPSULE_HIT` 24(잡기 쉬움), 효과 = 연료 + `fuel_max × CAPSULE_RATIO(0.25)`, 상한 fuel_max. **몸체 충돌 없음, 아이템 대상 아님(아군), 보호막 무관.** 맵 가장자리에 둔다.
  - 탄 하나만 살아 있게: `reach − 18 < 속도 × (period − 30)/60`(엔진 경고, 시뮬 assert).
- **멈춤 규칙(엔진·시뮬 같은 순서):** 프레임 시작 위치로 TGF → 탄(포대 트리 순서대로 봉인·빙결·캡슐) 판정 → `frozen = frame < freeze_until`. 멈춘 프레임은 **이동 단계 전체를 건너뜀**: 중력·바람·FRB·추진·연료·`sim_step`/`ride_step`·피날레 진입·접촉 오브젝트(반사판·정거장·길 입구)·능력 영역(서리·자기장·열·구름·요정). 그대로 도는 것: 세계(`sim_tick`), TGF 잠김 시간, 보호막, 위험물(소행성·레이저·SGR·코로나·포대 몸체·행성), 맵 밖, Goal·별(Area), 웜홀 쿨다운. 위치·속도·방향은 저장된 그대로라 풀리면 같은 속도로 다시 감.
  - 카운터: `freeze_hits`(빙결 맞은 수, 보호막 제외)·`frozen_frames`(멈춘 프레임)·`capsule_hits`(잡은 캡슐). 시뮬 `frz_n`·`frz_f`·`cap_n`. 바람·블루 빔 프레임 카운터는 멈춘 프레임에 세지 않는다(엔진은 이동 단계에서 셈).
  - 피날레 진입 뒤 쏘지 않음(포대 공통).
- **그림:** 빙결 = 흰-연청 육각 결정 탄 + 꼬리, 포구 연청. 우주선이 멈춘 동안 `IceShell.gd`(우주선 자식) = 연청 육각 껍질 + 남은 시간 호(TgfLock 모양 따라감), 불꽃 끔. 캡슐 = 초록 알약 + 흰 십자 없이 연료 방울 점, 꼬리. 급유선 몸체 = `ally_tanker.svg`(초록-흰 아군 배, 둥근 천체·육각 포대와 다른 실루엣). 빙결 포대 몸체 = `turret_freeze.svg`(T110a 육각 받침 + 연청 포신).
- **변경할 파일:** `BodyClass.gd`(빙결·급유 표) · `Turret.gd` + 프리팹 2 · `assets/svg/space/turret_freeze.svg`·`ally_tanker.svg` · `Ship_Player.gd`(`show_freeze`) + `scenes/objects/ship/IceShell.gd` · `StageBase.gd`(`_apply_shells` 종류별, 멈춘 프레임 분기, 카운터) · `tools/stage_sim/sim29.py`(sim28 + kind 2·3) · `t110b.py [eq|obj]` · 테스트 씬 `T110b_Freeze.tscn`·`T110b_Tanker.tscn` + `ReplayRunner.OBJECT_TESTS`(키 `freezes`·`frozen`·`caps`) · `AssetPreview`.
- **검증 방법:** checks PASS · `t110b.py eq` fails 0(새 종류 없으면 sim28과 비트까지 같음, T110a 표 포함) · `t110b.py obj` = ReplayRunner OBJ · 리플레이 1~65 + objects true · 스크린샷(빙결 탄 비행·멈춘 우주선 껍질·캡슐·급유선).

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: `docs/screenshots/T110b-freeze.png`(T110b_Freeze 출발 30, 멈춘 지 8프레임: 얼음 껍질 + 남은 멈춤 호, 왼쪽 아래 빙결 포대·오른쪽 레이저 포대), `docs/screenshots/T110b-tanker.png`(T110b_Tanker 프레임 82: 연료 0%인 우주선 앞으로 캡슐이 올라옴, 잡는 원 24·초록 점선).
- **멈춤 = 이동 단계 전체를 건너뜀** vs (가) 위치만 고정하고 중력·속도는 계속 쌓음 → 추천 전체 건너뜀. 스펙 "위치·속도 저장, 풀리면 같은 속도·방향"과 같고, (가)는 풀리는 순간 쌓인 속도로 튀어 읽히지 않는다. 위험물은 계속 봐서 "멈춘 자리가 빔 위면 실패"(68 판단 ②)가 된다.
- **멈춤 그림:** 연청 육각 껍질 + 연청 호 vs TGF 잠김 고리 재사용 → 껍질. 잠김(추진만 막힘)과 멈춤(아예 서 있음)은 다른 효과라 같은 그림이면 헷갈린다. 불꽃은 끔.
- **캡슐 속도·반경:** 180 px/s·24 vs 봉인탄과 같은 260·14 → 180·24. 캡슐은 잡으러 가는 것이라 느리고 넉넉해야 "때·자리에 맞춰 길을 낸다"가 운이 아니다. 판정 원을 옅게 그려 닿는 범위가 보인다.
- **급유선 충돌:** 없음(아군) vs 포대처럼 HAZARD → 없음. 돕는 배에 부딪혀 죽는 건 규칙이 하나 더 늘 뿐이고, 맵 가장자리에 두므로 길과 겹칠 일이 적다. 아이템도 안 먹는다(능력 무효로 아군을 끄는 건 의미 없음).
- 몸체 에셋: A/B 비교는 ASSETS "사람 선택 대기(나중에)" [T110b] 줄. 테스트 씬의 급유선은 y 640이라 반쯤 화면 밖(테스트 배치만, 스테이지에서는 안쪽 가장자리에 둠).

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. `Turret.gd` kind `FREEZE`·`TANKER` + 프리팹 `Turret_Freeze`·`Ally_Tanker`, SVG 2 + 후보 2(`_candidates/`), `BodyClass` 빙결·급유 표, `StageBase`(`_apply_shells` 종류별, 멈춘 프레임 분기, 카운터 3), `Ship.show_freeze` + `IceShell.gd`, `sim29.py`·`t110b.py`, 테스트 씬 2 + OBJ 8줄(키 `freezes`·`frozen`·`caps`), `AssetPreview`, GIMMICKS PNG 2.
- **튜닝 값:** 빙결 30f(봉인탄과 같은 예고 30·260 px/s·맞음 14·주기 240). 급유선 주기 300·예고 30·캡슐 180 px/s·잡음 24·지급량 25%. 사거리 상한 = 18 + 속도 × (period − 30)/60(급유선 300이면 828).
- **엔진 = 시뮬(헤드리스 OBJ, 첫 시도 일치):** freeze_hit WIN 302(freezes 1, frozen 30) · freeze_dodge WIN 242 · freeze_shield·freeze_ability_off WIN 272 · freeze_late_laser LASER 236(안 맞으면 같은 출발이 빔 전에 지남 — "시간을 잃음") · freeze_dodge_laser WIN 242 · cap_catch WIN 205(caps 1, 출발 뒤 185) · cap_miss WIN 198(출발 0, 뒤 198). T110a 10줄 그대로.
- **sim29 = sim28:** `t110b.py eq 0 30` 87배치 31,864입력 fails 0(T110a 레이저·봉인탄 표 포함).
- **리플레이 1~65 + objects:** 헤드리스 전체 DONE 모두 true(all_win·deterministic·idle_fails·all_star·base_no_star·items·objects_ok).
- **스크린샷:** `docs/screenshots/T110b-freeze.png`, `docs/screenshots/T110b-tanker.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(테스트 씬) · 회귀 ✓
- **알려진 한계:** 구조 보상(빙결 15f)은 T118a. 시뮬은 Goal·웜홀을 거리로, 엔진은 Area 진입으로 보므로 멈춘 우주선이 그 안에 서 있는 배치는 어긋날 수 있다(멈추기 전에 이미 닿았어야 해서 실제로는 안 생김). 캡슐·빙결탄이 천체를 지나는지 검사 없음(배치 규칙 = 포대와 같음).

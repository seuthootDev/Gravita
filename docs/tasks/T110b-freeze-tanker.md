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
- (마감 때)

## 구현 결과 (마감 시 작성)
- (마감 때)

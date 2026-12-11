# T110a. 레이저 포대 + 추진 봉인탄 (61~65용) 🔍

> PLAN.md T110a + 스펙 `docs/superpowers/specs/2026-12-12-stage61-80-ideas.md` 1·2절이 원본 요구사항이다. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 적 무기 둘 — 레이저 포대(빔에 닿으면 실패 `LASER`)와 추진 봉인탄(맞으면 추진 60f 잠김 = TGF 잠김 재사용). 정해진 선만, `sim_time`/프레임 정수, 시뮬(sim28) = 엔진, 테스트 씬 리플레이, SVG 추천안 + ASSETS "사람 선택 대기(나중에)", GIMMICKS "구현됨", 리플레이 1~60 + objects 그대로.
- **노드 하나, 종류 둘:** `Turret.gd`(Node2D, 그룹 `turret`·`item_target`·`sim_mover`) + 프리팹 `Turret_Laser.tscn`(kind 0)·`Turret_Shell.tscn`(kind 1). export `kind`·`aim_deg`(0 = 오른쪽, 노드 rotation은 안 씀)·`reach`(빔 끝 / 탄 사거리, 포대 중심에서 px)·`period_frames`(240)·`phase_seconds`. 중력 없음.
- **수치(BodyClass 포대 표 한 곳, sim28 상단과 같게):** `TURRET_BODY` 18(그림 반경). 나이 `g = posmod(frame + round(phase·60), period)`.
  - **레이저:** `g < LASER_WARN_F`(60) = 예고(가는 조준선 깜빡임), `60 ≤ g < 60 + LASER_ON_F`(30) = 발사. 판정(적분 뒤 `_apply_hazards`, 우주선 **중심**): 축 거리 `TURRET_BODY ≤ along < reach`, `|옆| < LASER_HALF_W`(10) → `LASER`(보호막이 막음, 겹친 동안 무적 연장). 빔 그림자 계산 없음 — 빔이 천체를 가로지르지 않게 둔다(배치 규칙).
  - **봉인탄:** `g < SHELL_WARN_F`(30) = 포구 반짝임, `g = 30`에 발사. 비행 나이 `a = g − 30`, 자리 = 포대 + 방향 × (`TURRET_BODY + SHELL_SPEED·a·DT`), SHELL_SPEED 260, 살아 있음 = 그 거리 ≤ `reach`. 탄 번호 = `(frame + 위상) div period`. 판정(**프레임 시작 위치**, TGF와 같은 자리 = 적분 전): 중심 거리 < `SHELL_HIT`(14) → 그 탄 사라짐(번호 기억) + `tgf_lock_until = frame + SEAL_LOCK_F`(60 = TGF_LOCK_F). 보호막 READY면 잠김 대신 보호막이 깨짐(BROKEN, 통과 창 그대로). 길 위에서도 맞는다(TGF와 다름 — 탄은 날아와 닿는 점이라 길 위도 같게 보이는 게 맞음). 사거리 = "천체에 닿으면 사라짐"을 대신한다: 배치 때 `reach`를 천체 앞에서 끊는다(그림자·탄 충돌 계산 없음). 탄 하나만 살아 있게 `reach − 18 < SHELL_SPEED·(period − 30)/60`(엔진은 `push_warning`, 시뮬은 assert).
  - **포대 몸체:** 선체 캡슐 축 거리 < `TURRET_BODY·0.85 + 5`(코로나와 같은 기하 판정, Area 없음 → 시뮬과 같은 프레임) → `HAZARD`(보호막이 막음).
  - **능력 무효(`is_ability_object`)** = 그 포대가 쏘지 않음(예고·빔·탄 모두 없음, 몸체 충돌은 그대로). 중력 아이템은 안 먹음(중력원 아님 → `item_fits`가 이미 거절).
  - **피날레:** `stage.finale_active`면 쏘지 않음(빔·날던 탄 사라짐). 시뮬은 `infin`.
- **변경할 파일:**
  - `scenes/core/BodyClass.gd` — 포대 표. `scenes/core/GameState.gd` — `FAIL_TEXT["LASER"]`.
  - `scenes/objects/space_objects/Turret.gd`·`Turret_Laser.tscn`·`Turret_Shell.tscn` — 판정 함수(`laser_hits`·`shell_at`·`body_hits`), 그림 `_draw`(조준 점선·예고·빔·탄·포구), 몸체 Sprite2D가 `aim_deg`로 돎.
  - `assets/svg/objects/turret_laser.svg`·`turret_shell.svg` — 몸체(같은 육각 받침, 포신·포구 색만 다름).
  - `scenes/stages/StageBase.gd` — `_apply_shells`(TGF 옆), `_apply_hazards`·`_update_shield` 레이저·몸체, `SHIELD_BLOCKS` `LASER`, 테스트용 `seal_hits`.
  - `tools/stage_sim/sim28.py`(= sim27 + `lay['turret']` 목록, 결과 15 = `LASER`, 출력 `seal_n`) + `t110a.py [eq|obj]`(포대 없으면 sim27과 비트까지 같음 · 테스트 표).
  - `scenes/tests/objects/T110a_Laser.tscn`·`T110a_Shell.tscn` + `ReplayRunner.OBJECT_TESTS`(키 `seals`) · `AssetPreview`에 두 SVG.
- **검증 방법:** checks PASS, `t110a.py eq` fails 0, `t110a.py obj` = ReplayRunner OBJ(결과·프레임·`locked`·`seals`), objects_ok=true, 리플레이 1~60 true. 스크린샷: 예고·발사 빔·날아가는 탄·잠김 고리.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: `docs/screenshots/T110a-turrets.png`(임시 진열 씬을 프레임 75에 멈춤: 왼쪽부터 레이저 발사 · 레이저 예고 · 봉인탄 비행 · 봉인탄 포구 반짝임(아이템 바에 일부 가림) · 오른쪽 능력 무효 레이저(회색), 오른쪽 위 = 몸체 후보 A 위 줄 / B 아래 줄), `docs/screenshots/T110a-seal-lock.png`(T110a_Shell 프레임 95: 탄에 맞아 잠김 고리, 불꽃 꺼짐, 탄 사라짐).
- 몸체: A 육각 받침 / B 둥근 돔 → **A**. 둥근 몸체는 이 게임에서 "크기 = 중력"인 천체로 읽힌다. 육각은 중력 없는 구조물로 읽히고 24px에서도 포신 방향이 보인다. B는 `_candidates/`(ASSETS "사람 선택 대기").
- 빔 굵기: 판정 폭(±10) 그대로 옅은 바깥 띠 + 8px 빨강 + 3px 흰 핵 → 닿는 범위가 그림 폭과 같다. 대안(가는 선 하나)은 판정보다 얇아 "안 닿았는데 죽음"으로 보인다.
- 정해진 선: 늘 옅은 점선 + 끝 눈금(준비 단계부터 길·사거리가 보임, "운으로 죽지 않음"). 대안(예고 때만 선)은 탄 길이 처음엔 안 보여 버림.
- 레이저 예고 = 가는 빨간 선이 점점 빨리 깜빡임 + 포구 점이 부풂(신호 하나). 봉인탄 예고 = 포구 흰 고리가 부풂. 탄 = 청회 원 + 흰 테(TGF 색) + 꼬리 — 레이저(빨강)와 색으로 갈림.
- 잠김 그림은 TGF 그대로(`TgfLock`) → 같은 효과 = 같은 그림, 따로 배울 것 없음.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. `Turret.gd` + 프리팹 2, SVG 2(+ 후보 2), `BodyClass` 포대 표, `FAIL_TEXT["LASER"]`, `StageBase`(`_apply_shells`, `_apply_hazards`·`_update_shield` 포대, `SHIELD_BLOCKS` LASER, `seal_hits`), `sim28.py`·`t110a.py`, 테스트 씬 2 + OBJ 10줄(키 `seals`), `AssetPreview`, GIMMICKS PNG 2.
- **튜닝 값:** 주기 240, 레이저 예고 60·발사 30·반폭 10, 탄 예고 30·260 px/s·맞음 14·잠김 60, 몸체 18(충돌 18×0.85 + 5). 봉인탄 사거리 상한 = 18 + 260 × (period − 30)/60(240이면 928).
- **엔진 = 시뮬(헤드리스 OBJ, 둘째 시도 일치):** laser_off_pass WIN 257 · laser_on_fail LASER 86 · laser_shield·laser_ability_off WIN 197 · laser_body_hit HAZARD 140 · laser_finale_stops WIN 197(arrived) · shell_hit_lock WIN 178(locked 60, seals 1) · shell_dodge WIN 264 · shell_shield·shell_ability_off WIN 164. 첫 시도는 정수 좌표 동률 둘(우주선 x 490.0이 빔 경계, Goal 거리 44.0)로 1프레임 어긋남 → 우주선 x 200→201, Goal x 1050→1051(T74 교훈 그대로).
- **sim28 = sim27:** `t110a.py eq 0 30` 77배치 31,724입력 fails 0(포대 없음).
- **리플레이 1~60 + objects:** 헤드리스 전체 DONE 모두 true(약 3분 11초).
- **스크린샷:** `docs/screenshots/T110a-turrets.png`, `docs/screenshots/T110a-seal-lock.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(테스트 씬) · 회귀 ✓
- **알려진 한계:** 봉인탄은 탄 하나만 살아 있음(사거리 상한). 탄이 날아가는 동안 맞는 판정은 프레임 시작 점 하나(상대 속도 < 28px/프레임이면 안 빠짐 — 우주선 상한 410 + 탄 260 = 11px/프레임). 구조 보상(셋째 발 막음·탄 효과 절반)은 T118a.

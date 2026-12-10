# T96c. 피날레 기믹 = 평소 기믹 (엔진) 🔍

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** 피날레 길 기믹을 퍼즐 중에 끄고 진입 때 켜는 `boosters`/`arm_jets`를 없앤다. 진입 뒤 ride는 입력·실패만 무시하고
  `_apply_abilities`의 움직임 효과(서리 감속·자기장/마그네타/지자기 회전·요정 급유·구름 숨김)는 평소처럼 돈다. 시뮬도 같게(sim22), 엔진과 대조.
- **변경할 파일:**
  - `scenes/objects/space_objects/FinaleZone.gd` — `_disarm_jets`·`arm_jets` 삭제, `begin_ride()`(그림 상태만). `boosters`는 ride=false 경로 모드의
    빔 지나는 점으로만 남김(ride에서는 동작 없음). 새 export `finale_path: Array[NodePath]`(동작 없음, C13용 표시).
  - `scenes/stages/StageBase.gd` — `_start_finale`이 `begin_ride()`. `_finale_ride_step`: `_finale_mag_turn` 대신 `_apply_abilities(true)`
    (움직임 효과만: 열·통계 카운터·HEAT 판정 없음). 위치는 평소 프레임처럼 `ship.riding == null`일 때(길에서 내린 프레임 포함).
  - `tools/stage_sim/sim22.py` — sim21 복사 + `lay['fin']['boosters']`는 처음부터 `planets`에 합침(평소 기믹), FBB/FJET/FMAG 특수 처리 삭제,
    진입 뒤(진입 프레임 제외, 길 밖) 서리·회전·요정 급유를 평소 능력 블록에서 돌림(열·카운터·실패는 퍼즐 원소만).
  - `scenes/tests/objects/T91_FinaleMag.tscn` — `boosters` → `finale_path`(이제 퍼즐 중에도 중력·영역·링 작용) + 기대값 다시.
  - 새 테스트 씬 `scenes/tests/objects/T96c_FinaleRide.tscn` — 피날레 길에 얼음 행성·마그네타(SGR 링) → 서리·회전이 피날레에서 돎,
    링은 실패 아님. ReplayRunner에 `finage`(StageBase `_done_age_mark`) 비교 키 추가 → 시뮬 `fin_age`와 일치 확인.
  - `tools/mag_overlap.py`는 이미 `boosters|finale_path`를 둘 다 읽음(변경 없음).
- **접근 방법:** 엔진은 "피날레 = 입력·실패 무시"로 단순화. 50·55 씬은 건드리지 않는다(`boosters`가 이제 무동작이라 피날레 기믹이 퍼즐 중에도
  작용 → 리플레이가 바뀔 수 있음, T96d·T96e가 고침).
- **검증 방법:** checks.sh, `t96c_sim.py`(시뮬 표) = ReplayRunner OBJ 줄(결과·프레임·arrived·finage), 리플레이 1~49·51~54 + objects 그대로,
  50·55 결과 기록, 테스트 씬 피날레 스크린샷.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: `docs/screenshots/T96c-finale-ride.png` (T96c_FinaleRide, 피날레 나이 40 — 우주선이 얼음 서리 영역 안에서 서리 빛, 마그네타 SGR 링이
  퍼지는 중, 두 행성 중력 링이 평소처럼 보임). 테두리·헤일로·겹침·글자 잘림 없음.
- 검토한 대안 → 추천안 → 이유:
  - 피날레에서 `_apply_abilities`를 그대로 부르기 vs `fin` 인자로 움직임 효과만 → **`fin` 인자.** 그대로 부르면 열이 쌓이고 `mgr_frames` 등
    통계가 피날레 프레임까지 세어 시뮬 카운터·테스트 기대값과 어긋난다. 실패는 어차피 `finished`라 무시되지만 열 게이지가 피날레에서 오르는 것도 헷갈린다.
  - 피날레 프레임 번호 `frame + 나이`(옛) vs `frame + 나이 − 1` → **−1.** 진입 프레임에서 이미 `frame += 1` 해서 옛 식은 이동체가 한 프레임을
    건너뛰었다. 지자기 방향·FRB·SGR이 시뮬 f와 같아야 해서 고쳤다(50·55 피날레는 어차피 T96d·T96e가 다시 함).
  - 옛 `boosters` export 지우기 vs 남기기 → **남김(ride에서 무동작).** 50·55 씬이 아직 쓰고 C13이 읽는다. T85 경로 모드의 빔 지나는 점 기능도 유지.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. `FinaleZone`: `_disarm_jets`·`arm_jets` 삭제 → `begin_ride()`, `finale_path` export.
  `StageBase`: `_finale_mag_turn` 삭제, `_apply_abilities(fin, at_frame)`, ride 능력 호출을 평소 프레임 자리(`riding == null`, 길에서 내린 프레임 포함)로.
  `sim22.py`, `t96c_fin.py`, `t91.py` → sim22(결과 같음), 테스트 씬 `T96c_FinaleRide.tscn`, `T91_FinaleMag` `boosters` → `finale_path`,
  ReplayRunner OBJ `fin_ride_*` 3줄 + 키 `finage`.
- **튜닝 값·수치:** 시뮬 = 엔진: fin_ride_frost WIN 72 arrived finage 145(피날레 서리 28프레임, 링 통과 5프레임) · 얼음 능력 무효 WIN 72
  못 닿음 finage 219 · FinaleZone 지움 FAIL(SGR) 108 · fin_mag_arrive 84 · fin_mag_flip 196.
- **리플레이:** stage1~49·51~55 + objects 전부 통과(all_win·deterministic·objects_ok). **Stage 50 FAIL(MAP_OUT) 580**(기본·아이템 해법,
  별 해법은 WIN 347) — 피날레 블루 제트 4개가 퍼즐 중에도 작용해서. T96e가 고친다. Stage 55는 WIN 502(별 526) 그대로지만 피날레 도착 여부는
  T96d가 엔진 하네스로 다시 본다(마그네타 쌍·링이 이제 퍼즐 중에도 켜짐).
- **헤드리스 리플레이 속도:** `--fixed-fps 60`을 붙이면 실시간 동기를 끄고 stage1이 약 2초, stage1~55 + objects 6병렬이 약 1분(옛 약 6분).
- **스크린샷:** `docs/screenshots/T96c-finale-ride.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(50 제외, 예정) · 회귀 ✓
- **알려진 한계·BACKLOG로 보낸 것:** 50·55 씬 `boosters` → `finale_path` 옮기기와 피날레 다시는 T96d·T96e.

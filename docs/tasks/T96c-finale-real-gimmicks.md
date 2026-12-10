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
- 스크린샷: (마감 시)
- 검토한 대안 → 추천안 → 이유:

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:**
- **튜닝 값·수치:**
- **스크린샷:** `docs/screenshots/T96c-finale-ride.png`
- **DoD:**
- **알려진 한계·BACKLOG로 보낸 것:**

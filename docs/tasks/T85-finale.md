# T85. 피날레 구간 (엔진) 🔍

> PLAN.md "T85" 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.
> 입력: 아이디어 문서 `docs/superpowers/specs/2026-12-09-stage41-50-ideas.md` 6절(🅰 50에서 시험), `docs/feedback/ideas-2026-12-08.md` 11절(사람 원칙: 실패할 수 없음, 입력과 상관없이 Goal로, 순수 볼거리).

## 설계 (구현 전에 작성)
- **목표:** Goal 앞 진입 영역에 우주선 중심이 들어온 프레임 = WIN 확정(기록·리플레이 frames). 그 뒤 추진·충돌·맵 밖을 무시하고 정해진 경로로 Goal까지 자동 비행 + 빛·번개·별똥별. 결과 패널은 연출이 끝난 뒤. 스테이지 씬에 `FinaleZone` 노드를 넣을 때만 켜진다.
- **변경할 파일:**
  - `scenes/objects/space_objects/FinaleZone.gd` + `.tscn`(새) — 진입 판정 원, 경로 조절점, 경로 샘플(Catmull-Rom = 은하수 길과 같은 식), 볼거리 `_draw`.
  - `scenes/stages/StageBase.gd` — `_check_finale()`(ship_contact 다음, 능력·위험·맵 밖 전) → `_start_finale()`: `finished = true` + 기록(`record_clear`·플레이 시간) + `finale_active`. `_physics_process`에서 finished여도 피날레 중이면 `_finale_step()`(우주선을 경로로 옮김, 이동체는 계속 돎). 끝나면 `stage_cleared` emit. `frame`은 진입 프레임에서 멈춘다(리플레이 frames = 진입 프레임).
  - `scenes/tests/objects/T85_Finale.tscn`(새) + `ReplayRunner.OBJECT_TESTS` 3줄: 진입 WIN 프레임 / 진입 뒤 계속 꾹 + 경로 위 위험물(그대로 WIN, 같은 프레임, 같은 연료) / 피날레 노드 지움(진입 프레임에 안 끝남 = 보통 Goal 도착 프레임이 다름).
- **접근 방법:**
  - 진입 = 우주선 **중심** 거리 < `radius`(Goal처럼 Reach를 더하지 않음, 그려진 원 = 판정). 기하 판정이라 Area 지연이 없다(은하수 길 입구와 같은 자리).
  - 경로 = [진입 순간 우주선 위치] + `points`(노드 기준 오프셋) + Goal 위치. 속력 = 진입 속력에서 `FINALE_SPEED`(720 px/s)까지 `FINALE_RAMP` 프레임 동안 올리고, 끝에 도착하면 Goal 섬광 `FINALE_HOLD` 프레임 뒤 결과 패널.
  - 별 판정: `collect_star`는 `finished`면 무시 → 진입 전까지만. 추진 입력은 `_finale_step`이 아예 안 읽는다(연료 그대로, 부스터는 연출로 켬).
  - 볼거리(모두 `_draw`, 진입 뒤 프레임 수 `age`만으로 결정적): 경로 빛줄기(지나간 만큼 차오름), 조절점마다 지날 때 터지는 빛 고리, 경로 양옆 번개(프레임 해시로 지그재그), 화면을 가로지르는 별똥별. 진입 전에는 진입 원만 옅게 숨 쉰다(어디가 "끝"인지 보이게).
  - 바람대·블루 제트 재사용(PLAN): 테스트 씬에 경로 옆 장식 `WindBelt`를 하나 둔다 — 피날레 중엔 물리가 없으니 그림만 함께 돈다. Stage 50(T86)에서 실제 배치.
- **검증 방법:** `bash loop/checks.sh`, 헤드리스 리플레이 1~49 + objects(objects_ok·all_win true), 에디터로 테스트 씬 실행해 진입 전/중/결과 패널 스크린샷 3장 이상 직접 보기, 로그 에러 0.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: (마감 때)
- 검토한 대안 → 추천안 → 이유: (마감 때)

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:**
- **튜닝 값·수치:**
- **스크린샷:**
- **DoD:**
- **알려진 한계·BACKLOG로 보낸 것:**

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
  - 경로 = [진입 순간 우주선 위치] + `points`(노드 기준 오프셋) + Goal 위치. 속력 = 진입 속력에서 `FINALE_SPEED`(720 px/s)까지 `FINALE_ACCEL`로 올리고, 끝에 도착하면 Goal 섬광 `FINALE_HOLD` 프레임 뒤 결과 패널.
  - 별 판정: `collect_star`는 `finished`면 무시 → 진입 전까지만. 추진 입력은 `_finale_step`이 아예 안 읽는다(연료 그대로, 부스터는 연출로 켬).
  - 볼거리(모두 `_draw`, 진입 뒤 프레임 수 `age`만으로 결정적): 경로 빛줄기(지나간 만큼 차오름), 조절점마다 지날 때 터지는 빛 고리, 경로 양옆 번개(프레임 해시로 지그재그), 화면을 가로지르는 별똥별. 진입 전에는 진입 원만 옅게 숨 쉰다(어디가 "끝"인지 보이게).
  - 바람대·블루 제트 재사용(PLAN): 피날레 중엔 물리가 없으니 경로 옆에 장식으로 두면 그림만 함께 돈다 → Stage 50(T86)에서 배치(테스트 씬엔 안 넣음, 진입 전 길에 영향이 없게).
- **검증 방법:** `bash loop/checks.sh`, 헤드리스 리플레이 1~49 + objects(objects_ok·all_win true), 에디터로 테스트 씬 실행해 진입 전/중/결과 패널 스크린샷 3장 이상 직접 보기, 로그 에러 0.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷(테스트 씬 `T85_Finale`, 진입 뒤 프레임 = age): [진입 전 문](../screenshots/T85-01-gate.png) · [age 8 진입](../screenshots/T85-02-entry.png) · [age 60 비행](../screenshots/T85-03-flight.png) · [age 112 Goal 도착](../screenshots/T85-04-goal.png) · [결과 패널](../screenshots/T85-05-result.png). 짧은 영상 대신 age 8·32·58·60·112·결과를 차례로 멈춰 찍어 봤다.
- 빛줄기: 선분마다 따로 그림 → 이음매가 겹쳐 줄무늬 → **층마다 `draw_polyline_colors` 하나**(꼭짓점 색으로 옅어짐). 이유: 반투명이 한 번만 칠해져 매끈하다.
- 조절점 빛 고리: 반경 200까지 + 안쪽에서 뻗는 살 → 바퀴처럼 보여 어지러움 → **반경 ~120, 살은 고리 바깥 짧은 불티 8개**.
- 진입 섬광·Goal 섬광의 반투명 채움 원: 어두운 배경에서 회색·갈색 원판으로 보임 → **채움 없이 고리 두 겹**.
- 번개: 옅은 회색으로 묻힘 → 파란 넓은 빛 + 중간 파랑 + 흰 심 3겹, 끝에 작은 섬광. 또렷해짐.
- 별똥별: 결과 패널이 뜨는 순간 남은 것이 멈춘 채 남음 → **도착 뒤 (HOLD − 수명)까지만 만든다**(패널 전에 모두 사라짐).
- 진입 문(진입 전): 옅은 금색 점선 원 + 안쪽 흰 고리·반짝임, 숨 쉬듯 밝아짐. 어디가 "끝"인지 보이되 Goal(초록)과 헷갈리지 않는 색. → 그대로.
- 경로가 별을 지나도 별은 안 먹는다(규칙대로). Stage 50에서는 경로를 별에서 떨어뜨린다(아래 한계).

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** `FinaleZone`(.gd/.tscn, z −1, 그룹 `finale_zone`·`sim_mover`) · `StageBase`(`finale`·`finale_active`·`finale_started` 시그널, `_start_finale`·`_finale_step`, 진입 판정은 ship_contact 다음) · `Ship_Player.set_booster` · `BodyClass` `FINALE_*` · 테스트 씬 `scenes/tests/objects/T85_Finale.tscn` · `ReplayRunner.OBJECT_TESTS` 3줄 + 키 `star`(기대 별).
- **튜닝 값·수치:** 진입 = 중심 거리 < `radius`(테스트 48). 속력 = max(진입 속력, 160) → 720 px/s(가속 900). 도착 뒤 50프레임 섬광 → `stage_cleared`. 테스트 경로 ≈ 1.6초. OBJ: `finale_entry_win` WIN@116(방치, 손 계산 x > 472 = 86걸음), `finale_ignores_input_hazard` WIN@95(꾹 + 행성을 경로 위 (920,300)로), `finale_removed` MAP_OUT@354.
- **리플레이 의미:** `frames` = 진입 프레임(진입 프레임 처리 뒤 frame++ 하고 멈춤 — Goal Area WIN과 같은 셈). 연료·별 = 진입 순간 값. `record_clear`·플레이 시간도 진입 순간(연출 중 R·Esc여도 클리어 유지).
- **스크린샷:** 위 5장, 대표 = `docs/screenshots/T85-03-flight.png`.
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(OBJ 3) · 회귀 ✓(1~49 + objects, DONE 50줄 모두 true)
- **알려진 한계·BACKLOG로 보낸 것:** 경로 모양은 스테이지가 `points`로 손으로 정한다(자기 교차·별 위 통과를 막는 검사 없음 — T86에서 눈으로). 바람대·블루 제트 "재사용"은 테스트 씬에 안 넣었다(피날레 중엔 물리가 없어 장식으로만 쓰면 됨 — T86 배치). 큰 맵은 StageCamera가 우주선을 따라가 그대로 되지만 화면으로는 T86에서 처음 본다. FlowRunner는 안 돌림(피날레 없는 스테이지 코드 경로 그대로, T86 수용 기준에 있음).

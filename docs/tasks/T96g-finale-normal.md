# T96g. 피날레 규칙 바꿈 (엔진) + 50·55 다시 확인 🔍

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** 진짜 물리 피날레(`FinaleZone.ride = true`)에서 입력 무시·실패 무시·게이트 WIN 확정을 없앤다. 피날레 = 손 안 대도 굴러가게
  설계한 평소 구간. 승리는 Goal에 닿을 때만(평소 `win()`, Reach Area). 시뮬도 같게(sim24), 50·55에서 입력 없이 Goal ≥ 90%를 잰다.
- **게이트에 남기는 것(판단):** 진입 판정 원은 남기되 하는 일은 **속도 상한 풀기(`ride_max_speed` 900)**와 `finale_started` 신호·
  `finale_active`(테스트 OBJ `arrived`·`finage`)뿐. 이유: 50·55 피날레 무대는 상한 900으로 설계됐다(상한 410이면 마그네타 쌍·블루 제트
  가속을 못 받아 무대를 다시 짜야 함 — 퍼즐 그대로 원칙). `ride_max_frames`(시간 끝 = 실패 없음 결과)는 없앤다(평소 비행엔 시간 제한 없음).
  C13 `finale_path`(겹침 검사에서 피날레 기믹 빼기)는 그대로. 경로 모드(ride = false, T85 테스트 씬만)는 옛 연출 그대로 둔다(스테이지에 안 씀).
- **변경할 파일:**
  - `scenes/stages/StageBase.gd` — ride 진입이면 `_enter_ride_finale()`(상한 풀기·`begin_ride`·신호, `finished` 안 함, 그 프레임도 평소대로
    접촉·능력·위험·맵 밖 판정). `_finale_ride_step` 삭제. `win()`/`game_over()`에서 피날레 중이면 `finale_arrived`·`_done_age_mark`(= 진입
    프레임부터 결과 프레임까지) 기록. 진입 프레임 return은 경로 모드만.
  - `scenes/objects/space_objects/FinaleZone.gd` — 주석·`ride_max_frames` 삭제.
  - `tools/stage_sim/sim24.py` — sim23 복사 + 진입 뒤에도 추진·잠김·열·카운터·별·실패·Goal 평소대로, 진입은 상한(길 위 포함)만.
    `tools/stage_sim/t96g.py` — `eq`(피날레 없는 배치 sim23 = sim24) · `obj`(테스트 씬 기대값) · `s50`·`s55`(입력 없이 Goal 비율).
  - `ReplayRunner.gd` OBJ 피날레 줄(T91_FinaleMag·T96c_FinaleRide) 기대값 다시 + 새 줄(피날레 안 입력이 먹힘).
  - 문서: ARCHITECTURE 피날레 절·시뮬 줄, RULES 피날레 줄, PLAN 피날레 절, stage50·55 (비율·탈출 길 한 줄).
- **"입력 없이 Goal" 재는 법:** 퍼즐 계획 표 전체(55 = t96y L × N1 × D2 × N2, 50 = t86c L × 계획)를 sim24로 한 번 → 피날레에 들어간
  원소(`fin_f ≥ 0`)만 추진을 진입 프레임에서 자르고(B = min(B, fin_f)) 다시 → Goal(res 1) 비율. 지름길(아이템) 표도 따로.
- **검증:** checks.sh, `t96g eq`, `t96g obj` = ReplayRunner OBJ, 리플레이 1~55 + objects, FlowRunner(50 → 피날레 → 다음 단원), 스크린샷.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: **[대표: 55 새 피날레 무대(자기장 행성 쌍)](../screenshots/T96g-stage55-finale.png)** · [50 피날레 길 입구 옮김](../screenshots/T96g-stage50-finale.png). 테두리·겹침·글자 잘림 없음.
  50의 피날레 길은 새 입구 (1230,206)에서 둘째 점 (1215,245)로 잠깐 왼쪽 아래로 꺾였다 오른쪽으로 간다(작은 갈고리) — 문 안이라 읽기에 문제없어 둠.
- 게이트에 남길 것: ① 속도 상한 풀기 유지 / ② 상한도 410 그대로 → ① 추천. 50·55 무대가 900 기준이라 ②면 무대를 처음부터 다시 짜야 한다(퍼즐 그대로 원칙에 비해 비용 큼).
  `ride_max_frames`(시간 끝 = 실패 없는 결과)는 없앰 — 평소 비행엔 시간 제한이 없다(맵 밖이 끝).
- 55 무대: 옛 마그네타 2쌍 + 바람 띠는 SGR 링이 이제 실패라 입력 없이 Goal ≈ 50% → 링 없는 **자기장 행성(Small) 쌍 둘** 지그재그(`t96g f55` 무작위 탐색 최고) /
  마그네타 위상만 맞추기(링 주기 5초라 진입 시각이 퍼져 못 맞춤) → 자기장 행성 추천. 단원 10 맛(꺾여 휘는 길)은 남고 판정이 링 운에 안 걸린다.
- 50 무대: 블루 제트 넷·Goal 국소 탐색(`f50`, 150개)은 85.5%가 천장 — 실패는 제트 전, 문에 들어왔지만 피날레 길 입구(탑승 거리 38)를 빗나가 위·왼쪽 맵 밖.
  → 길 입구만 문 안에서 옮기는 격자(문 중심 34 안)가 93~94% → 해법 셋이 모두 WIN인 것 중 최고 (1230,206) 추천.

## 구현 결과 (마감 시 작성)
- **엔진:** `StageBase._enter_ride_finale`(상한 `ride_max_speed`·`begin_ride`·`finale_started`만, `finished` 안 함) · `_finale_ride_step`·`GOAL_REACH`·`_apply_abilities(fin)` 삭제 ·
  `win()`/`game_over()`가 피날레 중이면 `finale_arrived`·`_done_age_mark`(= 결과 frame − 진입 frame) 기록. 경로 모드(ride false, T85 테스트 씬)는 옛 그대로. `FinaleZone.ride_max_frames` 삭제.
- **시뮬 `sim24`** = sim23 + 새 피날레(진입 뒤 추진·잠김·열·SGR·충돌·맵 밖·별·카운터 평소, 상한만 `fin['vmax']`(길 위 포함), Goal = `lay['G']`). `t96g eq` 피날레 없는 배치 sim23과 비트까지 같음(64케이스 2.6만 원소 차이 0).
  `t96g obj` = ReplayRunner OBJ 6줄 frames·arrived·finage 전부 같음(엔진 finage = 엔진 결과 frame − (fin_f − 1)).
- **OBJ:** `fin_mag_flip` = 피날레 안 행성 충돌 실패, 새 `fin_mag_thrust`(진입 뒤 추진이 먹힘), `fin_ride_ring` = 피날레 안 SGR 실패, `fin_ride_ring_off`(링 끄면 서리로 Goal).
- **입력 없이 Goal(퍼즐 표에서 피날레에 들어간 원소 전부, 추진을 진입 프레임에서 자름, `t96g s50|s55`):**
  - 55 (새 무대): 기본 **94.5%**(198,864개 중, 실패 = 행성 충돌 10,727·맵 밖 119) · 지름길(중력 제거) **96.8%**(371,771개).
  - 50 (길 입구 옮김): 기본 **93.6%**(153,304개, 옛 입구 84.7%) · 지름길(자이언트 무효) **93.8%**(253,928개). 진입 원소 수가 옛 표와 같음 = 퍼즐 그대로.
- **리플레이 1~55 + objects 전부 ok**(50: 기본 712·별 492·아이템 582·방치 FAIL 368 / 55: 기본 710·별 732·아이템 730·방치 MAP_OUT 777). `checks.sh` PASS(C13 포함). 에디터·게임 로그 에러 0.
- **탈출 길:** 50 = 기본 해법 남은 연료 0.27초를 진입 160프레임 뒤(마지막 제트 지나 Goal 앞)에 쓰면 Goal을 지나 오른쪽 맵 끝(x ≈ 2400, y 50~400)으로 벗어남 → 수집품 자리 후보.
  55 = 남은 연료(≤ 0.23초)로는 어디서 밀어도 Goal(벗어나는 길 없음).

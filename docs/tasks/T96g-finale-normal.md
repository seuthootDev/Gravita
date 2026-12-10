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

## 구현 결과 (마감 시 작성)

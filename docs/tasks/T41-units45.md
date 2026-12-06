# T41. 30칸 + 선택 화면 3페이지

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** 칸 30개·엔딩 = Stage 30, 선택 화면 3페이지(3페이지 제목 = 단원 4·5), Stage 20 클리어 = "스테이지 선택" → 3페이지, 단원 보상 stage25(능력 무효 2·중력 강화 1·중력 제거 1)·stage30(5종 중 무작위 3, 겹침 허용). 리플레이 1~20 그대로, FlowRunner ok=true.
- **변경할 파일:**
  - `scenes/core/GameState.gd` — `SLOT_COUNT` 30, `SLOT_NAMES` 21~30 빈 이름, `UNITS` 4(21~25)·5(26~30), `UNIT_REWARDS` stage25, `RANDOM_REWARDS = {"stage30": 3}`, `unit_reward(id)`(표 또는 무작위 → `{아이템: 개수}`), `reward_rng`(RandomNumberGenerator, 테스트가 seed). `record_clear`가 `unit_reward`를 쓴다.
  - `scenes/ui/StageSelect.gd` — 처음 페이지: `dev_unlock_all`이면 모든 칸이 열려 늘 3페이지("준비 중"뿐)로 열리므로, **진짜 진행도로 열린 칸**(첫 칸 또는 앞 칸 클리어) 중 가장 뒤 칸의 페이지로 연다.
  - `scenes/tests/FlowRunner.gd` — 30칸·3페이지 검사(E E → 3페이지 "단원 4"·"단원 5", 3페이지에서 E 무시), 마지막 칸 stage30, `unit_reward` 검사(stage25 표, stage30 합 3·5종 안·같은 seed 같은 결과), restart 검사 허용치(BACKLOG [T22]).
  - `loop/checks.sh` C8 — 1~30(21~25 = T43~T47, 26~30 = T49~T53).
  - 문서: ARCHITECTURE(칸 30, 보상, 무작위 예외), PROGRESS.
- **접근 방법:** HUD 클리어 패널은 이미 `has_next_stage`(STAGES 끝) → `is_final_stage`(마지막 칸) → 그 외 "스테이지 선택" 순서라, Stage 20 클리어는 코드 변경 없이 "스테이지 선택" → 선택 화면 3페이지(칸 21 "준비 중")가 된다. 무작위는 보상에만 쓰고 시뮬·리플레이와 무관하다(`record_clear`는 replay_mode에서 바로 끝난다).
- **검증 방법:** checks.sh, 헤드리스 ReplayRunner(1~20, DONE 전부 true), 에디터 FlowRunner `DONE ok=true`, 선택 화면 3페이지 스크린샷(+ 엔딩 "별 n / 30").

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: (마감 시)

## 구현 결과 (마감 시 작성)

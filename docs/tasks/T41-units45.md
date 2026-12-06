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
- 스크린샷: [3페이지(Stage 20 클리어 뒤, FlowRunner 진행도)](../screenshots/T41-pages.png) — 제목 "단원 4 · 21–25  단원 5 · 26–30", 21 "준비 중" 포커스, 22~30 잠김, 글자 잘림·겹침 없음. → 화살표는 왼쪽만(오른쪽은 투명, T22 규칙).
- **페이지 모양:** 30칸 한 화면(6줄) / 스크롤 / **10칸 페이지 그대로 3페이지** → 3페이지. 단원 4·5가 5칸씩이라 2페이지(단원 2·3)와 같은 "줄마다 단원" 모양이 된다.
- **처음 페이지:** "열린 칸 중 가장 뒤" 그대로면 `dev_unlock_all`(개발 중 켜 둠) 때문에 사람이 선택 화면을 열 때마다 "준비 중"뿐인 3페이지가 먼저 보인다 → **진짜 진행도(앞 칸 클리어)** 기준으로 바꿈. 출시 때 dev를 끄면 두 규칙이 같다.
- **Stage 20 클리어 흐름:** 엔딩 대신 "스테이지 선택" → 3페이지 21 포커스. 단원 보상 줄(능력 무효 ×3)은 그대로 클리어 패널에. 별도 "다음 단원" 패널은 만들지 않았다(10·15와 같은 흐름이 일관됨).
- **무작위 보상:** 겹침 허용 = 칸 3개를 하나씩 뽑음(5종 균등). 패널 문구는 기존 "단원 보상 이름 ×개수" 그대로.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** `GameState` SLOT_COUNT 30·SLOT_NAMES 21~30 빈 이름·`UNITS` 4·5·`UNIT_REWARDS.stage25`·`RANDOM_REWARDS`·`reward_rng`·`unit_reward(id)`(record_clear가 씀). `StageSelect._focus_default` 진행도 기준. `FlowRunner` 30칸·3페이지·마지막 칸 stage30·`_check_unit_rewards`(stage25 표, stage30 seed 20개: 합 3·ITEMS 안·같은 seed 같은 결과·5종 모두 나옴). `checks.sh` C8 1~30.
- **FlowRunner restart 허용치(BACKLOG [T22]·[T40]):** `frame <= 1` → `< 10`(옛 씬은 frame 40 이상이라 구별됨). 이번 실행은 frame 1·fps 137, stage3 delay=1848 멈춤도 안 나옴.
- **엔딩:** 코드 무변경(`Ending`이 "별 n / SLOT_COUNT"). Stage 30이 없어 플레이로는 아직 못 간다 — FlowRunner가 `goto_ending()`으로 직접 확인. 엔딩 스크린샷은 T53(Stage 30)에서.
- **스크린샷:** `docs/screenshots/T41-pages.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(헤드리스 1~20 + 별 해법 62 WIN, DONE 전부 true) · 회귀 ✓(FlowRunner `DONE ok=true`)
- **알려진 한계:** 헤드리스 ReplayRunner가 DONE 줄을 낸 뒤 420초 제한에 걸려 exit 124(종료 중 메시지만 남음). 전체 시간이 제한에 닿았다 — 21~가 늘면 `only_stage`로 나눠 돌린다(PROMPT ③-16).

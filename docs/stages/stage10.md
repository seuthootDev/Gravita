# Stage 10 — 웜홀 고르기

> 150줄 이내. 다음 스테이지 바퀴는 이 문서의 "구현 결과"만 읽는다. 그러니 거기에 핵심을 모은다.
> 2026-12-04 재설계(사람 결정, `docs/superpowers/specs/2026-12-04-stage8-10-redesign-design.md`). 옛 근점 점화 Stage 10은 `docs/stages/later/periapsis-stage10.md`. 단원 1 마지막 칸(클리어 → 엔딩).

## 설계 (구현 전에 작성)
- **새 메커니즘:** 웜홀 **두 쌍**. 행성 하나를 돌며 휘는 정도(추진 양)로 어느 입구에 들어갈지 고른다. 파란 쌍 출구는 Goal 쪽, 주황 쌍 출구는 블랙홀 옆(빨려 들어 실패).
- **이전 메커니즘 조합:** 행성 스윙(Stage 1·6) + 웜홀(Stage 5) + 블랙홀은 피할 함정(Stage 4) + 빠듯한 연료(Stage 6).
- **플레이어가 깨달아야 할 것:** "조금만 밀면 행성에 많이 휘어 주황 입구로 간다(그 출구는 블랙홀 옆). 더 밀어 덜 휘게 해야 파란 입구로 들어간다. 끝까지 꾹 누르면 지나친다." (추진 양 = 경로 고르기)
- **반목표 점검:** 블랙홀은 주황 출구 옆에만 있고 정답 경로의 영향권 밖이다(근점 점화 불가능). Stage 8(두 번 나눠 누르기)·9(두 달 타이밍)와 다르게 한 번 누르는 **양**이 답이다.
- **레이아웃 스케치(탐색으로 확정, 초안의 "블랙홀 오른쪽 위"는 바꿈 — 오른쪽 위가 웜홀 없이 못 닿는 곳이라 Goal 자리):**
```
 S→ (90,130)               Blue출구(654,70)  ★(745,125)
                                         G(836,179)
                                  Blue입구(779,290)
            P Rocky Medium (450,360)
 Amber출구(180,440)            Amber입구(627,423)
 B 블랙홀(150,540)
```
- **수치:** world_bounds (0,0,1152,648), 화면 한 장. fuel_seconds 1.5. Ship (90,130) 속도 (80,0). `max_speed` 410(기본, 옛 1100 삭제). `launch_frame` 0(이동체 없음).
  - Planet Rocky **Medium** (450,360). BlackHole (150,540).
  - BlueIn (779,290) ↔ BlueOut (654,70), `arrival_offset` (25,15). AmberIn (627,423) ↔ AmberOut (180,440), `arrival_offset` (−6,29), Sprite2D = `wormhole_amber.svg`, `AmberLink.pair_style` 1.
  - Goal (836,179) 표준. StarPickup (745,125) = 파랑 출구 → Goal 사이.
- **웜홀 두 쌍 구별:** 기존 `wormhole.svg`(accent 파랑) + 새 `assets/svg/space/wormhole_amber.svg`(같은 모양, `thrust` 주황 `#FFB547`). `portal_tint` 곱하기로는 파랑×주황이 탁한 갈색이 되므로 새 SVG로 한다 → PROGRESS "에셋 선택 대기". 짝 점선은 `WormholeLink.pair_style`(0 파랑, 1 주황)로 쌍 색을 따른다(스테이지 씬에서 `dash_color`를 덮어쓰면 C10 검사에 걸리므로 색 표는 스크립트에 둔다).
- **필수성(수용 기준):** 방치 실패, 바로 출발 추진 없음 실패, 중력원 모두 끄고 연료 전부 실패, 웜홀 끄면 실패, 주황 입구로 들어가는 입력이 실제로 있고 BLACK_HOLE로 실패, 해법 연료 70~95%.
- **별:** 파랑 출구 → Goal 사이 정답 경로 위.

## 탐색 근거 (`tools/stage_sim/sim10.py` + `t18map`·`t18s`·`t18c`·`t18v`)
- `t18map`: 웜홀 없이 단일 추진 전부(시작 0~300 × 길이 0~90)로 닿는 곳 ASCII 지도. 행성 Medium (450,330), 출발 (90,100)이면 오른쪽 위(x>660, y<150)가 못 닿는 곳 → 파랑 출구·Goal 자리.
- `t18s`: 파랑 입구 = 연료 73~93% 궤적 위, 주황 입구 = 33~62% 궤적 위, 주황 출구 = 블랙홀 앞(들어온 방향으로 110~200px), 파랑 출구 = 위쪽 띠, Goal = 출구 + 들어온 방향 × 110~220. 거름: lag 0·1 둘 다 WIN이 30개 이상, 65% 미만 WIN 0, 주황 통과 BLACK_HOLE 있음, 웜홀 없이 WIN 0, 중력 끔 실패, 방치 실패. 6병렬 × 70 → 39개, 1~2위 중 링크 선·입구가 행성에서 먼 2위를 골랐다.
- 그 뒤 HUD 영역(y<100)을 피해 전체를 y+30, 주황 짝 점선이 행성을 지나지 않게 주황 출구·블랙홀을 아래로(창 그대로, `t18v` 기본값이 최종 배치).

## 해법
- **launch_frame:** 0. **solution_thrust:** `[0, 76]`
- **말로 설명:** 바로 출발하고 Space 1.27초. 행성 위를 지나 오른쪽 아래로 휘어 파랑 입구 → 오른쪽 위 파랑 출구로 나와 별을 먹고 Goal.
- **연료 사용:** 84% (허용 70~95%)
- **방치 시 결과:** FAIL(PLANET_COLLISION)

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: [비행](../screenshots/T18-stage10-start.png), [클리어](../screenshots/T18-stage10.png)
- 검토한 대안 → 추천안 → 이유:
  - 쌍 구별: `portal_tint` vs **새 SVG `wormhole_amber.svg`** → 새 SVG. tint는 곱하기라 파랑 그림 × 주황 = 탁한 갈색. 같은 모양·주황(`thrust` #FFB547)이면 "같은 종류, 다른 쌍"이 바로 읽힌다. 짝 점선도 같은 색.
  - 주황 = 빨강(`danger`) vs **주황** → 주황. 빨강이면 "들어가면 죽는다"가 그림만으로 정답이 된다. 주황은 경고 정도이고, 출구 옆 블랙홀을 보고 판단하게 한다.
  - 블랙홀 오른쪽 위(초안) vs **왼쪽 아래** → 왼쪽 아래. 오른쪽 위는 웜홀 없이는 못 닿는 곳이라 Goal 자리로 써야 "웜홀을 꼭 쓴다"가 성립한다. 블랙홀 영향권(300)은 정답 경로에 닿지 않는다(근점 점화 불가).
  - 창 폭: 출발 직후 누르기 67~85프레임(1.1~1.4초)만 WIN(연료 74~94%), 36~49는 주황 → 블랙홀, 50~66·86~90은 맵 밖, 0~14는 행성 추락. "덜 누르면 주황, 꾹 누르면 지나침"이 단계별로 갈린다. 단원 마무리라 폭(약 0.3초)을 Stage 9(0.15~0.2초)보다 넓게 둔다.
  - 그림: 행성 Rocky(청록) — Gas(주황 갈색)는 주황 웜홀과 헷갈려 바꿨다. 테두리·헤일로 없음. 별·Goal·HUD·출발 패널 겹침 없음. 블랙홀 영향권 점선이 행성 영향권과 아래 조작 안내 옆을 지나지만 글자는 읽힌다(Stage 8·9와 같음).

## 구현 결과 (마감 시 작성)
- **최종 수치:** 설계 절 그대로. 씬 `scenes/stages/stage10/Stage10.tscn`(옛 근점 점화 씬을 덮어씀, `max_speed` 1100 삭제), `GameState.STAGES`·`SLOT_NAMES[9]` = "갈림길". 새 에셋 `wormhole_amber.svg`(AssetPreview에 추가), `WormholeLink.pair_style`.
- **ReplayRunner 출력:** `[REPLAY] stage10 WIN frames=228 fuel_left=0.16 star=true` ×2 · `IDLE FAIL(PLANET_COLLISION) frames=313` (시뮬 `sim10`과 WIN 프레임까지 같다)
- **필수성(엔진, 임시 씬 헤드리스):**
  - 창 끝 `[0,67]` WIN(f 251) · `[0,85]` WIN(f 226) · 늦게 누르기 `[120,196]` WIN(f 308), 모두 별.
  - 주황 입구 `[0,36]`·`[0,42]`·`[0,49]` → BLACK_HOLE. `[0,58]` MAP_OUT, 끝까지 `[0,90]` MAP_OUT.
  - 웜홀 네 개 제거 + 해법 MAP_OUT, 파랑 쌍만 제거 MAP_OUT, 행성·블랙홀 제거 + 연료 전부 MAP_OUT.
  - 시뮬 격자(출발 직후 누르기 길이 0~90, 시작 0~198): 웜홀 없이 WIN 0, 65% 미만 WIN 0. WIN 1606개 모두 별.
- **회귀:** stage1~10 리플레이 `DONE all_win=true deterministic=true idle_fails=true all_star=true`. FlowRunner `[FLOW] DONE ok=true`(stage10 클리어 패널 "엔딩 보기" → 엔딩).
- **스크린샷:** `docs/screenshots/T18-stage10-start.png`(비행 0.7초), `docs/screenshots/T18-stage10.png`(클리어)
- **다음 스테이지가 알아야 할 것:**
  - "웜홀 없이 못 닿는 곳" 찾기: `t18map`으로 단일 추진 전체가 닿는 칸을 그리고 빈 구역에 Goal을 둔다. 웜홀은 양방향이라 출구도 입구다 — 시뮬 격자로 뜻밖의 경로를 본다.
  - 새 SVG를 셸로 만들면 에디터가 import하지 않는다. `filesystem_manage write_text`로 다시 쓰면 import된다.

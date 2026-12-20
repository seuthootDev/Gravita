# T145c. 강화판 G — 강화 테서랙트 · 불안정 웜홀 (129~130용) 🔍

> PLAN.md T145c + 스펙 `docs/superpowers/specs/2026-12-20-stage121-130-ideas.md` 1절이 원본 요구사항이다. T145a·b와 같은 방식. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 원본 테서랙트(T126a)·웜홀(T8/T18)과 같은 규칙 위의 강화판 둘. 원본 수치·프리팹·동작은 그대로.
  시뮬 `sim40` = sim39 + 불안정 웜홀, 없으면 sim39와 비트까지 같음(eq fails 0).
- **강화 테서랙트(규칙 그대로, 칠만 다름):** 스펙 = "구조 81~90 그대로, 방 포인트 요소 = 그때까지 나온 강화판, 붉은 주황 칠".
  요소 고르기는 스테이지(129)가 한다 — 코드는 `TesseractRoom.strong`(export) 하나로 칠만 바꾼다.
  - 붉은 주황 = 원본 주황 × `BodyClass.TESS_STRONG_TINT` (1, 0.64, 0.70)(주황 (1, .66, .30) → (1, .42, .21)).
  - `strong`이면: 주황 블랙홀 그림 = `space/blackhole_redorange.svg`(새 SVG) + 중력장 링 × 색조, 윤곽(`TessOutline`)·달의 그림자·방 격자(`self_modulate`)·
    방 포인트·오렌지 요소 modulate × 색조. 중력장 링 meta 색은 요소 modulate와 같이 곱해져 나눠 둔 값이 같다(코드 그대로).
  - 시뮬·판정·연료·아이템 = 원본과 같음 → sim40에 바꿀 것 없음. 테스트 = T126a_Tess에 props `Room.strong = true` 7줄이 원본 7줄과 같은 결과.
- **불안정 웜홀(새 규칙):** `WormholeEndpoint` export `unstable`·`partner_b_path`·`arrival_offset_b`·`swap_period` 240·`swap_open` 120·`swap_phase`(프레임).
  - 입구에 들어간 순간 스테이지 `frame`으로 g = posmod(frame + swap_phase, swap_period): g < swap_open → 출구 A(`partner_path`, `arrival_offset`),
    아니면 출구 B(`partner_b_path`, `arrival_offset_b`). 속도 유지·짝 쿨다운 = 원본 그대로.
  - 출구는 `exit_only = true`인 원본 끝점(되돌아 들어가지 않음). 출구 `beat_source`(입구 경로)·`beat_slot` 0/1 = 남은 박자 호 그림만.
  - 능력 무효(아이템 `ability_off`, 그룹 `item_target`·`is_ability_object` — 불안정 입구만) = 원본(출구 A 고정). 스펙: 130은 무효를 지름길로 쓰지 않음.
  - 시뮬: `worm` 항목 `alt`(출구 B 번호)·`off_b`·`per`·`open`·`ph`, 출구 `exit=True`(partner −1). 선택 프레임 = 커널 f + `WSEL`(엔진과 맞춤, OBJ 경계 줄로 잼).
- **그림:** 입구 = `space/wormhole_unstable.svg`(새 SVG, 원본 실루엣 + 끊긴 이중 테 + 자홍·청록 두 색) + 코드 흔들리는 테두리(열린 출구 색).
  출구 A 청록 / B 자홍(원본 wormhole.svg + `portal_tint`) + 코드 "A"/"B" 글자 + 남은 박자 호(열림 = 밝은 호가 줄어듦, 닫힘 = 흐린 호가 차오름).
  모든 그림은 스테이지 `frame`(sim_time)으로 — `_physics_process`에서 queue_redraw만.
- **테스트:** `T145c_Unstable`(출발 → 입구 → 출구 A면 Goal, B면 맵 밖·행성): 출구 A 열림 WIN · 출구 B 열림 실패 · 능력 무효(B 차례인데 A) WIN · 경계 두 줄(WSEL 확인).
  강화 테서랙트 = T126a_Tess props 줄. OBJ = `t145c.py obj` = ReplayRunner OBJ(엔진 = 시뮬).
- **변경할 파일:** `BodyClass.gd`(색조), `OrangeHole.gd`(`make_strong`), `TesseractRoom.gd`(`strong`), `StageBase.gd`(`_setup_tesseract`·`_orangeify`),
  `WormholeEndpoint.gd`, SVG 2, `sim40.py`·`t145c.py`, 테스트 씬 1 + `ReplayRunner.OBJECT_TESTS`, `AssetPreview`, 문서(ARCHITECTURE·GIMMICKS·ASSETS).
- **검증:** checks PASS, `t145c.py eq` fails 0, OBJ 엔진 = 시뮬, objects 전부 true, 리플레이 1~120 true. 스크린샷 = 원본·강화판·무효 진열.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷(임시 진열 `_tmp/showcase_g.gd` + `showcase_g80/210.tscn`, `_tmp/tess_strong.tscn` = T126a_Tess + Room.strong, 커밋 안 함):
  [`T145c-strong-g.png`](../screenshots/T145c-strong-g.png)(frame 210: 위 = 주황 → 붉은 주황 블랙홀, 아래 = 원본 짝 · 불안정(B 열림, 30f 뒤 A라 바깥 청록 깜박임) · 불안정 무효) ·
  [`T145c-strong-tess.png`](../screenshots/T145c-strong-tess.png)(강화 테서랙트 본 맵 1: 붉은 주황 블랙홀·중력장 링·윤곽 ●▲◆).
- 강화 테서랙트: 대안 A 새 색 상수를 파일마다 → 9곳 고침·빠뜨리기 쉬움 / **B 원본 주황 × 색조 하나(`TESS_STRONG_TINT`)(적용)** — 블랙홀·링·윤곽·요소가 한 번에 같은 붉은 주황, 주황과 나란히 봐도 구분된다. HUD 층 표시 점은 주황 그대로(작아서 둠).
- 불안정 웜홀 출구: 대안 A 원본 짝처럼 양방향 → 출구에 다시 들어가면 입구로 돌아와 길이 꼬임 / **B 출구 전용(적용)**. 출구 B 색: 원본 청록 그림 × (1, .42, .86)는 보라로 보여 A와 덜 갈림 → **× (3.2, .5, .86)로 자홍(적용)**.
  연결 점선 대신 "A"/"B" 글자 + 남은 박자 호(열림 = 줄어드는 밝은 호, 닫힘 = 차오르는 흐린 호)와 입구 흔들리는 테두리 색(열린 출구 색)이 짝과 박자를 같이 보여 준다. 무효 = 입구 청록 고리만, B는 회색.
- SVG 2(후보 하나씩) → ASSETS "사람 선택 대기(나중에)". 결함 확인: 테두리·헤일로 없음, `<filter>` 없음, 로그 에러 0.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로(커밋 9999260). `BodyClass`(`TESS_STRONG_TINT`·`WORM_SWAP_*`), `OrangeHole.make_strong`, `TesseractRoom.strong`, `StageBase`(윤곽·블랙홀·요소 색조),
  `WormholeEndpoint`(`unstable`·`partner_b_path`·`arrival_offset_b`·`swap_*`·`exit_only`·`beat_source/slot`·`open_slot`·`ability_on`·`_draw`), SVG 2 + GIMMICKS PNG 2, `sim40.py`·`t145c.py`, 테스트 씬 `T145c_Unstable` + OBJ 8줄, `AssetPreview` 2.
- **엔진 = 시뮬(OBJ 8줄):** unstable_a WIN 132 · unstable_b(출발 60) MAP_OUT 304 · unstable_ability_off WIN 192 · edge_a(44) WIN 176 · edge_b(45) MAP_OUT 289 —
  갈래(A/B)와 경계 출발 44·45가 시뮬과 같음(WSEL 0), 결과 프레임은 다섯 줄 모두 시뮬 − 1. tess_strong_answer/p1/force_p2 = T126a 줄과 같은 값(179·313·350).
- **sim40 = sim39:** `t145c.py eq` 36,516 run fails 0(T145a·b OBJ 배치 + 원본 웜홀 짝 포함).
- **리플레이 1~120 + objects:** 헤드리스(`_tmp/rrloop.sh 1 120`) 120줄 전부 `all_win=true … objects_ok=true wrong_fails=true`, false 0개.
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(테스트 씬) · 회귀 ✓
- **알려진 한계:** 불안정 웜홀 바뀜 소리 없음(웜홀 소리 재사용 = 워프 때만). 출구 연결 점선 없음 — 130 배치 바퀴가 짝이 읽히는지 화면으로 볼 것. HUD 층 표시 점은 주황.

# T161c. 붕괴 웜홀 (150 초강화판) 🔍

> PLAN T161 줄 + 아이디어 문서 9절(추천 🅰 "불안정 웜홀 → 붕괴 웜홀") + 설계 `docs/superpowers/specs/2026-12-25-stage150-collapse-design.md` 끝 절(그림)이 원본 요구사항이다.
> T161c는 처음에 웜홀·혜성·거성 셋이었으나 셋 다 움직임·판정이 새로 필요해 한 바퀴에 엔진 = 시뮬까지 못 닫는다 → **T161c = 붕괴 웜홀**, **T161e = 빨려 드는 혜성 + 조석 거성**(T161d 앞에 함). 150줄 이내.

## 설계 (구현 전에 작성)
- **규칙(`WormholeEndpoint` + export `hyper`):** 불안정 웜홀(T145c) 입구에 `hyper`를 켜면 출구 **셋 A·B·C가 돌아가며** 열린다. g = posmod(frame + swap_phase, swap_period), 칸 = mini(g / swap_open, 2) → 0 = A(`partner_path`), 1 = B(`partner_b_path`), 2 = C(`partner_c_path`·`arrival_offset_c`). `hyper`면 `swap_open` = `BodyClass.WORM_HYPER_OPEN` 80(원본 120 × 2/3 = "박자 ×2/3"), 주기 240 그대로(80 × 3). 능력 무효 = 원본 웜홀(출구 A 고정, 불안정과 같음).
- **블랙홀 곁 출구:** C는 배치에서 붕괴 블랙홀 곁에 둔다(나오면 끌려 들어감) — 규칙이 아니라 배치 약속(T162).
- **삼킴(공통 규칙 🅰, T161b 틀):** `hyper` 끝점(입구·출구 모두)은 그룹 `collapse_prey`, `collapse_body()` = 22(판정 반경). 삼켜지면 StageBase `_swallow`가 그룹을 빼고 Area를 끔 → 입구가 삼켜지면 워프 없음. **출구가 삼켜지면** 그 칸에 들어가도 워프 없음(우주선은 입구를 그냥 지나감, 쿨다운도 안 걸림) — 입구가 `partner.is_swallowed()`(= hyper인데 `collapse_prey` 그룹에 없음)를 본다.
- **그림:** 입구 `space/wormhole_collapse.svg`(검은 소용돌이 + 주황 ACC (255,165,80) 테두리, 불안정 그림과 같은 128 크기, `<filter>` 없음). 흔들리는 테두리 색 = 열린 출구 색(A 청록·B 자홍·**C 주황**). 바뀌기 30f 전 깜박임 = 다음 출구 색. 출구 글자 A/B/C + 남은 박자 호(C는 `beat_slot` 2). 무효 = 원본처럼 청록 원.
- **시뮬 sim44:** `worm` 항목 `hyper=True` + `alt`(B)·`alt2`(C)·`off_c` → Wf 18 → 25칸(18 hyper, 19·20 C 자리, 21·22 off_c, 23 alt2, 24 삼킴 대상). 출구 끝점도 `hyper=True`면 삼킴 대상. 붕괴 블록에서 대상 끝점이 닿으면 `wdead`(sw_f도 셈). 워프: 입구 죽음 → 없음, 칸 출구 죽음 → 없음. 새 키가 없으면 sim42와 비트까지 같음(`t161a.py eq`).
- **테스트 씬 `T161c_Wormhole`:** 중력원 없음 + 붕괴 블랙홀 (950,560). 직선 출발 (110,324) → 입구 (400,324) → A (700,150) = Goal(980,150) / B (700,40) = 맵 밖 / C (800,560) = 블랙홀 곁 → BLACK_HOLE. 블랙홀이 자라 C를 삼킨 뒤 C 칸에 들어가면 워프 없이 지나감. OBJ 줄 = `t161c.py obj`(A·B·C·경계 둘·무효·삼킨 뒤·블랙홀 없음).
- **검증:** checks PASS · `t161a.py eq` fails 0 · OBJ 엔진 = 시뮬 · 리플레이 1~149 + objects true · 스크린샷(입구·출구 셋·삼킴).

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: [입구·출구 A·B·C(C 칸 열림 — 입구 테 주황)](../screenshots/T161c-collapse-wormhole.png) · [C가 삼켜진 뒤 C 칸 — 입구 테 회색](../screenshots/T161c-collapse-wormhole-swallowed.png) (테스트 씬 `T161c_Wormhole`, 사람이 에디터에서 플레이 중이라 별도 창 Godot로 찍음 `_tmp/t161c_shot.gd`, HUD 뺌). 테두리·헤일로 없음, 로그 에러 0.
- **출구 C 색:** 첫 화면에서 색조 (2.6,1.3,0.5)가 청록 원본 그림에 곱해져 연두로 보임 → (2.8,0.7,0.3)로 주황(ACC와 같은 계열). T162 배치도 이 색조를 쓸 것.
- **삼킨 출구 칸 알림:** 대안 A 그대로(입구가 C 칸에도 주황 — 들어가 보면 그냥 지나감, 이유를 못 읽음) / **B 열린 칸 출구가 삼켜졌으면 입구 흔들 테를 회색(적용)** — "이 박자엔 문이 없다"가 그림에서 읽힘. 규칙은 안 바뀜(그림만).
- **테스트 씬 제목:** "80f"의 f가 글꼴 서브셋에서 □로 나옴 → "차례로"로 바꿈(테스트 씬만, 13언어 문자열 아님).
- **삼킴 판정:** 끝점 몸 = 판정 반경 22(행성 "몸 반지름" 식과 같은 한 줄).

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** `BodyClass` `WORM_HYPER_OPEN`·`WORM_HYPER_BODY` · `WormholeEndpoint.hyper`(출구 C·`slot_span()`·`collapse_body()`·`is_swallowed()`·삼킨 출구 = 워프 없음·회색 테·출구 글자 C) · 프리팹 `WormholeEndpoint_Collapse` · SVG `space/wormhole_collapse.svg` + GIMMICKS PNG · `sim44`(Wf 25칸·`wdead`·`wblk`) · `t161c.py` · 테스트 씬 `tests/objects/T161c_Wormhole` · ReplayRunner OBJ 10줄 + `-- obj=접두` 거름.
- **엔진 = 시뮬(OBJ 10줄):** cworm_a WIN 132 · b MAP_OUT 284 · c BLACK_HOLE 207 · 경계 L 4 = A / 5 = B · 84 = B / 85 = C(엔진·시뮬 같은 L) · 무효 WIN 252 · 삼킨 뒤 C 칸 MAP_OUT 1000 swf 710(워프 0) · 블랙홀 없음 MAP_OUT 854. 워프한 줄은 엔진 = 시뮬 − 1f(T145c 규약 그대로, 로직 차이 아님).
- **sim44 = sim42:** `t161a.py eq 0 6` 71,622 run fails 0.
- **회귀:** 리플레이 1~149 네 구간(`rrseg.sh` 1~60·61~105·106~125·126~149) 모두 all_win·objects_ok true(OBJ 전부 포함). checks PASS.
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(테스트 씬 OBJ) · 회귀 ✓
- **알려진 한계:** ① 출구 C가 "블랙홀 곁"인 것은 배치 약속(T162가 지킴). ② 입구 안에 머무는 동안 칸이 바뀌어도 다시 안 봄(엔진은 들어갈 때 한 번 — 시뮬 `wblk`로 맞춤, 쿨다운 중 재진입은 옛 웜홀과 같음). ③ 출발 전 삼킴은 시뮬 `sw_f`가 출발 frame(T161a 한계 ③).

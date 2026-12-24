# 아인슈타인 링 소용돌이 그림 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 아인슈타인 링의 금색 띠를 없애고, 원본 렌즈 유리 + 천천히 도는 소용돌이 휨 + 옅은 보라 테두리로 "원본보다 센 렌즈"로 보이게 한다.

**Architecture:** 원본 `GravLensGlass.gdshader`에 기본값 0인 `swirl`·`spin` uniform을 더해(원본 렌즈는 그대로) 점 렌즈 원천 자리를 `(swirl + spin)·fade`만큼 돌린다. `EinsteinRing.gd`가 `ability_on`일 때 값을 넣고 `sim_tick`마다 `spin`을 갱신, `_draw`는 원본 유리 그리기를 보라빛으로.

**Tech Stack:** Godot 4.7 GDScript, canvas_item 셰이더.

**Spec:** `docs/superpowers/specs/2026-12-24-einstein-ring-swirl-design.md`

## Global Constraints
- 그림만: 물리·판정·`doubles()`·`ghost_shift()`·`EDGE`·해법 변경 금지. 시뮬(tools/stage_sim) 손대지 않음.
- 원본 `GravLens`의 그림은 바이트 수준으로 같은 결과(`swirl` = `spin` = 0이면 회전 없음).
- 능력 무효(`ability_on = false`) = 원본 렌즈 그림(소용돌이·보라 없음).
- 회전은 `sim_tick`의 `_t`만 따름(셰이더 `TIME` 쓰지 않음 → 일시정지면 멈춤).
- 우주선 상이 덜 보이는 것은 허용(사람).
- Godot 콘솔: `/c/Users/user/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe`.

## Review Focus
- 능력 무효를 걸었다 풀 때 → 셰이더 값이 즉시 0 ↔ 원래 값으로 바뀌어야(`ability_on` setter에서 갱신). Task 1 확인 스크립트에 포함.
- 테서랙트·리플레이에서 `sim_tick`이 안 불리는 준비 단계 → `spin` 0이어도 `swirl`만으로 정지 소용돌이가 보여야.
- 렌즈 가장자리 이음매 → `fade`가 1에서 0이라 r = 1에서 회전 0. 스크린샷으로 확인.
- 카메라 줌(`px_scale`) → 회전은 local 좌표에서 하므로 줌과 무관해야. 스크린샷 F(전체 보기)로 확인.
- 에디터(`@tool`)에서 `sim_tick` 없음 → 에디터 미리보기에 정지 소용돌이, 오류 없음.

---

### Task 1: 셰이더 소용돌이 + EinsteinRing 그림

**Files:**
- Modify: `scenes/objects/space_objects/GravLensGlass.gdshader` (uniform 2개, fragment에서 `src` 회전)
- Modify: `scenes/objects/space_objects/EinsteinRing.gd` (`_draw`, `ability_on` setter, `sim_tick`, `_ready`)
- Test: `_tmp/ring_swirl_check.gd` (임시, 커밋 안 함)

**Interfaces:**
- Produces: 셰이더 uniform `float swirl = 0.0`, `float spin = 0.0`. `EinsteinRing` 상수 `SWIRL := 3.0`(rad), `SPIN_SPEED := 0.6`(rad/s, 시작값 — 스크린샷으로 맞춤), `C_VIOLET := Color(0.74, 0.70, 1.0)`. 메서드 `_apply_swirl() -> void`(셰이더에 현재 값 넣기).

- [ ] **Step 1: 확인 스크립트 작성** — `_tmp/ring_swirl_check.gd` (extends SceneTree): `EinsteinRing.tscn`·`GravLens.tscn`을 인스턴스해 root에 붙이고 한 프레임 기다린 뒤
  - `lens._glass.material.get_shader_parameter("swirl") == 0.0`
  - `ring` 같은 값 `== 3.0`; `ring.sim_tick(2.0)` 뒤 `spin == 1.2`
  - `ring.ability_on = false` 뒤 `swirl == 0.0 and spin == 0.0`; 다시 `true` → `swirl == 3.0`
  - 모두 맞으면 `print("SWIRL_OK")`, 아니면 `push_error` 후 `quit(1)`.
- [ ] **Step 2: 실행해 실패 확인** — `"$G" --headless --path . --script _tmp/ring_swirl_check.gd` → swirl 파라미터 null/불일치로 실패.
- [ ] **Step 3: 셰이더** — uniform 두 개 추가, `src` 계산 직후 `float ang = (swirl + spin) * fade;`로 `src`를 회전(2×2 회전). `swirl = spin = 0`이면 기존 식과 같음.
- [ ] **Step 4: EinsteinRing** — `_apply_swirl()`: `_glass`가 있으면 `ability_on`일 때 `swirl = SWIRL`, `spin = _t * SPIN_SPEED`, 아니면 둘 다 0. `_ready`(super 뒤)·`ability_on` setter·`sim_tick` 오버라이드(super 호출 뒤)에서 부름. `_draw`(ability_on): 금색 전부 지우고 원본 `GravLens._draw`의 유리 그림을 `C_GLASS`/`C_RING` 대신 `C_VIOLET` 섞은 색으로 + EDGE 안쪽 선 `_ellipse(1.0 - EDGE / body_radius)` 를 `Color(C_VIOLET, 0.35)` 1.5px 하나. 미리보기(`_draw_preview` 두 개)는 그대로. 원본과 겹치는 유리 그리기는 `GravLens`에 `_draw_glass(ring_col: Color, glass_col: Color)`로 빼서 둘이 같이 쓴다(원본은 기존 상수로 호출 — 그림 같음).
- [ ] **Step 5: 확인 스크립트 통과** — 같은 명령 → `SWIRL_OK`, 오류 0.
- [ ] **Step 6: 시각 확인** — `T151b_Ring.tscn`을 GUI로 띄워 `--write-movie`(scratch avi, 몇 초) → ffmpeg로 프레임 몇 장. 소용돌이·이음매 없음·회전 확인. 세기·속도·색은 여기서 맞춤(사람에게 보여 줌).
- [ ] **Step 7: 회귀** — `bash loop/checks.sh` 통과, ReplayRunner `from=138 to=138`, `from=140 to=140`, `from=56 to=56`(원본 렌즈) 각각 `DONE all_win=true`.
- [ ] **Step 8: 문서·커밋** — `docs/gimmicks/space_einstein_ring.png` 다시 찍기, `docs/GIMMICKS.md` 28행·97행 그림 설명("닫힌 원(링), 원본보다 짙은 색" → "원본 유리 + 소용돌이 휨·보라 테"), ASSETS 해당 줄 있으면 같이. 경로 지정 커밋:
  ```bash
  git commit -m "human: Einstein ring look - swirl interior, violet glass rim (no gold)" -- scenes/objects/space_objects/GravLensGlass.gdshader scenes/objects/space_objects/GravLens.gd scenes/objects/space_objects/EinsteinRing.gd docs/GIMMICKS.md docs/gimmicks/space_einstein_ring.png
  ```

### Task 2: 두 상이 같은 각도로 꺾여 날아감 (스펙 2절)

**Files:** Modify `EinsteinRing.gd`(export `turn_deg := 40.0`, `images(world_pos: Vector2) -> Array` = `[[off1: Vector2, off2: Vector2, turn: float]]`처럼 off1·off2·turn 반환), `StageBase.gd:_update_lens`(링은 `images` 사용, 회전 합산), `Ship_Player.gd`(`set_lens_offset(world_off, turn := 0.0)`·`set_ghost(on, world_off, turn := 0.0)` — 그림 노드 rotation = turn, 불꽃 자리 = BOOSTER_POS.rotated(turn) + local), `Stage138.tscn`·`Stage140.tscn`(turn_deg 배치). Test `_tmp/ring_turn_check.gd`.
- [ ] 확인 스크립트(RED): turn_deg 40, shift (0,−60), 링 중심 기준 local (50,0)(w = 1) → off1 = rot((50,0),40°) − (50,0) + rot((0,−60),40°), off2 = 같은 식 − rot(shift), turn = 40°(rad); 링 밖 → 0·0·0; ability_on false → off1 = shift·w, off2 = shift·w, turn 0.
- [ ] 구현 → GREEN. Ship 회전이 렌즈 밖에서 0으로 돌아오는지 포함.
- [ ] 140 영상으로 시각 확인, checks.sh, 리플레이 56·138·140 DONE true.
- [ ] GIMMICKS 28·97행 규칙 문구("+어긋남·−어긋남" → 꺾임), 커밋.

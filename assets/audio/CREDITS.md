# 사운드 출처 (2026-12-13 사람 결정)

엔딩 크레딧과 `docs/RELEASE.md` 라이선스 목록에 옮긴다. **출처 표기 필요** = 반드시 크레딧에 넣는다.

## 배경음악 (`music/`)
| 파일 | 쓰는 곳 | 원곡 | 라이선스 | 크레딧 |
|---|---|---|---|---|
| `menu_synthwave_4k.mp3` | 메뉴(홈·스테이지 선택·엔딩) | "Synthwave 4k" — The Cynic Project (OpenGameArt) | **출처 표기 필요** (페이지 라이선스 칸 출시 전 재확인) | **The Cynic Project / cynicmusic.com / pixelsphere.org** |
| `stage_seaside_endless_waves.ogg`, `stage_seaside_coral_reef.ogg` | 일반 스테이지(두 판 번갈아) | "Week 26 - Seaside" — Abstraction / Tallbeard Studios, Music Loop Bundle | CC0 | 의무 아님 — "Music: Abstraction / Tallbeard Studios" 권장 |
| `tess_ludum_dare_32_05.ogg` | 테서랙트 방 | "Ludum Dare 32 05" — Abstraction / Tallbeard Studios, Music Loop Bundle | CC0 | 위와 같음 |
| `hard_pondering_the_cosmos.mp3` | 하드 스테이지(범위 미정 — `Audio.HARD_STAGES`) | "Pondering the Cosmos" — Ruskerdax (OpenGameArt) | 퍼블릭 도메인 | 의무 아님 — "Music: Ruskerdax" 권장 |

Tallbeard 라이선스 원문: 번들 `_LICENSE.txt`(CC0; NFT·AI 학습 용도는 작가가 지지하지 않음 — 게임 사용은 해당 없음).

## 효과음 (`sfx/`)
| 파일 | 장면 | 원본 | 라이선스 |
|---|---|---|---|
| `thrust.ogg` | 추진(반복) | Kenney Sci-Fi Sounds `thrusterFire_002` | CC0 (Kenney 표기 권장) |
| `crash.ogg` | 충돌 실패 | Kenney `lowFrequency_explosion_000` | CC0 |
| `laser.ogg` | 레이저 포대 | Kenney `laserLarge_004` | CC0 |
| `shell.ogg` | 적 탄 발사 | Kenney `laserSmall_004` | CC0 |
| `shield.ogg` | 보호막 | Kenney `forceField_000` | CC0 |
| `swingby.ogg` | 스윙바이 | 60 CC0 Sci-Fi SFX (rubberduck, OpenGameArt) `sfx_06b` | CC0 (페이지 라이선스 칸 출시 전 재확인) |
| `fail_soft.ogg` | 부드러운 실패(맵 밖·열) | 같은 팩 `sfx_15a` | CC0 |
| `star.ogg` | 별 획득 | 같은 팩 `sfx_07a` | CC0 |
| `wormhole.ogg` | 웜홀 | 같은 팩 `sfx_08a` | CC0 |
| `tess_in.ogg` / `tess_out.ogg` | 테서랙트 방 들어가기 / 나오기 | 같은 팩 `sfx_18b` / `sfx_04b` | CC0 |
| `ui_move.ogg` / `ui_back.ogg` | UI 이동 / 뒤로 | 같은 팩 `sfx_09b` / `sfx_09a` | CC0 |
| `item.ogg` | 아이템 장착·해제 | 같은 팩 `sfx_22a` | CC0 |
| `clear.wav`, `ui_confirm.wav`, `refuel.wav`, `freeze.wav`, `seal.wav` | 클리어(다장조 화음 한 번) / 확인·출발 버튼음(높은 도 한 음) / 급유 / 빙결 맞음 / 봉인 맞음 | 직접 합성(`tools/sfx/make_clear.py` clear_f, `make_btn.py` btn_tok, `make_sfx.py`, `make_hits.py`, `make_ice.py`) | 자체 제작 |

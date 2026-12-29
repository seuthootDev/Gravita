# 사운드 출처 (2026-12-13 사람 결정)

엔딩 크레딧과 `docs/RELEASE.md` 라이선스 목록에 옮긴다. **출처 표기 필요** = 반드시 크레딧에 넣는다.

## 배경음악 (`music/`)
| 파일 | 쓰는 곳 | 원곡 | 라이선스 | 크레딧 |
|---|---|---|---|---|
| `credits_rise.ogg` | 엔딩 크레딧 | 직접 합성(`tools/sfx/make_credits.py`) | 자체 제작 | — |
| `menu_quiet.ogg` | 메뉴(홈·스테이지 선택 등) | 직접 합성(`tools/sfx/make_music.py` menu_quiet) | 자체 제작 | — |
| `stage_quiet.ogg` | 일반 스테이지(1~149) | 직접 합성(`tools/sfx/make_music.py` stage_quiet) | 자체 제작 | — |
| `tess_ludum_dare_32_05.ogg` | 테서랙트 방 | "Ludum Dare 32 05" — Abstraction / Tallbeard Studios, Music Loop Bundle | CC0 | 의무 아님 — "Music: Abstraction / Tallbeard Studios" 권장 |
| `hard_pondering_the_cosmos.mp3` | Stage 150(테서랙트 방 포함) | "Pondering the Cosmos" — Ruskerdax (OpenGameArt) | 퍼블릭 도메인 | 의무 아님 — "Music: Ruskerdax" 권장 |

Tallbeard 라이선스 원문: `music/Tallbeard_LICENSE.txt`(CC0; NFT·AI 학습 용도는 작가가 지지하지 않음 — 게임 사용은 해당 없음).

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
| `reflect.wav`, `jet.wav`, `frb.wav`, `deploy.wav` | 반사판 / 제트에 밀림 / FRB 파면 / 설치탄 설치 | 직접 합성(`tools/sfx/make_gimmick.py` reflect_b, jet_push, frb_hit, deploy_place) | 자체 제작 |
| `bh_swallow.wav`, `bh_surge.wav` | 붕괴 블랙홀(150): 기믹이 빨려 듦 / 급격 팽창 | 직접 합성(`tools/sfx/make_blackhole.py` swallow_a, surge_b) | 자체 제작 |
| `zone_mag.wav`, `zone_wind.wav`, `zone_frost.wav`, `zone_heat.wav`, `zone_cloud.wav`, `zone_gun.wav` | 영역 안 반복: 자기장·바람·서리·화염·가스 구름·중력건 | 직접 합성(`make_gimmick.py` *_loop) | 자체 제작 |
| `road_in.ogg` / `road_out.ogg` | 은하수 길 타기 / 내리기 | 60 CC0 Sci-Fi SFX `sfx_04c` / `sfx_14b` | CC0 |
| `capsule.ogg` | 구조 캡슐 잡기 | Kenney `impactMetal_002` | CC0 |
| (`shield.ogg` 재사용) | TGF 섬광 잠김 | Kenney `forceField_000` | CC0 |

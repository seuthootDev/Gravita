# 기믹 목록 (이름 사전)

게임에 나오는 기믹 전체를 한곳에서 찾아보는 표다. 자세한 규칙과 수치는 `docs/ARCHITECTURE.md`·`BodyClass`·각 태스크 문서가 기준이고, 이 파일은 **이름·한 줄 규칙·위치**만 적는다.
**갱신:** 새 기믹을 구현하거나 계획·강화판 후보가 바뀌면 이 파일도 같이 고친다. 강화판을 구현하면 3절 표의 "그림" 칸에도 원본 → 강화판 그림을 넣고 원본과 나란히 찍은 스크린샷을 표 아래에 바로 보이게 붙인다(2026-12-17 사람). 새 기믹을 구현하면 "그림" 칸에 에셋 PNG(`docs/gimmicks/`에 SVG를 높이 56px로 변환, 마크다운 `![]()` 문법 — SVG·`<img>` 태그는 뷰어에 따라 안 보임)와 스크린샷 링크를 붙이고 "계획됨"에서 "구현됨"으로 옮긴다.

## 1. 구현됨 (Stage 1~60 + 61~ 오브젝트)

| 단원 | 스테이지 | 기믹 | 한 줄 규칙 | 씬·프리팹 | 그림 |
|---|---|---|---|---|---|
| 1 | 1~10 | 행성 (암석·가스·고리·화산·얼음·독성) | 등급별 중력 + 충돌. 생김새는 등급과 무관한 그림 | `Planet_Rocky` 외 5 | ![rocky](gimmicks/planets_rocky.png) ![gas](gimmicks/planets_gas.png) ![ringed](gimmicks/planets_ringed.png) ![volcanic](gimmicks/planets_volcanic.png) ![ice](gimmicks/planets_ice.png) ![toxic](gimmicks/planets_toxic.png) [화면](screenshots/T15b-bodies.png) |
| 1 | 2·7·9 | 위성 | 공전하는 약한 중력원 | `Obstacle_NaturalSatellite` | ![moon](gimmicks/space_moon.png) |
| 1 | 2 · (T122a) 3·5·6·8·10·12·13·16·18·20 · (T122b) 21·23·26·28·33·34·36·37·41·43·46·47 · (T122c) 53·56·59·62·64·66·68·71·74·76 | 인공위성 5종(기본·통신·소형 정거장·우주 망원경·태양 돛) | 행성 둘레를 공전하는 작은 장애물(중력 없음, 닿으면 실패). **보기 요소 겸 작은 장애물이라 기믹 개수(3~4)에 세지 않는다**(T122). 자리는 저장 해법·주변 이기는 입력을 피해 `tools/sat/place.py`로 고름 | `Obstacle_ArtificialSatellite`·`Obstacle_SatRelay`·`SatStation`·`SatTelescope`·`SatSail` | ![satellite](gimmicks/space_satellite.png) ![relay](gimmicks/space_sat_relay.png) ![station](gimmicks/space_sat_station.png) ![telescope](gimmicks/space_sat_telescope.png) ![sail](gimmicks/space_sat_sail.png) [화면](screenshots/T122-stage8.png) |
| 1 | 3 | 소행성 · 잔해 | 표류하는 장애물(출발 전에도 움직임) | `Obstacle_Asteroid`·`Obstacle_Debris` | ![asteroid_a](gimmicks/space_asteroid_a.png) ![debris](gimmicks/space_debris.png) [화면](screenshots/T9-03-stage3-asteroid.png) |
| 1 | 4 | 블랙홀 | 아주 센 중력, 가장자리를 스치면 크게 가속 | `BlackHole` | ![blackhole](gimmicks/space_blackhole.png) [화면](screenshots/T7-stage4-skim.png) |
| 1 | 5·10 | 웜홀 | 속도를 유지한 채 순간이동 | `WormholeEndpoint`·`WormholeLink` | ![wormhole](gimmicks/space_wormhole.png) ![wormhole_amber](gimmicks/space_wormhole_amber.png) [화면](screenshots/T8-stage5-thread.png) |
| 2 | 11~15 | 펄서 | 켜짐/꺼짐 주기로 중력이 생겼다 사라짐 | `Pulsar` | ![pulsar](gimmicks/space_pulsar.png) [켜짐](screenshots/T23-pulsar-on.png) [꺼짐](screenshots/T23-pulsar-off.png) |
| 2 | 12~15 · 93 | 반사판 | 부딪히면 튕겨 나감(죽지 않음) | `Reflector` | ![reflector](gimmicks/space_reflector.png) [화면](screenshots/T23-reflector.png) |
| 2 | 13·15 | 충전 정거장 | 지나가면 연료 보충(한 판 한 번). 은하수 길을 타는 중에도 준다(T96w — 길 위에 겹쳐 둘 수 있음, Stage 40 피날레). 테서랙트 칸은 본 맵 1·방에서 주황 점선 윤곽 + 번개만(급유 없음), 본 맵 2에서 주황으로 나타남 (INBOX 2026-12-23 23:55, 사람 `13599f4`·`61f4b39`) | `ChargeStation` | ![charger](gimmicks/space_charger.png) [화면](screenshots/T23-charger-before.png) |
| 3 | 16~20 | 얼음(서리) 행성 | 서리 영역 안에서 감속. **열 영역과 겹친 곳은 상쇄**(T96j: 감속 없음·열 그대로, 김 그림 ![steam](gimmicks/effects_steam.png) [화면](screenshots/T96j-steam.png) · [Stage 20 피날레 튕기는 판 3장 + 김 문](screenshots/T96s3-stage20-trim.png)) | `Planet_Frost` | ![frost](gimmicks/planets_frost.png) [화면](screenshots/T30-ice.png) |
| 3 | 17~20 | 화염 행성 | 열 영역 안에서 열 게이지가 차고, 가득 차면 폭발. 서리 영역과 겹친 곳은 상쇄(열 그대로, T96j) | `Planet_Blaze` | ![blaze](gimmicks/planets_blaze.png) [화면](screenshots/T30-abilities.png) |
| 4 | 21~25 | 자기장 행성 | 영역 안에서 속력은 그대로, 방향만 돌림(시계/반시계). 반대 회전 쌍을 길 양옆에 두면 길잡이(한쪽 영역만 들면 가운데로 꺾임, 가운데는 상쇄 — Stage 25 피날레, T96l) | `Planet_Magnet` | ![magnet](gimmicks/planets_magnet.png) [화면](screenshots/T42-magnet.png) |
| 4 | 23~25 | 가스 구름 | 안에 있는 동안 우주선이 안 보임 | `GasCloud` | ![gas_cloud](gimmicks/space_gas_cloud.png) [화면](screenshots/T42-cloud.png) |
| 5 | 26~30 | (새 기믹 없음, 조합 단원) | — | — | — |
| 6 | 31~35 | 태양 | 센 중력 + 코로나(닿으면 실패), 플레어 때 코로나가 커짐 | `Sun` | ![sun](gimmicks/space_sun.png) [플레어](screenshots/T58-sun-flare.png) |
| 6 | 32~35 | 붉은 요정 행성 | 부채꼴 영역에서 연료 보충, 대신 열이 쌓임 | `Planet_Sprite` | ![sprite](gimmicks/planets_sprite.png) [화면](screenshots/T58-sprite.png) |
| 6 | 33~35 | 플라즈마 폭풍 | 고정 또는 공전하는 위험 소용돌이 | `PlasmaStorm` | ![plasma_storm](gimmicks/space_plasma_storm.png) [화면](screenshots/T58-storm.png) |
| 7 | 36~40 | 은하수 길 | 입구에 닿으면 정해진 길(레일)을 타고 출구로 | `MilkyWay` | ![milkyway_gate](gimmicks/space_milkyway_gate.png) [화면](screenshots/T64-milkyway.png) |
| 7 | 37~40 | 지자기 폭풍 + 오로라 | 영역 회전 방향이 주기로 뒤집힘(초록 = 시계, 보라 = 반시계) | `GeoStorm` | (코드 그림) [초록](screenshots/T65-geostorm.png) [보라](screenshots/T65-geostorm-purple.png) |
| 8 | 41~45 | 바람(직선 바람 띠 · 금성 바람 행성) | 영역 안에서 정해진 방향으로 밀어 줌(연료 안 씀). 세기 `accel` 기본 120 — Stage 45 피날레 띠 하나만 300(2026-12-14: 수평 180° 맵 폭 1260 띠 + 줄지은 정거장, 그림은 같음) | `WindBelt`·`Planet_Venus` | ![venus_wind](gimmicks/planets_venus_wind.png) [바람 띠](screenshots/T74-wind-belt.png) [금성](screenshots/T74-wind.png) |
| 8 | 42~45 | 전파 돌풍(FRB) 행성 | 주기적으로 퍼지는 파면 | `Planet_Frb` | ![frb_planet](gimmicks/planets_frb_planet.png) [화면](screenshots/T76a-frb.png) |
| 9 | 46~50 | 블루 제트 행성 | 짧은 가속 빔(지나가면 빔 방향으로 밀림) | `Planet_JetBlue` | ![jet_blue](gimmicks/planets_jet_blue.png) [화면](screenshots/T80-jets.png) |
| 9 | 47~50 | 자이언트 제트 행성 | 영향권 끝까지 닿는 주기 위험 빔(1초 전 예고) | `Planet_JetGiant` | ![jet_giant](gimmicks/planets_jet_giant.png) [예고](screenshots/T80-jets-warn.png) |
| 9 | 48~50 | TGF 행성 | 섬광 때 영역 안이면 추진 1초 잠김 | `Planet_JetTgf` | ![jet_tgf](gimmicks/planets_jet_tgf.png) [잠김](screenshots/T83-stage48-lock.png) |
| 9 | 50~ | 피날레 구간 | 손 안 대도 굴러가게 줄지어 놓인 평소 기믹을 진짜 물리로 타고 Goal까지(입력·실패 평소대로, 진입은 속도 상한만 풀기, T96g) | `FinaleZone` | (코드) [50 제트](screenshots/T96g-stage50-finale.png) [55 마그네타 2쌍 + 링 위상(T96g2)](screenshots/T96g2-stage55-finale.png) [25 자기장 쌍 길](screenshots/T96l-stage25-finale.png) [30 웜홀 릴레이 + 자기장 쌍(T96u2: 쌍 2개)](screenshots/T96u2-stage30-finale.png) [35 웜홀 → 붉은 요정 새총 → 웜홀(T96v)](screenshots/T96v-stage35-finale.png) [40 은하수 길 사슬 + 급유 + 굽이](screenshots/T96o-stage40-finale.png) [45 U턴 길 + 맵 폭 수평 띠 + 줄지은 급유 5](screenshots/INBOX-stage45-wide-belt.png) |
| 10 | 51~55 | 마그네타(SGR) | 작고 아주 센 자기장(크게 꺾임) + 5초마다 퍼지는 위험 링. **자기장 행성의 강화판이 아니라 비슷하지만 다른 독립 기믹**(자기장과 자력은 다른 힘, SGR 링도 있음 — 2026-12-17 사람 결정. 자기장 행성 강화판 = 자기꼬리 행성, 마그네타 강화판 = 거대 플레어 마그네타, 3절) | `Planet_Magnetar` | ![magnetar](gimmicks/planets_magnetar.png) [화면](screenshots/T91-magnetar.png) [링 예고](screenshots/T91-magnetar-warn.png) |
| 11 | 56~60 | 중력 렌즈 | 렌즈(타원) 안에서 우주선 그림만 고리 위 화살표만큼 옮겨 보임(경계 20px 보간). 물리·판정은 실제 자리. 결과 패널 궤적 점선은 모든 스테이지 공통(T107), 렌즈 "보였던 길" 금색 점선은 56·57만, 준비 예시 점선은 56만 | `GravLens` | (코드 그림) [비행](screenshots/T97-grav-lens-flight.png) [예시 점선](screenshots/T97-grav-lens-preview.png) [결과 궤적](screenshots/T97-grav-lens.png) |
| 12 | 61~65 | 레이저 포대 (적) | 정해진 선(`aim_deg`·`reach`)을 4초마다 쏨: 1초 조준선 깜빡임 → 0.5초 빔, 빔(±10px)에 닿으면 실패 `LASER`. 포대 몸체도 충돌. 능력 무효 = 침묵, 보호막이 막음, 피날레 진입 뒤 멈춤 | `Turret_Laser` | ![turret_laser](gimmicks/space_turret_laser.png) [빔·예고](screenshots/T110a-turrets.png) |
| 12 | 61~65 | 추진 봉인탄 (적) | 4초마다 0.5초 포구 반짝임 → 탄이 260px/s로 곧게 `reach`까지. 맞으면 탄이 사라지고 추진 1초 잠김(TGF 잠김 재사용, 길 위에서도). 능력 무효 = 침묵, 보호막 = 대신 깨짐 | `Turret_Shell` | ![turret_shell](gimmicks/space_turret_shell.png) [잠김](screenshots/T110a-seal-lock.png) |
| 13 | 66~70 | 빙결탄 (적) | 4초마다 0.5초 연청 포구 반짝임 → 육각 결정 탄이 260px/s로 곧게. 맞으면 0.5초(30f) 그 자리에 멈춤(중력·추진·연료·접촉·능력 정지, 세계·위험물은 돎 — 멈춘 자리가 빔 위면 실패), 풀리면 같은 속도로 다시 감. 서리 = 속도를 잃음 / 빙결 = 시간을 잃음. 능력 무효 = 침묵, 보호막 = 대신 깨짐 | `Turret_Freeze` | ![turret_freeze](gimmicks/space_turret_freeze.png) [멈춤](screenshots/T110b-freeze.png) |
| 13 | 66~70 | 아군 급유선 | 5초마다 0.5초 초록 포구 반짝임 → 연료 캡슐이 180px/s로 곧게(잡는 반경 24, 옅은 원). 잡으면 연료 + 지급량 25%(상한 지급량), 길 위에서도. 몸체 충돌·아이템 대상 없음 | `Ally_Tanker` | ![ally_tanker](gimmicks/space_ally_tanker.png) [캡슐](screenshots/T110b-tanker.png) |
| 14 | 71~75 | 중력건 (적) | 정해진 선으로 행성에 탄(봉인탄과 같은 예고·속도, 우주선에 무해), 탄이 행성 표면에 닿은 때부터 3초(180f) 그 행성 중력 ×1.5(빨강) 또는 ×0.5(파랑) — 아이템 배율과 곱. 행성 둘레에 색 고리 + 남은 시간 호 + ▲/▼. 능력 무효 = 침묵, 피날레 중 효과 없음 | `Turret_Gun` | 몸체 = 봉인탄 포대 그림 [화면](screenshots/T118a-gun.png) |
| 14 | 71~75 | 구조 캡슐 (아군, 선택) | 안의 생명체가 보이는 캡슐이 "!" 말풍선과 함께 정해진 직선으로 12px/s 표류, 끝(×)에 닿으면 잃음. 닿으면(반경 22) 우주선 뒤에 줄로 끌려오고 추진 가속 ×0.75. 끄는 채 Goal = 구조(저장 `rescued`) → **구조 도감**에 그 칸의 생명체(12마리, 칸마다 다름) + 그 칸을 처음 구조할 때 우주선 아이템 1개. 칸 = 71·73·75·80·83·88·96·103·112·121(+ 예약 128·137). 다음 칸 플레이에는 영향 없음(옛 아군 보호는 2026-12-21 삭제) 테서랙트 칸은 본 맵 1·방에서 주황 점선 윤곽 + "!"만(잡을 수 없음), 본 맵 2에서 주황으로 나타나 frame 0부터 표류 (INBOX 2026-12-23 23:55, 사람 `13599f4`·`61f4b39`). | `Rescue_Capsule` | ![rescue_capsule](gimmicks/space_rescue_capsule.png) [표류](screenshots/T118a-rescue.png) [끌기](screenshots/T118a-tow.png) [88~121 다섯 칸](screenshots/TG-rescue-5-prep.png) [도감 12마리](screenshots/INBOX-rescue-12creatures.png) [구조 보상](screenshots/INBOX-rescue-clear.png) |
| 15 | 76~80 | 기믹 설치탄 (적) | 정해진 선으로 노랑 경고 탄(봉인탄과 같은 예고·속도, 우주선에 무해). 착탄 점(점선 원 + 설치될 기믹 아이콘, 생길 자리 점선 윤곽)에 닿은 때부터 4초(240f) 기존 기믹이 생김 — 자기장 영역(고정 방향 지자기)·바람 띠·플라즈마 폭풍(중력 없는 것만). 줄어드는 노랑 테두리 = 남은 시간(끝 0.5초 깜빡). 능력 무효 = 침묵(설치 없음), 피날레 중 없음 | `Turret_Deploy` + 자식 `Payload` | ![turret_deploy](gimmicks/space_turret_deploy.png) [날아감](screenshots/T118b-deploy-incoming.png) [자기장](screenshots/T118b-mag-on.png) [폭풍](screenshots/T118b-storm-on.png) |
| 16 | 81~90 | 주황 블랙홀 → 테서랙트 방 → 오렌지 요소 (T126a 엔진) | 주황 블랙홀(블랙홀 등급 중력·보라 링, 몸체만 주황) 코어에 닿으면 빛 줄 격자 방(본 맵 밖 먼 좌표, 고정 진입 자리·속도, frame·연료 탱크 1 이어짐)으로. 방 천체로 스윙바이해 포인트 셋(●▲◆) 중 하나에 닿으면 그 오렌지 요소(원본 물리 그대로 + 주황 + 빛 줄 격자 테)가 본 맵에 생기고 본 맵 준비 단계로(frame 0, 연료 다시 가득, 주황 블랙홀 닫힘). 본 맵 1 준비에서 후보 셋 자리 = 주황 점선 윤곽 + 기호. 틀린 포인트면 본 맵 해법 없음(`WRONGk`). 아이템은 본 맵 1·2 준비 단계(2026-12-17 — 본 맵 1 출발 때 건 것은 본 맵 2에서 못 풂, 방에서는 안 씀) | `BlackHole_Orange` · `TesseractRoom` + `TesseractPoint` · `TessOutline` | ![blackhole_orange](gimmicks/space_blackhole_orange.png) ![orange_veil](gimmicks/effects_orange_veil.png) [본 맵 1](screenshots/T126a-main1.png) [방](screenshots/T126a-room.png) [본 맵 2](screenshots/T126a-main2.png) · 85 웜홀 짝 요소(노드 여럿 `elements`, [본 맵 2](screenshots/T127e-stage85-main2.png)) · 86~ 단원 17: 방 안 달(들어가는 frame = 달 자리, [방](screenshots/T128a-stage86-room.png)) + 달 붙은 오렌지 행성 요소([본 맵 2](screenshots/T128a-stage86-main2.png)) |
| 20 | 101~ | 강화판 A: 용암 행성 · 액체질소 행성 · 가속 반사판 (T136a) | 원본 규칙 그대로 수치만 셈. 용암 = 열 영역 × 1.3·열 오름 × 1.7(사람 2026-12-30, 전 × 2), 액체질소 = 서리 영역 × 1.3·감속 × 2(겹치면 센 값 하나, 김 규칙 그대로), 가속 반사판 = 튕긴 뒤 × 1.2(원본 × 0.9) 뒤 스테이지 상한으로 자름. 판정 링 바깥 끊긴 링 = 강화 표시. **능력 무효 = 용암·액체질소는 열·서리 없음, 가속 → 보통 반사판** (INBOX 2026-12-22 09:20, [표](tasks/INBOX-ability-off-full.md)) | `Planet_Lava` · `Planet_Ln2` · `Reflector_Boost` | ![lava](gimmicks/planets_lava.png) ![ln2](gimmicks/planets_ln2.png) ![reflector_boost](gimmicks/space_reflector_boost.png) [원본과 나란히](screenshots/T136a-strong-a.png) |
| 21 | 106~ | 강화판 B: 밀리초 펄서 · 태양풍 폭풍 · 청색 거성 (T136b) | 원본 규칙 그대로 수치만 셈. 밀리초 펄서 = 켜짐·꺼짐 프레임 ÷ 2(위상 그대로, 2026-12-18 사람 결정 ÷3 → ÷2), 태양풍 = 바람 띠 가속 × 2(240), 청색 거성 = 몸체·영향권·코로나 × 1.4·세기 1,750만·플레어 켜짐 × 1.5. 끊긴 링·줄 = 강화 표시, 밀리초 펄서는 영향권 링도 자홍(2026-12-18 사람, 무효면 원본 파랑). **능력 무효 = 밀리초 펄서 원본 박자 · 태양풍 바람 없음 · 거성 태양 수치(몸체 크기 그대로)** (INBOX 2026-12-22 09:20, [표](tasks/INBOX-ability-off-full.md)) | `Pulsar_Ms` · `WindBelt_Solar` · `BlueGiant` | ![pulsar_ms](gimmicks/space_pulsar_ms.png) ![wind_solar](gimmicks/space_wind_solar.png) ![blue_giant](gimmicks/space_blue_giant.png) [원본과 나란히](screenshots/T136b-strong-b.png) · [거성](screenshots/T136b-strong-b-giant.png) |
| 22 | 111~ | 강화판 C: 혜성 · 초대질량 블랙홀 · 암흑 성운 (T141a) | 원본 규칙 그대로 위험·크기를 더함. 혜성 = 소행성 + 진행 반대쪽 꼬리(길이 140, 반폭 10, 우주선 중심 → `COMET`), 초대질량 = 세기 2,700만·영향권 390 + 도는 강착원반 고리(반경 180, 띠 ±6, 마주 본 틈 2개 각 60°, 6초에 한 바퀴 → `DISK`), 암흑 성운 = 숨김 반경 × 1.6 + 선을 따라 12 px/s 왕복. `COMET`·`DISK` 보호막 막음. **능력 무효 = 꼬리 없음 · 블랙홀 수치·고리 없음 · 제자리 원본 크기 구름, 숨김 없음** (INBOX 2026-12-22 09:20, [표](tasks/INBOX-ability-off-full.md)) | `Obstacle_Comet` · `BlackHole_Sm` · `DarkNebula` | ![space_comet](gimmicks/space_comet.png) ![space_blackhole_sm](gimmicks/space_blackhole_sm.png) ![space_dark_nebula](gimmicks/space_dark_nebula.png) · [스크린샷](screenshots/T141a-strong-c.png) |
| 23 | 116~ | 강화판 D: 반복 FRB · 캐링턴 폭풍 · 플라즈마 허리케인 (T141b) | 원본 규칙 그대로 박자·범위를 더함. 반복 FRB = 원본 박자(3초)마다 파면 3겹(30f 간격, 세기 같음, 겹마다 한 번 밂), 캐링턴 = 지자기 반주기 ÷ 2·회전 × 1.5(오로라 아랫단·바깥 링이 붉음, 코드 그림), 허리케인 = 위험 반경 × 1.3(`STORM`) + 바깥 회전 고리(반경 × 2.2 안이면 자기장처럼 속도 방향을 2.4 rad/s 돌림, 기본 반시계 = 소용돌이 방향). **능력 무효 = 반복 FRB·캐링턴 꺼짐 · 허리케인은 원본 크기 폭풍(고리 없음)** (INBOX 2026-12-22 09:20, [표](tasks/INBOX-ability-off-full.md)) | `Planet_FrbRep` · `GeoStorm_Carrington` · `PlasmaHurricane` | ![planets_frb_rep](gimmicks/planets_frb_rep.png) ![space_carrington](gimmicks/space_carrington.png) ![space_plasma_hurricane](gimmicks/space_plasma_hurricane.png) · [스크린샷](screenshots/T141b-strong-d.png) |
| 24 | 121~ | 강화판 E: 강화 블루 제트 · 초거대 제트 · 강화 TGF (T145a) | 원본 규칙 그대로 범위·세기·박자를 더함. 강화 블루 = 빔 반폭 26·끝 영향권 × 0.9·가속 450(원본 20·0.6·300) — 흰 심과 바깥 테두리, 초거대 = 반폭 32·끝 영향권 × 1.3(영향권 밖까지)·예고 30f(원본 60f)·켜짐 90f 그대로, `JET` — 바깥 진홍 겹, 강화 TGF = 영역 몸체 + 135·잠김 120f(원본 90·60f), 잠김은 긴 쪽이 남음 — 안쪽 끊긴 고리가 도는 두 겹 링. **능력 무효 = 꺼짐**(빔·섬광 없음) (INBOX 2026-12-22 09:20, [표](tasks/INBOX-ability-off-full.md)) | `Planet_JetBlueStrong` · `Planet_JetSuper` · `Planet_TgfStrong` | ![planets_jet_blue_strong](gimmicks/planets_jet_blue_strong.png) ![planets_jet_super](gimmicks/planets_jet_super.png) ![planets_jet_tgf_strong](gimmicks/planets_jet_tgf_strong.png) · [스크린샷](screenshots/T145a-strong-e.png) |
| 25 | 126~ | 강화판 F: 거대 요정 · 거대 플레어 마그네타 · 자기꼬리 행성 (T145b) | 원본 규칙 그대로 범위·세기·박자를 더함. 거대 요정 = 부채꼴 반각 60°(원본 40°)·열 × 2(0.8 → 1.6), 급유 그대로 — 번개 가닥이 더 많은 진홍 부채꼴, 거대 플레어 = 평소 5초 SGR 링 박자 그대로 셋째 차례마다 작은 링 대신 거대 링(속도·반폭 × 2, 끝 = 영향권 × 1.6), 1.5초 전 몸체가 부풀고 번쩍이는 예고, `FLARE` — 흰 굵은 링, 자기꼬리 = 원 영역 + 꼬리 물방울(배치 값 `tail_dir_deg`, 끝 = 중심에서 R + 260·끝 반폭 30), 도는 각도 × 1.25 — 오로라 빛 꼬리와 바깥 끊긴 링. **능력 무효 = 꺼짐**(부채꼴·영역·링 없음) (INBOX 2026-12-22 09:20, [표](tasks/INBOX-ability-off-full.md)) | `Planet_SpriteGiant` · `Planet_MagnetarFlare` · `Planet_Magtail` | ![planets_sprite_giant](gimmicks/planets_sprite_giant.png) ![planets_magnetar_flare](gimmicks/planets_magnetar_flare.png) ![planets_magtail](gimmicks/planets_magtail.png) · [스크린샷](screenshots/T145b-strong-f.png) |
| 26 | 129~ | 강화판 G: 강화 테서랙트 · 불안정 웜홀 (T145c) | 강화 테서랙트 = 81~90 구조·판정·연료·아이템 그대로, `TesseractRoom.strong`이면 붉은 주황 칠(블랙홀 그림·중력장 링·윤곽·방·포인트·오렌지 요소 × 색조 (1, .64, .70)) — 방 포인트 요소로 그때까지 나온 강화판을 고르는 건 스테이지(129~). 불안정 웜홀 = 입구 하나 + 출구 둘(A 청록·B 자홍, 출구 전용), 들어간 frame에 g = (frame + 위상) mod 240 < 120이면 A, 아니면 B(도착 속도·쿨다운 = 원본), 입구 테두리가 열린 출구 색으로 흔들리고 바뀌기 30f 전 다음 색이 깜박임, 출구마다 "A"/"B" + 남은 박자 호. **능력 무효 = 원본 웜홀(출구 A 고정)** | `TesseractRoom.strong` · `WormholeEndpoint`(`unstable`·`exit_only`·`beat_source`) | ![space_blackhole_redorange](gimmicks/space_blackhole_redorange.png) ![space_wormhole_unstable](gimmicks/space_wormhole_unstable.png) · [진열](screenshots/T145c-strong-g.png) [본 맵 1](screenshots/T145c-strong-tess.png) |
| 27 | 131~ | 강화판 H: 연사 포대 · 역중력건 · 극저온탄 (T151a) | 원본 규칙 그대로 한 겹을 더함. 연사 = 예고 1초 뒤 20f 발사 × 3(사이 20f 꺼짐, 반폭·주기 그대로, 남은 발수 눈금 셋), 역중력건 = 맞은 행성 중력 × −0.8을 3초(바깥 화살표 링, 아이템 배율과 곱 — 역중력 아이템과 겹치면 다시 당김), 극저온탄 = 멈춤 45f + 맞은 자리에 서리 원판(반지름 80, 3초, 감속 = 얼음 행성, 겹치면 센 값 하나, 화염·용암 열과 겹치면 김). **능력 무효 = 침묵** (INBOX 2026-12-22 09:20, [표](tasks/INBOX-ability-off-full.md)) | `Turret.strong`(`Turret_Rapid`·`Turret_GunRev`·`Turret_Cryo`) · `CryoFrost.gd` | ![space_turret_rapid](gimmicks/space_turret_rapid.png) ![space_turret_gunrev](gimmicks/space_turret_gunrev.png) ![space_turret_cryo](gimmicks/space_turret_cryo.png) [원본과 나란히](screenshots/T151a-strong-h.png) |
| 28 | 131~ | 강화판 I: 확산 봉인탄 · 강화 설치탄 · 아인슈타인 링 (T151b) | 원본 규칙 그대로 한 겹을 더함. 확산 봉인탄 = 직접 맞으면 그 자리에서, 아니면 사거리 끝에서 터짐(반지름 90, 0.2초), 닿으면 추진 잠김 90f(탄 하나에 한 번, 보호막이 한 번 막음) — 터질 자리는 늘 점선 원. 강화 설치탄 = 같은 자리·4초에 강화판 기믹(태양풍 띠 · 자기꼬리 영역(행성 없음, 원 + 꼬리, 회전 × 1.25) · 허리케인) — 어두운 주황 탄, 아이콘 위 겹화살촉. 아인슈타인 링 = 원 안에서 우주선이 **똑같은 상 둘**(±어긋남)로 보이고, **두 상이 함께 링마다 정한 각(`turn_deg`, +40° 또는 −15°)만큼 머리를 돌려 그쪽으로 꺾여 날아감**(2026-12-24 사람 결정 — 옛 "가운데 = 진짜"가 너무 쉬웠음, 이제 두 상의 가운데 ≠ 진짜) · 가장자리 20px에서 진짜 자리로 모임(표시 없음, 물리·판정 그대로). 그림 = 보랏빛 유리 + 소용돌이 내부(2026-12-24). **능력 무효 = 포대 둘 침묵 · 링은 상 하나(원본 렌즈 수준)** (INBOX 2026-12-22 09:20, [표](tasks/INBOX-ability-off-full.md)) | `Turret.strong`(`Turret_Burst`·`Turret_DeployStrong`) · `MagtailZone` · `EinsteinRing` | ![space_turret_burst](gimmicks/space_turret_burst.png) ![space_turret_deploy_strong](gimmicks/space_turret_deploy_strong.png) ![space_einstein_ring](gimmicks/space_einstein_ring.png) [원본과 나란히](screenshots/T151b-strong-i.png) · [설치물](screenshots/T151b-strong-i-deploy.png) |
| 29 | 146~ | 이중 테서랙트 (T157) | 한 맵에 주황 블랙홀 둘: 본 맵 1 → 방 A → 본 맵 2 → 방 B → 본 맵 3. 방 A 포인트 요소가 본 맵 2부터, 방 B 포인트 요소가 본 맵 3에 생김(앞 요소는 그대로). **방 순서 자유(INBOX 2026-12-27 15:22):** 본 맵 1부터 두 문 다 열림(중력·코어), 먼저 들어간 방이 첫 방, 남은 문이 본 맵 2의 문(별 해법은 정석 A → B). 본 맵마다 frame 0 준비 단계·연료 다시, 별·정거장·캡슐은 본 맵 3만. 강화 여부는 방마다. **초강화(T161d, 150):** `TesseractRoom.hyper` = 검은 문(기운 정사각 두 겹) + ACC 방·포인트, 본 맵 2에 남은 문이 frame 0부터 붕괴 블랙홀로 끌려가(8초, s²) 지평선에 닿으면 삼켜짐 | `TesseractRoom`(`room_id`·`hyper`) ×2 · `BlackHole_Orange`(`room_id`) ×2 | ![space_blackhole_orange](gimmicks/space_blackhole_orange.png) → ![space_blackhole_tess_collapse](gimmicks/space_blackhole_tess_collapse.png) [본 맵 1](screenshots/T157-double-tesseract.png) · [방 B](screenshots/T157-roomB.png) · [본 맵 3](screenshots/T157-main3.png) · [초강화 끌림](screenshots/T161d-hyper-tess-pull.png) |
| 30 | 150 | 붕괴 블랙홀 (T161a, 150 중심 초강화판) | frame 0부터 자람: 지평선 24 → 150 · 영향권 390 → 1100 · 세기 2,700만 → 9,000만(제한 시간에 다 자람, 스테이지 export). 지평선에 닿은 행성·위성·블랙홀은 그 프레임부터 사라짐(중력·충돌 꺼짐, 20f 동안 끌려가며 작아지는 그림). 우주선 중심이 지평선 안 → `BLACK_HOLE`, 제한 시간까지 피날레에 못 들어가면 → `COLLAPSE`(보호막 못 막음). 피날레 진입 다음 프레임부터 나이 = `finale_u` + 진입 뒤 프레임(진입 기준 성장, 최대 ×1.6). 남은 시간 = 다 자란 지평선 자리의 옅은 주황 점선 원. 피날레 중 Goal에 다가가면 흰 번짐(실패 = 되돌림). **아이템 대상 아님**(판의 시계) | `CollapseHole` · `Whiteout`(그림) | ![space_blackhole_collapse](gimmicks/space_blackhole_collapse.png) · [작을 때](screenshots/T161a-collapse-early.png) · [다 자람](screenshots/T161a-collapse-full.png) |

**포대 발사 주기 숫자(INBOX 2026-12-23 00:05, 그림만):** 쏘는 포대 전부(위 12~15·27·28행 + 아군 급유선)는 쏘는 방향 반대편 몸체 옆에 다음 발사(실제로 빔·탄이 나가는 frame, 연사 = 첫 발)까지 남은 초를 올림한 정수로 보인다. 마지막 1초 빨강, 급유선은 아군 초록, 능력 무효·피날레 뒤 숨김. ![포대 숫자](screenshots/INBOX-turret-countdown.png) — [설계](tasks/INBOX-turret-countdown.md)

**아이템:** ![gravity_up](gimmicks/ui_item_gravity_up.png) ![gravity_down](gimmicks/ui_item_gravity_down.png) ![gravity_off](gimmicks/ui_item_gravity_off.png) ![gravity_invert](gimmicks/ui_item_gravity_invert.png) ![ability_off](gimmicks/ui_item_ability_off.png) ![fuel_boost](gimmicks/ui_item_fuel_boost.png) ![shield](gimmicks/ui_item_shield.png)

중력 강화(×1.5) · 중력 약화(×0.5) · 중력 제거(×0) · 역중력(×−1) · 능력 무효 · 연료 1.5배 · 보호막.

## 2. 계획됨 (아직 구현 안 함)

| 구간 | 기믹 | 한 줄 규칙 | 출처 |
|---|---|---|---|
| 150 이후 | 수집품: 황도 12궁 숨은 별자리 | Goal과 다른 곳에 숨은 별자리에 닿으면 획득. 찾은 뒤에는 선 + 궁 기호가 보임. 보상 = **우주선 스킨**(별 30/60/90/120/150 = 푸른 불꽃·몸체 2·보라 불꽃·몸체 3·흰 불꽃, 12궁 모두 = "성좌의 빛", 2026-12-14 INBOX) | ideas 12절 · PLAN TS |
| 150 이후 | 펫(구조 6마리부터, 구한 친구만. INBOX 2026-12-21, 사람 2026-12-28) | 꾸미기 화면에서 장착하면 우주선 곁을 따라다님. 연료가 떨어지면 확률적으로 조금 보충, 위험으로 터질 때 확률적으로 펫 색 보호막. 판마다 시드, 검사·리플레이는 펫 없음 — PLAN TS | - |
| 정하지 않음(140 STOP 뒤 사람 결정) | 아이템: 반사 코팅 | 행성(몸체가 있는 중력원)에 걸면 우주선이 그 몸체에 부딪혀도 터지지 않고 **튕겨 나감** — 속도 크기 그대로(×1.0), 방향은 표면 법선 거울 반사(반사판 ×0.9·가속 반사판 ×1.2 사이; ×1.0이라 표면에서 탈출 속도 이상 → 다시 붙잡히지 않음). **한 번만**: 첫 충돌에서 튕기면 벗겨지고 다음 충돌은 원래대로 실패. 목적 = 스치기·튕겨 꺾기 지름길. 등장 시점·1~140 재검사 여부·보상 경로·아이콘·`max_speed` 상한과의 관계는 사람이 나중에 정함 | INBOX 2026-12-22 15:10 |

## 3. 강화판 후보 (101~부터, 사람 결정: 후보는 결국 전부 쓴다)
91~100은 1~90 기믹만 섞고, 강화판은 101~부터 **입문 스테이지 없이** 처음부터 실전 난이도로 섞여 나온다. 푸는 순서·난이도 기준·이중 테서랙트 잇는 방식 = PLAN "91~ 계획 결정"(2026-12-13 사람 결정).
**배치(T134, 2026-12-16):** 101~105 = 용암·액체질소·가속 반사판(T136a) · 106~110 = 밀리초 펄서·태양풍 폭풍·청색 거성(T136b) — 수치 시작안은 `docs/superpowers/specs/2026-12-16-stage101-110-ideas.md` 1절. **(T139, 2026-12-18)** 111~115 = 혜성·초대질량 블랙홀·암흑 성운(T141a) · 116~120 = 반복 FRB·캐링턴 폭풍·플라즈마 허리케인(T141b) · 121~128 = 번개 셋 → 거대 요정·거대 플레어 마그네타·자기꼬리 행성(시작안) — 수치 시작안은 `docs/superpowers/specs/2026-12-18-stage111-120-ideas.md` 1절. **(T144, 2026-12-20)** 121~125 = 강화 블루 제트·초거대 제트·강화 TGF(T145a) · 126~128 = 거대 요정·거대 플레어 마그네타·자기꼬리 행성(T145b) · 129 강화 테서랙트·130 불안정 웜홀(T145c, 규칙 한 겹 그룹 시작) — 수치 시작안은 `docs/superpowers/specs/2026-12-20-stage121-130-ideas.md` 1절. **(T149, 2026-12-22)** 131~135 = 연사 포대·역중력건·극저온탄(T151a) · 136~140 = 확산 봉인탄·강화 기믹 설치탄·아인슈타인 링(T151b) — 규칙 한 겹 그룹 끝, 수치 시작안은 `docs/superpowers/specs/2026-12-22-stage131-140-ideas.md` 1절(연사는 정해진 선 3연발만, 조준형·회전은 안 만듦).
원칙: **규칙은 같고 수치·범위가 세진다.** 디자인은 실루엣은 같게, 색을 더 극단으로, 겹을 하나 더.
**130에서 반드시 멈추는 게 아니다**(사람, 2026-12-10). 130에 다 못 넣은 후보는 그 뒤 스테이지에서 쓴다. 장기적으로 아이디어는 많을수록 좋다 — 새 후보가 생기면 이 표에 계속 붙인다.

### 기존 기믹
| 원본 | 강화판 | 강화 내용(안) | 디자인 단서 | 그림 (원본 → 강화판) |
|---|---|---|---|---|
| 화염 행성 | 용암 행성 ✅ T136a 구현(1절) | 열 영역이 넓고 열이 1.7배 빨리 오름 | 검은 지각 사이로 흐르는 용암, 더 짙은 붉은빛 | ![planets_blaze](gimmicks/planets_blaze.png) → ![planets_lava](gimmicks/planets_lava.png) |
| 얼음(서리) 행성 | 액체질소 행성 ✅ T136a 구현(1절) | 감속이 2배, 영역도 넓음 | 흰-연청색, 흘러내리는 하얀 냉기 안개 | ![planets_frost](gimmicks/planets_frost.png) → ![planets_ln2](gimmicks/planets_ln2.png) |
| 태양 | 청색 거성 ✅ T136b 구현(1절) | **크기·범위·열을 강화**: 몸체·영향권·코로나가 커지고 플레어가 길어짐. 세기는 시작안 1,750만(태양 1,600만) — 몸체가 커서 최대 당김은 블랙홀보다 훨씬 약하게 유지 | 흰색에서 파란색, 더 큰 코로나 | ![space_sun](gimmicks/space_sun.png) → ![space_blue_giant](gimmicks/space_blue_giant.png) |
| 블랙홀 | 초대질량 블랙홀 ✅ T141a 구현(1절) | **세기를 강화**: 시작안 2,700만(블랙홀 1,800만의 1.5배 = 중력 강화 아이템 배율), 영향권 확대, 도는 강착원반 링은 위험(틈으로 통과). 최대 당김은 게임에서 가장 셈 | 더 크고 짙은 남보라 강착원반 + 진홍·자홍 가장자리(2026-12-19 사람: 테서랙트 주황과 구분) | ![space_blackhole](gimmicks/space_blackhole.png) → ![space_blackhole_sm](gimmicks/space_blackhole_sm.png) |
| 펄서 | 밀리초 펄서 ✅ T136b 구현(1절) | 켜짐·꺼짐 박자가 빠름(÷2, 2026-12-18 ÷3에서 늦춤) | 빛줄기 4줄기(X자) + 회전 잔상 호 + 흰→자홍 색(2026-12-17 다시 그림) | ![space_pulsar](gimmicks/space_pulsar.png) → ![space_pulsar_ms](gimmicks/space_pulsar_ms.png) |
| 소행성 | 혜성 ✅ T141a 구현(1절) | 몸통 외에 꼬리도 위험 | 타들어 가는 푸른 꼬리(깜빡이는 띠·불티·일렁이는 코마, 2026-12-19 INBOX) | ![space_asteroid_a](gimmicks/space_asteroid_a.png) → ![space_comet](gimmicks/space_comet.png) |
| 가스 구름 | 암흑 성운 ✅ T141a 구현(1절) | 더 크고, 천천히 떠다님 | 거의 검은 보라색, 가장자리만 희미하게 빛남 | ![space_gas_cloud](gimmicks/space_gas_cloud.png) → ![space_dark_nebula](gimmicks/space_dark_nebula.png) |
| 플라즈마 폭풍 | 플라즈마 허리케인 ✅ T141b 구현(1절) | 더 크고, 주변에 회전 영역 | 나선 팔이 더 많고 진한 분홍 | ![space_plasma_storm](gimmicks/space_plasma_storm.png) → ![space_plasma_hurricane](gimmicks/space_plasma_hurricane.png) |
| 지자기 폭풍 | 캐링턴 폭풍 ✅ T141b 구현(1절, 코드 그림) | 방향이 더 자주 뒤집히고 회전도 셈 | 오로라가 붉은색까지 번짐 | ![space_geo_storm](gimmicks/space_geo_storm.png) → ![space_carrington](gimmicks/space_carrington.png) |
| 바람 띠 · 금성 바람 | 태양풍 폭풍 ✅ T136b 구현(1절, 직선 띠만) | 가속이 2배 | 화살 점이 더 빽빽하고 빠름(금빛) + 긴 변 바깥 끊긴 줄 | ![planets_venus_wind](gimmicks/planets_venus_wind.png) → ![space_wind_solar](gimmicks/space_wind_solar.png) |
| FRB | 반복 FRB ✅ T141b 구현(1절) | 파면이 2~3겹 연달아 퍼짐 | 동심원이 겹겹이 · 짙은 에메랄드 몸체·파면 + 짙은 청록 뒤 겹(2026-12-20 사람: 원본 아쿠아마린과 한눈에 구분, 무효면 원본 색) | ![planets_frb_planet](gimmicks/planets_frb_planet.png) → ![planets_frb_rep](gimmicks/planets_frb_rep.png) |
| 붉은 요정 | 거대 요정 ✅ T145b 구현(1절) | 급유 영역이 넓지만 열도 더 쌓임 | 번개 가닥이 더 많음 | ![planets_sprite](gimmicks/planets_sprite.png) → ![planets_sprite_giant](gimmicks/planets_sprite_giant.png) |
| 블루 제트 | 강화 블루 제트 ✅ T145a 구현(1절) | 빔이 길고 가속이 셈 | 빔이 더 굵고 흼 | ![planets_jet_blue](gimmicks/planets_jet_blue.png) → ![planets_jet_blue_strong](gimmicks/planets_jet_blue_strong.png) |
| 자이언트 제트 | 초거대 제트 ✅ T145a 구현(1절) | 빔이 굵고 길며 예고가 짧음 | 기둥 두 겹 | ![planets_jet_giant](gimmicks/planets_jet_giant.png) → ![planets_jet_super](gimmicks/planets_jet_super.png) |
| TGF | 강화 TGF ✅ T145a 구현(1절) | 섬광 영역이 넓고 잠김이 2초 | 섬광 별이 더 큼 | ![planets_jet_tgf](gimmicks/planets_jet_tgf.png) → ![planets_jet_tgf_strong](gimmicks/planets_jet_tgf_strong.png) |
| 웜홀 | 불안정 웜홀 ✅ T145c 구현(1절) | 정해진 주기로 출구가 두 곳을 번갈아 바뀜 | 흔들리는 테두리, 출구에 박자 표시 | ![space_wormhole](gimmicks/space_wormhole.png) → ![space_wormhole_unstable](gimmicks/space_wormhole_unstable.png) |
| 반사판 | 가속 반사판 ✅ T136a 구현(1절) | 튕길 때 속도가 붙음(×1.2) | 금색 테두리 | ![space_reflector](gimmicks/space_reflector.png) → ![space_reflector_boost](gimmicks/space_reflector_boost.png) |
| 자기장 행성 | 자기꼬리 행성 ✅ T145b 구현(1절) | 영역이 원이 아니라 **한쪽으로 길게 늘어진 물방울(꼬리) 모양**(꼬리 방향 = 배치 값). 안 규칙은 원본과 같음(속력 그대로·방향만 돎), 도는 각도만 조금 더(시작안 ×1.2~1.3 — 마그네타처럼 크게 꺾지 않음). 판단 = 꼬리를 따라 길게 휘기 vs 꼬리를 가로질러 짧게 스치기. 능력 무효 = 꺼짐(2026-12-22 09:20, 12-17 "원본 수준"을 뒤집음). 2번 그룹(범위). C13 자기장 영역 겹침 검사가 물방울도 다루게 하는 건 구현 태스크 때(2026-12-17 INBOX, 사람 결정) | 원본 실루엣 + 색 더 극단 + 겹 하나 더(자기력선 겹·오로라 빛 꼬리), 판정 링 바깥 끊긴 링. 모티프 = 지구 자기권 꼬리(magnetotail) | ![planets_magnet](gimmicks/planets_magnet.png) → ![planets_magtail](gimmicks/planets_magtail.png) |
| 마그네타 | 거대 플레어 마그네타 ✅ T145b 구현(1절) | 평소 5초 위험 링은 그대로, 몇 번에 한 번 **훨씬 크고 빠른 거대 링**(1~2초 전 표면이 부풀고 번쩍이는 예고). "작은 링은 버티고 큰 링 전에 빠져나가기". 2번 그룹(박자·범위). 겹침 확인: 반복 FRB = 미는 파면(안 죽음)·강화 TGF = 영역 섬광 잠김·캐링턴 = 회전 방향 뒤집힘 → 거대 링만 "닿으면 실패하는 퍼지는 링"이라 감각이 다름(2026-12-16 INBOX, 사람 결정) | 몸체가 부풀고 링이 더 굵고 흼, 모티프 = SGR 1806-20 거대 플레어(2004) | ![planets_magnetar](gimmicks/planets_magnetar.png) → ![planets_magnetar_flare](gimmicks/planets_magnetar_flare.png) |
| 중력 렌즈 | 아인슈타인 링 ✅ T151b 구현(1절, 코드 그림) (2026-12-20 사람: 다시 넣음 — 12-13 "버림"을 뒤집음, 규칙 한 겹 그룹·보기 어긋남, 자리 = 131~140, 2026-12-21 사람 확정) | 렌즈 구역 안에서 우주선 그림이 **둘 이상의 상**(±어긋남, 두 상이 함께 `turn_deg`만큼 꺾여 날아감 — 2026-12-24)으로 보이고, 구역 경계에서 상들이 진짜 자리로 모여 하나가 됨(경계 보간). 물리·판정은 늘 실제 자리(T97 규약). 진짜 구분 장치 없음 — 렌즈 밖에서 하나로 보이는 것이 답. 능력 무효 = 원본 렌즈 수준(상 하나 어긋남) | 원본 유리 렌즈를 보랏빛으로 + 안쪽 공간이 천천히 도는 소용돌이로 비틀림(셰이더 `swirl`·`spin`, 2026-12-24 사람 결정 — 옛 금색 띠는 액자처럼 읽혀 버림, [설계](superpowers/specs/2026-12-24-einstein-ring-swirl-design.md)). 능력 무효 = 원본 렌즈 그림 | ![space_grav_lens](gimmicks/space_grav_lens.png) → ![space_einstein_ring](gimmicks/space_einstein_ring.png) |

**강화판 A 원본과 나란히(T136a):** 윗줄 = 원본 → 강화판, 아랫줄 = 능력 무효를 쓴 강화판(옛 규칙 "원본 수준" 그림 — 2026-12-22부터 꺼짐, [새 진열](screenshots/INBOX-ability-off-full.png)) · 반사판 → 가속 반사판

![T136a 원본과 강화판](screenshots/T136a-strong-a.png)

**강화판 B 원본과 나란히(T136b):** 왼쪽 = 원본 → 가운데 = 강화판 → 오른쪽 = 능력 무효를 쓴 강화판(옛 규칙 "원본 수준" 그림 — 2026-12-22부터 꺼짐, [새 진열](screenshots/INBOX-ability-off-full.png)). 위 = 펄서 · 아래 = 바람 띠 / 거성 그림 = 태양 → 청색 거성 → 무효(코로나·영향권만 태양 크기)

![T136b 원본과 강화판](screenshots/T136b-strong-b.png)

![T136b 태양과 청색 거성](screenshots/T136b-strong-b-giant.png)

**강화판 C 원본과 나란히(T141a):** 왼쪽 = 원본 → 가운데 = 강화판 → 오른쪽 = 능력 무효를 쓴 강화판(옛 규칙 "원본 수준" 그림 — 2026-12-22부터 꺼짐, [새 진열](screenshots/INBOX-ability-off-full.png)). 위 = 소행성 → 혜성(꼬리) · 아래 = 가스 구름 → 암흑 성운(× 1.6, 테 = 숨김 경계) / 블랙홀 그림 = 블랙홀 → 초대질량(남보라·진홍 고리·틈 2개, 영향권 390) → 무효(블랙홀 수치, 고리 없음)

![T141a 원본과 강화판](screenshots/T141a-strong-c.png)

**혜성 꼬리 확대(2026-12-19 INBOX 다시 그림):** 소행성 → 혜성(먼지 띠·판정 띠 반폭 10·길이 140 끝 반원·이온 심·불티·코마, 프레임마다 흔들림) → 무효(꼬리 없음)

![혜성 꼬리 확대](screenshots/INBOX-comet-tail.png)

![T141a 블랙홀과 초대질량 블랙홀](screenshots/T141a-strong-c-smbh.png)

**강화판 D 원본과 나란히(T141b):** 왼쪽 = 원본 → 가운데 = 강화판 → 오른쪽 = 능력 무효를 쓴 강화판(옛 규칙 "원본 수준" 그림 — 2026-12-22부터 꺼짐, [새 진열](screenshots/INBOX-ability-off-full.png)). FRB 그림 = 같은 프레임(첫 파면 나이 45f): 반복 FRB만 30f 뒤 겹(푸른 청록)이 따라옴 / 아래 그림 위 = 지자기 → 캐링턴(붉은 아랫단·바깥 링, 남은 초 점이 반) · 아래 = 플라즈마 폭풍 → 허리케인(× 1.3 + 화살촉이 도는 바깥 고리)

![T141b 반복 FRB](screenshots/T141b-strong-d-frb.png)

![T141b 캐링턴과 허리케인](screenshots/T141b-strong-d.png)

**강화판 E 원본과 나란히(T145a):** 왼쪽 = 원본 → 가운데 = 강화판 → 오른쪽 = 능력 무효를 쓴 강화판(옛 규칙 "원본 수준" 그림 — 2026-12-22부터 꺼짐, [새 진열](screenshots/INBOX-ability-off-full.png)). 줄 = 블루 제트 · 자이언트/초거대 제트 · TGF. 첫 그림 = 켜진 기둥·섬광 프레임, 둘째 = 예고 프레임(같은 나이에 원본은 예고 중, 초거대는 아직 점선만 — 예고가 반)

![T145a 강화판 E 켜짐](screenshots/T145a-strong-e.png)

![T145a 강화판 E 예고](screenshots/T145a-strong-e-warn.png)

**강화판 F 원본과 나란히(T145b):** 왼쪽 = 원본 → 가운데 = 강화판 → 오른쪽 = 능력 무효를 쓴 강화판(옛 규칙 "원본 수준" 그림 — 2026-12-22부터 꺼짐, [새 진열](screenshots/INBOX-ability-off-full.png)). 줄 = 붉은 요정/거대 요정 · 마그네타/거대 플레어 · 자기장 행성/자기꼬리. 첫 그림 = 거대 링 차례(나이 12, 원본·무효는 같은 나이의 작은 링), 둘째 = 거대 링 45f 전 예고(가운데 몸체가 부풂, 원본은 평소 링 예고)

![T145b 강화판 F 거대 링](screenshots/T145b-strong-f.png)

![T145b 강화판 F 예고](screenshots/T145b-strong-f-warn.png)

**강화판 G 원본과 나란히(T145c):** 위 = 주황 블랙홀(원본) → 붉은 주황(강화 테서랙트). 아래 = 원본 웜홀 짝 → 불안정 웜홀(frame 210: B 열림, 30f 뒤 A — 바깥 청록 깜박임) → 능력 무효를 쓴 불안정 웜홀(원본 수준: A 고정, B 흐림). 둘째 = 강화 테서랙트 본 맵 1(붉은 주황 블랙홀·윤곽)

![T145c 강화판 G](screenshots/T145c-strong-g.png)

![T145c 강화 테서랙트 본 맵 1](screenshots/T145c-strong-tess.png)

**중력 기준 메모(2026-12-10 사람 세션):** 당김 = 세기 ÷ 거리². 체감 차이는 세기보다 **얼마나 가까이 갈 수 있느냐**에서 나온다 — 태양(1,600만, 코로나 때문에 100 밖) 최대 약 1,600 / 블랙홀(1,800만, 40까지) 최대 약 11,250. 그래서 청색 거성은 크기·범위로, 초대질량 블랙홀은 세기로 강화한다. 최대 당김 순서: 행성 < 청색 거성 ≈ 태양 < 블랙홀 < 초대질량 블랙홀. 수치는 구현할 때 시뮬로 확정. **기존 태양·블랙홀 수치는 바꾸지 않는다**(사람 결정 — 바꾸면 그 천체가 있는 모든 스테이지의 해답을 다시 찾아야 함).

### 계획된 기믹
| 원본 | 강화판 | 강화 내용(안) | 그림 (원본 → 강화판) |
|---|---|---|---|
| 레이저 포대 | 연사 포대 ✅ T151a 구현(1절) | 20f 발사 × 3(사이 20f), 정해진 선만(회전·조준형은 안 만듦) | ![space_turret_laser](gimmicks/space_turret_laser.png) → ![space_turret_rapid](gimmicks/space_turret_rapid.png) |
| 중력건 | 역중력건 ✅ T151a 구현(1절) | 맞은 행성 중력 × −0.8을 3초 — 밀어냄 | ![space_turret_shell](gimmicks/space_turret_shell.png) → ![space_turret_gunrev](gimmicks/space_turret_gunrev.png) |
| 빙결탄 | 극저온탄 ✅ T151a 구현(1절) | 멈춤 45f, 맞은 자리에 서리 영역(반지름 80, 3초)이 남음 | ![space_turret_freeze](gimmicks/space_turret_freeze.png) → ![space_turret_cryo](gimmicks/space_turret_cryo.png) |
| 추진 봉인탄 | 확산 봉인탄 ✅ T151b 구현(1절) | 사거리 끝(또는 맞은 자리)에서 반지름 90으로 터져 닿으면 90f 잠금 | ![space_turret_shell](gimmicks/space_turret_shell.png) → ![space_turret_burst](gimmicks/space_turret_burst.png) |
| 기믹 설치탄 | 강화 설치탄 ✅ T151b 구현(1절) | 강화판 기믹(태양풍 띠·자기꼬리 영역·허리케인)을 설치 | ![space_turret_deploy](gimmicks/space_turret_deploy.png) → ![space_turret_deploy_strong](gimmicks/space_turret_deploy_strong.png) |
| 테서랙트 | 이중 테서랙트 ✅ T157 엔진 구현(1절) | 한 맵에 주황 블랙홀 2개(중첩 아님): 본 맵 → 방 1 → 본 맵 → 방 2 → 본 맵, 포인트 2개를 차례로 고름. 146~149에 단계적으로(일반 2 → 강화 1 + 일반 1 → 강화 2), 150은 초강화 이중 테서랙트(2026-12-21 사람 결정). 각 맵은 작게. 직렬(1의 요소가 2로 가는 길) · 병렬(두 요소가 함께 있어야 Goal). **배치(T154):** 146 일반 2 직렬 · 147 일반 2 병렬 · 148 강화 1 + 일반 1 · 149 강화 2, 엔진 = T157(본 맵 1024×576 × 3층) | ![space_blackhole_orange](gimmicks/space_blackhole_orange.png) → 그림 새로 없음(같은 주황 블랙홀 둘, 방 B 문은 MAIN1에 흐린 몸체 + 점선 고리) |

![T157 이중 테서랙트 본 맵 1(방 B 문·후보 흐림)](screenshots/T157-double-tesseract.png) ![T157 본 맵 2](screenshots/T157-main2.png)
| 테서랙트 | 강화 테서랙트(옛 이름 "변형 오렌지") ✅ T145c 구현(1절) | 방 포인트가 그때까지 나온 **강화판 기믹**을 본 맵에 만들어 줌(구조는 81~90과 같음). 그림 = 일반 테서랙트에 붉은 기(주황 → 붉은 주황). 세기·방향만 바꾼 별도 오렌지 요소는 안 만듦 | ![space_blackhole_orange](gimmicks/space_blackhole_orange.png) → ![space_blackhole_redorange](gimmicks/space_blackhole_redorange.png) |

**강화판 H 원본과 나란히(T151a):** 왼쪽 = 원본 → 가운데 = 강화판 → 오른쪽 = 능력 무효를 쓴 강화판(옛 규칙 "원본 수준" 그림 — 2026-12-22부터 꺼짐, [새 진열](screenshots/INBOX-ability-off-full.png)). 줄 = 레이저/연사 · 중력건/역중력건 · 빙결탄/극저온탄. 첫 그림 = 나이 70(첫 발), 둘째 = 나이 150(셋째 발 — 원본은 이미 꺼짐)

![T151a 강화판 H 첫 발](screenshots/T151a-strong-h.png)

![T151a 강화판 H 셋째 발](screenshots/T151a-strong-h-third.png)

**강화판 I 원본과 나란히(T151b):** 왼쪽 = 원본 → 가운데 = 강화판 → 오른쪽 = 능력 무효를 쓴 강화판(옛 규칙 "원본 수준" 그림 — 2026-12-22부터 꺼짐, [새 진열](screenshots/INBOX-ability-off-full.png)). 첫 그림 = 봉인탄/확산 봉인탄(터짐) · 바람 띠/태양풍 띠 설치 · 렌즈/아인슈타인 링(보호막·잠김·얼음도 두 상에 같이). 둘째 = 터지기 전(점선 원). 셋째 = 자기장/자기꼬리 영역 · 폭풍/허리케인 설치, 넷째 = 설치 전 윤곽

![T151b 강화판 I](screenshots/T151b-strong-i.png)

![T151b 강화판 I 터지기 전](screenshots/T151b-strong-i-warn.png)

![T151b 강화판 I 설치물](screenshots/T151b-strong-i-deploy.png)

![T151b 강화판 I 설치 전](screenshots/T151b-strong-i-deploy-warn.png)

### 초강화판 — 150 전용 최상위판 (2026-12-21 INBOX 18:05·18:15, 사람 결정 · T159 추천 2026-12-26)
Stage 150에만 나오는 **강화판보다 한 단계 더 센 판**. **후보 전부·판정·대안 = 141~150 아이디어 문서 9절(T159, 2026-12-26 — 사람 결정 대기, 추천으로 진행; 2026-12-27 사람이 구성을 고침, 표 아래 "150 구성 바꿈").** 모든 기믹이 아니라 추려서 몇 개만 만들고, 150에는 초강화판 기믹만 나온다. **초강화 이중 테서랙트는 꼭 넣는다.** 후보 목록·추천 3~5개·동작 시작안은 141~150 아이디어 문서에서 적고 사람이 고른다(140 STOP 뒤). 고르는 기준: 엔딩 직전 마지막 판에 어울림 · 이중 테서랙트와 겹쳐도 읽힘 · 강화판과 그림·동작이 한눈에 다름.

| 강화판 | 초강화판 | 내용(안) | 그림 (강화판 → 초강화판) |
|---|---|---|---|
| 이중 테서랙트 | 초강화 이중 테서랙트 ✅ T161d 구현 | 방 포인트 요소 = **초강화판**(스테이지가 고름, 요소 자체 칠 그대로 + 주황 격자 베일), **문 B가 본 맵 2(층 2) frame 0부터 붕괴 블랙홀 중심으로 점점 빨리 끌려감**(s = min(f/8초, 1)², 층 진입 기준이라 출발 ±6f에 같음) → 지평선에 닿으면 삼켜짐(그 뒤 방 B 길 없음 = 늦으면 실패), 끌리는 동안 블랙홀 쪽 짧은 주황 점선 꼬리 · 검은 코어 + 기운 정사각 두 겹(테서랙트 입방체, 붕괴 블랙홀의 기운 타원 원반과 갈림) + ACC 방·포인트 · 붕괴 블랙홀 없으면 칠만 · `TesseractRoom.hyper`·`pull_seconds` | ![space_blackhole_redorange](gimmicks/space_blackhole_redorange.png) → ![space_blackhole_tess_collapse](gimmicks/space_blackhole_tess_collapse.png) |
| 초대질량 블랙홀 | 붕괴 블랙홀 ✅ T161a 구현(1절) | 점점 커지며 몸체·영향권·세기가 함께 자라고 닿은 기믹을 삼킴, 시간 초과 = 실패(`COLLAPSE`) | ![space_blackhole_sm](gimmicks/space_blackhole_sm.png) → ![space_blackhole_collapse](gimmicks/space_blackhole_collapse.png) |
| 불안정 웜홀 | 붕괴 웜홀 ✅ T161c 구현 | 출구 2 → **3곳(A 청록·B 자홍·C 주황) 80f씩 돌아가며**(주기 240, 박자 ×2/3), C는 배치에서 블랙홀 곁, 끝점이 붕괴 지평선에 닿으면 삼켜짐(`collapse_prey`) — 삼킨 입구·열린 칸의 삼킨 출구 = 워프 없음(입구 테두리 회색), 무효 = 원본(출구 A 고정) · `WormholeEndpoint.hyper` · 프리팹 `WormholeEndpoint_Collapse` | ![space_wormhole_unstable](gimmicks/space_wormhole_unstable.png) → ![space_wormhole_collapse](gimmicks/space_wormhole_collapse.png) |
| 혜성 | 빨려 드는 혜성 ✅ T161e 구현 | 붕괴 블랙홀 중심으로 **휘어 드는 나선**(씬 자리 = 출발점, 주기마다 다시 나옴, `spin` = 감김, 프리팹 기본 1.0), 꼬리 ×1.5(210), 머리가 지평선에 닿으면 그 주기 동안 삼켜짐 → 블랙홀이 클수록 흐름이 짧아짐, 무효 = 꼬리 없음(나선 그대로) · `Comet.hyper` · 프리팹 `Obstacle_CometCollapse` | ![space_comet](gimmicks/space_comet.png) → ![comet_collapse](gimmicks/comet_collapse.png) |
| 청색 거성 | 조석 거성 ✅ T161i 구현 | 코로나가 붕괴 블랙홀 쪽 **물방울**(원 + 끝점 R × (1.5 + 0.5·min(k, 1))의 볼록 껍질 = 꼬리 ×1.5 → ×2, 블랙홀이 자랄수록 길어짐), 중력 영향권은 원 그대로(단순안), 무효 = 원 코로나(+ 원본 무효 = 태양 수치), 청색 거성은 붕괴 지평선에 닿으면 삼켜짐(몸 112) · `BlueGiant.hyper` · 프리팹 `TidalGiant` | ![space_blue_giant](gimmicks/space_blue_giant.png) → ![blue_giant_collapse](gimmicks/blue_giant_collapse.png) |
| 가속 반사판 | 초가속 반사판 ✅ T161b 구현 | 튕김 ×1.2 → ×1.4, 판 길이 ×1.25, 검은 판 + 주황 테두리, 붕괴 지평선에 닿으면 삼켜짐(`collapse_prey` 그룹), 무효 = 원본 반사판(×0.9·길이 ×1) · `ReflectorBoost.hyper` · 프리팹 `Reflector_Hyper` | ![space_reflector_boost](gimmicks/space_reflector_boost.png) → ![space_reflector_hyper](gimmicks/space_reflector_hyper.png) |
| 거대 플레어 마그네타 | 붕괴 마그네타 ✅ T161b 구현 | 거대 링 세 번에 한 번 → **두 번에 한 번**, 퍼지는 속도 10 → 13(×1.3), 예고 90f → 60f(×2/3 — T159 "45 → 30"은 옛 수치 착오), 링·자기력선 주황, 붕괴 지평선에 닿으면 행성째 삼켜져 링·영역 꺼짐, 무효 = 능력 꺼짐(강화판과 같음) · `AbilityPlanet.hyper` · 프리팹 `Planet_MagnetarCollapse` | ![planets_magnetar_flare](gimmicks/planets_magnetar_flare.png) → ![planets_magnetar_collapse](gimmicks/planets_magnetar_collapse.png) |

| 태양풍 폭풍 | 강착류 띠 ✅ T161f 구현 | 가속 ×2 → **×3**, 띠가 붕괴 블랙홀 쪽으로 **휜 호 띠**(곡률 `bend_r` 360, 호 길이 = 길이, 가속 = 그 자리 접선 → 따라가면 블랙홀 쪽으로 휘어 듦), 블랙홀 없음 = 곧은 띠 ×3, 무효 = 바람 없음(태양풍과 같음), 노드 중심 거리 − 반길이 ≤ 지평선이면 삼켜짐(`collapse_prey`) · 검은 띠 + 주황 테 · `WindBelt.hyper` · 프리팹 `WindBelt_Accretion` | ![space_wind_solar](gimmicks/space_wind_solar.png) → ![accretion_band](gimmicks/accretion_band.png) |
| 거대 요정 | 검은 요정(Black Sprite) ✅ T161g 구현 | 부채꼴(반각 60° 거대 요정 그대로)에서 급유 × **4**(0.25 → 1.0 초/초)·열 = 원본 × **5**(거대 요정 × 2 → 2.4/s, 0에서 HEAT까지 약 25f) — 스치면 연료를 크게 받지만 반 초 머물면 HEAT, 사실상 피할 장애물. 무효 = 능력 꺼짐(거대 요정과 같음), 행성이라 지평선에 몸체가 닿으면 삼켜짐. 붕괴 웜홀 출구 하나가 이쪽으로 내보내는 실패길(T162, INBOX 01:00·01:30) · `AbilityPlanet.hyper`(SPRITE + strong) · 프리팹 `Planet_SpriteBlack` · 이름 키 `TESS_LBL_SPRITE_BLACK` | ![planets_sprite_giant](gimmicks/planets_sprite_giant.png) → ![sprite_black](gimmicks/sprite_black.png) |
| 플라즈마 허리케인 | (장식) 초강화 테마 허리케인 ✅ T161h 구현 | 동작은 강화판 그대로, 정석 루트에 관여 안 해도 됨(150만 "관여 0 = 장식 금지"·기믹 수 셈 예외, INBOX 00:50 ④) — 붕괴 블랙홀(검은 구멍 + 기울어진 닫힌 원반)과 갈리게 **밝은 흰-주황 눈 + 둥근 열린 나선 팔(주황 외곽선 + 검은 심, 끝 갈고리)**, 고리·점선 주황, 무효 = 원본 분홍 점선 · 삼킴 대상 아님 · `PlasmaHurricane.hyper` · 프리팹 `PlasmaHurricane_Collapse` | ![space_plasma_hurricane](gimmicks/space_plasma_hurricane.png) → ![space_plasma_hurricane_collapse](gimmicks/space_plasma_hurricane_collapse.png) |
| 자이언트 제트 | (장식) 초강화 테마 자이언트 제트 ✅ T161h 구현 | 위와 같음(장식 예외, 진짜 물리·위험은 초거대 제트 그대로, 정석 루트를 막지 않는 자리) — 검은 기둥 + 주황 가장자리 두 겹 + 주황 외곽선 검은 번개, 꺼짐 = 주황 점선 · 행성이라 엔진은 삼킴(sim44는 assert — T162) · `AbilityPlanet` GIANT + strong + `hyper` · 프리팹 `Planet_JetCollapse` | ![planets_jet_super](gimmicks/planets_jet_super.png) → ![planets_jet_collapse](gimmicks/planets_jet_collapse.png) |

**150 구성 바꿈(사람 결정 2026-12-27 INBOX 00:50):** 외계 문명 기믹(포대·탄·중력건·설치탄·급유선·구조 캡슐)은 150에 넣지 않음(5연사 포대 뺌) · 은하수 길 뺌(피날레는 레일 없이 진짜 물리) · 결과 구성 = 붕괴 블랙홀 · 초강화 이중 테서랙트 · 붕괴 웜홀 · 빨려 드는 혜성 · 조석 거성 · 초가속 반사판 · 붕괴 마그네타 · 강착류 띠 · 검은 요정 + 장식 둘, 대안 = 붕괴 렌즈. 자세히 설계 문서 `docs/superpowers/specs/2026-12-25-stage150-collapse-design.md` 끝 두 절.

**Stage 150 완성(T162e, 2026-12-28):** 위 구성 그대로 한 판에 씀 — 방 이름표는 초강화판 이름(`TESS_LBL_REFLECTOR_HYPER`·`TESS_LBL_ACCRETION`·`TESS_LBL_WORMHOLE_COLLAPSE`). ![T162e Stage 150 — 준비 · 방 A · 피날레 · 흰 번짐](screenshots/T162e-stage150-close.png)

![T161b 붕괴 마그네타·초가속 반사판 — 붕괴 블랙홀 곁](screenshots/T161b-hyper-before.png)
![T161c 붕괴 웜홀 — 입구·출구 A·B·C(C는 블랙홀 곁)](screenshots/T161c-collapse-wormhole.png)
![T161e 빨려 드는 혜성 — 흐름 셋이 블랙홀로 휘어 듦(원본 혜성은 위 1절 그림)](screenshots/T161e-infalling-comet.png)
![T161e 블랙홀이 자란 뒤 — 흐름이 짧아짐](screenshots/T161e-infalling-comet-short.png)
![T161i 조석 거성 — 물방울 코로나가 붕괴 블랙홀 쪽으로(원본 청색 거성은 위 1절·T136b 그림)](screenshots/T161i-tidal-giant.png)
![T161d 초강화 이중 테서랙트 본 맵 1 — 검은 문 A(기운 정사각) + 흐린 문 B, 왼쪽 위 붕괴 블랙홀(강화판 붉은 주황 문은 위 T145c 그림)](screenshots/T161d-hyper-tess-main1.png)
![T161d 본 맵 2 — 문 B가 붕괴 블랙홀 쪽으로 끌려감(f330)](screenshots/T161d-hyper-tess-pull.png)
![T161i 블랙홀이 자란 뒤 — 꼬리가 ×2 쪽으로 길어짐](screenshots/T161i-tidal-giant-long.png)
![T161f 강착류 띠 — 붕괴 블랙홀 쪽으로 휜 호 띠(오른쪽 = 원본 태양풍 폭풍)](screenshots/T161f-accretion-band.png)
![T161g 검은 요정 — 검은 번개 + 주황 외곽선, 검은 부채꼴(오른쪽 = 원본 거대 요정)](screenshots/T161g-black-sprite.png)
![T161h 장식 — 아래 = 초강화 테마 허리케인·자이언트 제트(가운데 붕괴 블랙홀), 위 = 원본 강화판](screenshots/T161h-decor-art.png)
![T161h 블랙홀이 자란 뒤 — 밝은 눈 나선 ↔ 검은 구멍 기운 원반](screenshots/T161h-decor-art-grown.png)
![T161b 둘 다 삼켜진 뒤](screenshots/T161b-hyper-swallowed.png)

강화 없음: 충전 정거장·은하수 길·아군 급유선·구조 캡슐(돕는 기믹이라 강화 = 쉬워짐).
**강화판 그림 원칙 (2026-12-20 사람 결정):** 강화판은 크기·효과만이 아니라 **색으로 한눈에** 원본과 달라야 한다 — 원본보다 짙거나 다른 색(몸체 SVG + 코드 그림). 능력 무효면 효과 그림은 원본 색으로 돌아간다(몸체 SVG는 강화판 그대로). 이날 바꾼 것: 액체질소 = 짙은 시안 몸체·시안 서리 · 태양풍 폭풍 = 짙은 주황·호박 띠 · 플라즈마 허리케인 = 짙은 자홍·보라 · 강화 블루 제트 = 짙은 청록 몸체·전기 시안 빔 · 초거대 제트 = 검붉은 몸체·기둥 + 흰 심 · 강화 TGF = 짙은 보라 몸체·영역 · 거대 요정 = 검붉은 몸체 + 주황·금빛 번개 · 거대 플레어 마그네타 = 짙은 자홍 몸체·링 · 자기꼬리 행성 = 짙은 청록 몸체·자기력선 · 반복 FRB = 짙은 에메랄드(같은 날). 새 강화판도 이 원칙으로 만든다. **150 예외(2026-12-26 사람 결정 INBOX 00:30·00:45):** 150의 초강화판은 모두 한 테마 — 검은 몸 + 붕괴 블랙홀 강착원반 주황 테두리(고정), 무늬 밝은 선·위험 범위선도 주황, 무늬 없는 둥근 기믹은 작은 표식·테두리 두께로 구분. 동작도 강화판보다 한 단계 더 셈(수치·범위·박자 또는 규칙 한 겹). 자세히 `docs/superpowers/specs/2026-12-25-stage150-collapse-design.md` 끝 두 절.

능력 무효 아이템 × 강화판: 먹힌다. ~~원본 수준까지만~~(2026-12-13) → **능력 완전히 꺼짐**(원본에 무효를 쓸 때와 같음, 원본이 무효 대상이 아니면 덧붙인 것만 빠짐 — 2026-12-22 09:20 사람 결정). 위 "원본과 나란히" 그림의 "(원본 수준)" 열은 옛 규칙 그림 — 새 규칙 그림 = ![](screenshots/INBOX-ability-off-full.png)

## 4. 보기 요소만 (규칙에 영향 없음)
- 인공위성(T122): 보기 요소 겸 작은 장애물 — 닿으면 실패지만 해법·난이도에 관여하지 않게 둔다(1절 줄). 기믹 개수에 세지 않는다.
- 야광운: 단원 배경
- 타이탄 메탄: 외계 문명 단원의 고향 위성 배경(주황 안개 달) — 그림 `space/moon_titan.svg` 있음(T118a) ![moon_titan](gimmicks/space_moon_titan.png), 물리 = 위성 등급(Moon 그림만 바꿈)
- 펄서팅 오로라: 배경

## 5. 버림
- TDE(조석 파괴 고리): 블랙홀 둘레 원형 흐름 + 위험 고리. 자기장 계열(자기장·지자기·마그네타)과 감각이 겹친다.

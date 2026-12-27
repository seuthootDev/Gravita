# T161a sim44 = sim42 + 붕괴 블랙홀(엔진 CollapseHole + StageBase._apply_collapse). lay['collapse'] = dict(p, 선택 body0·body1·r0·r1·s0·s1·limit(초)·fin_u(초)·kmax)
#  (기본 = BodyClass.COLLAPSE). 나이 u → k = u/limit_f: 피날레 전 u = f(k ≤ 1), 진입 뒤(infin) u = fin_u_f + f − fine(k ≤ kmax). 지평선·영향권·세기 k로 선형.
#  프레임 시작: 상태 → BB 줄(행성 2·위성 3·블랙홀 5)이 중심 거리 − 몸체 ≤ 지평선이면 그 프레임부터 삼킴(중력·몸 충돌 끔, 출력 sw_f = 첫 삼킴 f)
#  → 중력 첫 항(min_dist 40). 검사 끝(r_ == 0일 때): 우주선 중심 거리 < 지평선 → 5 BLACK_HOLE, 피날레 전 f ≥ limit_f → 21 COLLAPSE(보호막 못 막음).
#  T161a는 BB 줄만 삼킴(엔진도 collapse_body() 있는 것만 — 태양·포대 등은 양쪽 다 남음), 능력 행성과 함께면 assert(T161b). collapse가 없으면 sim42와 비트까지 같다(t161a.py eq).
#  아래는 sim42 머리말.
# T162a 층마다 이어 자람(엔진 CollapseHole.layer_age_seconds): lay['collapse'] 선택 키 age0 = 이 층 시작 나이(초) → 피날레 전 u = age0_f + f,
#  시간 초과 = age0_f + f ≥ limit_f(COLf[12]). 없으면 0 = 그대로. 층 하나 = run 하나(③-23).
# T162d 피날레 성장 속도(엔진 CollapseHole.finale_rate): lay['collapse'] 선택 키 rate(기본 1) → 진입 뒤 u = fin_u_f + (f − fine)·rate(COLf[13]). 1이면 그대로.
# T161d 초강화 이중 테서랙트(엔진 TesseractRoom.hyper + OrangeHole 끌림): lay['tess'] 선택 키 pull = 초(collapse 필요). 층 frame f → s = min(f/pull_f, 1)²,
#  문 자리 = p0 + (c − p0)·s(BBP 종류 12 줄) · 삼킴 줄에 종류 12(중심 거리 − 몸체 ≤ 지평선) · 코어 판정 = BBP[f] 자리 + 삼킴 마스크. pull 없으면 그대로(TROOM[10] = 0).
# T151b sim42 = sim41 + 강화판 I(엔진 Turret SHELL/DEPLOY + strong). turret 항목 strong=True:
#  'shell' = 확산 봉인탄: 직접 맞으면 그 자리에서, 아니면 사거리 끝에서 터짐 — 착탄 나이 h(중력건 식)부터 BURST_F 프레임 동안 프레임 시작 위치가
#   p + 방향*reach에서 거리 < BURST_R면 잠김 BURST_LOCK(탄 하나에 한 번, 보호막 READY면 대신 깨짐, 피날레 뒤 없음). period >= h + BURST_F.
#  'deploy' = 강화 설치탄: dep 'wind' = acc x SOLAR_WIND, 'storm' = 허리케인(r x HURR_SCALE + 고리, dep 'spin' 기본 -1), 'mag' = 자기꼬리 영역
#   (원 r + 물방울 꼬리 dep 'tail' 도, x MAGTAIL_TURN). item='ability_off' = 같은 자리에 원본 기믹(봉인탄은 직접 맞을 때만 60f), 전역 ability_on=False = 안 쏨.
#  봉인탄 잠김은 max(지금, 새 값) — 원본 봉인탄이 90·120f 잠김을 줄이지 않게. sim41과 다른 곳은 강화 TGF + 봉인탄이 함께 있을 때뿐.
#  아인슈타인 링은 보기만이라 시뮬에 없음. TUf 13칸(12 착탄 나이), GEOf 9칸(6 꼬리, 7·8 cos·sin), HUf 4칸(3 설치).
#  강화판 I가 없으면 sim41과 비트까지 같다(t151b.py eq). 아래는 sim41 머리말.
# T151a sim41 = sim40 + 강화판 H(엔진 Turret LASER/GRAVGUN/FREEZE + strong). turret 항목 strong=True:
#  'laser' = 연사 포대: 예고 뒤 RAPID_ON x RAPID_SHOTS, 사이 RAPID_GAP. 'gun' = 역중력건: 목표 중력 x GUN_REV('up' 안 봄).
#  'freeze' = 극저온탄: 멈춤 CRYO_FREEZE + 맞은 자리 서리(CRYO_R, 맞은 프레임부터 CRYO_F, 감속 ICE_DRAG, 겹치면 센 값, 화염 열과 겹치면 김, 피날레 뒤 끔).
#  item='ability_off' = 원본 수준으로 남김(gun은 x GUN_DOWN), 전역 ability_on=False = 안 쏨. TUf 12칸(11 강화).
#  강화판 H가 없으면 sim40과 비트까지 같다(t151a.py eq). 아래는 sim40 머리말.
# T145c sim40 = sim39 + 불안정 웜홀(엔진 WormholeEndpoint unstable/exit_only). lay['worm'] 항목 선택 키:
#  alt = 출구 B 번호, off_b = B 도착 여유(기본 off), per 240 · open 120 · ph(프레임) — 입구 판정 프레임 f에서
#  (f + WSEL + ph) % per < open이면 출구 A(partner·off, 원본 식), 아니면 B(alt·off_b), 짝 쿨다운 78 = 원본. item='ability_off'(또는 전역 ability_on=False) = A 고정.
#  exit=True = 출구 전용(워프 없음, partner −1 가능). 강화 테서랙트(엔진 TesseractRoom.strong)는 칠만 다르므로 시뮬 바뀜 없음.
#  Wf 18칸(8 불안정 켬, 9·10 B 자리, 11·12 off_b, 13 alt, 14 ph, 15 per, 16 open, 17 exit). 새 키가 없으면 sim39와 비트까지 같다(t145c.py eq).
# T161c 붕괴 웜홀(엔진 WormholeEndpoint hyper): worm 항목 hyper=True + alt(B)·alt2(C)·off_c, open 기본 80 → 칸 = min(g // open, 2) = A·B·C.
#  Wf 25칸(18 hyper, 19·20 C 자리, 21·22 off_c, 23 alt2, 24 삼킴 대상 = hyper 끝점). 붕괴 블록: 중심 거리 − 22 ≤ 지평선이면 wdead.
#  삼킨 입구 = 워프 없음, 열린 칸 출구가 삼켜졌으면 워프 없음(엔진은 들어갈 때 한 번만 보므로 입구 안에 있는 동안 wblk로 다시 안 봄).
#  아래는 sim39 머리말.
# T161e 빨려 드는 혜성(엔진 Comet hyper): comet 항목 hyper=True(+ period·phase·spin, lay['collapse'] 필요) = 붕괴 블랙홀 중심 C로 휘는 나선
#  s = (f·DT + phase) % period, u = s/period, r = r0(1 − u), θ = θ0 − spin·ln(1 − u), 꼬리 = −(−r̂ + spin·θ̂) 방향 × COMET_HYPER_TAIL.
#  r − COMET_BODY ≤ 지평선(ch)인 프레임은 몸·꼬리 없음(그 주기 삼킴, 상태 없음). astp 3칸(2 = r − 몸), CTP 6칸(4 = r − 몸, 5 = 꼬리 길이).
# T161i 조석 거성(엔진 BlueGiant hyper): sun 항목 hyper=True(+ strong, lay['collapse'] 필요) = 코로나가 원(S, R = crad) → 원과 끝점
#  T = S + û·R·m(û = 붕괴 중심 쪽, m = TIDAL_TIP0 + TIDAL_TIP1·min(k, 1))의 볼록 껍질(_tear). 능력 무효면 원. 중력은 원 그대로.
#  삼킴: 청색 거성(strong) 전부, 중심 거리 − 몸 112 ≤ 지평선이면 sdead(코로나 없음) + 그 BB 줄 cdead(중력 없음).
#  SUf 5칸(2 = 물방울 켬, 3 = BB 줄 번호, 4 = 삼킴 대상).
# T161f 강착류 띠(엔진 WindBelt hyper): wind 항목 hyper=True(+ bend 기본 360) = 가속 × ACCRETION_WIND, lay['collapse']가 있으면
#  곡률 중심 C = 로컬 (0, s·bend)(s = 블랙홀이 로컬 y 어느 쪽), q = 로컬 − C, φ = atan2(q.x, −s·q.y): 안 = |q| − bend < 반폭 · |φ|·bend < 반길이,
#  가속 = 접선(로컬 (cos φ, s·sin φ)). 능력 무효 = 바람 없음. 삼킴: 중심 거리 − 반길이 ≤ 지평선이면 wbdead. WBf 9칸(7 = s·bend, 0 = 곧음, 8 = 삼킴 대상).
# T161g 검은 요정(엔진 AbilityPlanet SPRITE + strong + hyper): planets 항목 ab 'sprite' strong=True hyper=True = 반각 거대 요정 그대로, 열 × BLACK_SPRITE_HEAT,
#  급유 × BLACK_SPRITE_FUEL(ABf 16칸, 15 = 프레임당 급유, 0 = 원본 k_spr_fuel, 겹치면 센 값 하나). 능력 무효 = 거대 요정과 같음. 삼킴 = 행성(cdead).
# T145b sim39 = sim38 + 강화판 F(엔진 AbilityPlanet SPRITE/MAGNETAR/MAG + strong). planets 항목 strong=True:
#  ab 'sprite' = 거대 요정: 부채꼴 반각 GIANT_SPRITE_HALF, 열 × GIANT_SPRITE_HEAT(겹치면 센 값 하나, 급유 그대로).
#  ab 'magnetar' = 거대 플레어: SGR 차례 c = (f + 위상 + SH) // SGR_PERIOD가 c % FLARE_EVERY == FLARE_EVERY − 1이면 작은 링 대신
#   거대 링(FLARE_STEP·FLARE_HALF_W·끝 = 영향권 × FLARE_REACH), 닿으면 코드 20 FLARE(보호막이 막음).
#  ab 'mag'(자기장) = 자기꼬리: 원 밖이면 물방울(tail 각, MAGTAIL_LEN·MAGTAIL_END) 판정, 회전 spin × MAGTAIL_TURN.
#  item='ability_off' = 원본으로 남김. ABf 14칸(9 요정 반각 rad(0 = 원본 k), 10 요정 열 배율, 11 꼬리, 12·13 꼬리 cos·sin), MGRf 6칸(5 거대 플레어).
#  강화판 F가 없으면 sim38과 비트까지 같다(t145b.py eq). 아래는 sim38 머리말.
# T145a sim38 = sim37 + 강화판 E(엔진 AbilityPlanet BLUE/GIANT/TGF + strong). planets 항목 strong=True:
#  ab 'blue' = 강화 블루: 반폭 BLUE_STRONG_HALF_W, 끝 = 영향권 × BLUE_STRONG_REACH, 가속 BLUE_STRONG_ACCEL.
#  ab 'giant' = 초거대: 반폭 SUPER_JET_HALF_W, 끝 = 영향권 × SUPER_JET_REACH(켜짐·주기 그대로, 예고는 그림만).
#  ab 'tgf' = 강화 TGF: 영역 = 몸체 + TGF_STRONG_MARGIN, 잠김 TGF_STRONG_LOCK_F. TGF 잠김은 lku = max(lku, f + 잠김)(원본만이면 옛 식과 같음).
#  item='ability_off' = 원본 제트로 남김. JETf 13칸(8 반폭, 9 끝 배율, 10 블루 가속, 11 TGF 여유, 12 잠김). 강화판 E가 없으면 sim37과 비트까지 같다(t145a.py eq).
#  아래는 sim37 머리말.
# T141b sim37 = sim36 + 강화판 D(엔진 AbilityPlanet FRB strong · GeoStorm strong · PlasmaHurricane). 항목 strong=True:
#  planets ab 'frb' = 반복 FRB: 원본 박자마다 파면 FRB_REPEAT(3) 겹, 겹 i는 FRB_REPEAT_GAP(30)·i 프레임 늦게, 겹마다 한 번 밂(frb_last (nF, 3)),
#   한 프레임에 겹 하나(겹 0부터). item='ability_off' = 원본 한 겹으로 남김. FRBf 6칸(겹 수).
#  geo = 캐링턴: 반주기 프레임 round(원본 ÷ CARRINGTON_DIV), 위상 그대로, 회전 × CARRINGTON_TURN(GEOf 6칸, 설치탄 자기장 = 1).
#   item='ability_off' = 원본 지자기로 남김.
#  storm = 플라즈마 허리케인: ST_r = r × HURR_SCALE 식, 바깥 고리 = 폭풍 자리(stp[j, f])에서 거리 < r × HURR_RING이면
#   turn += spin(기본 −1) × HURR_MULT(자기장 줄과 같은 자리, 지자기 다음). item='ability_off' = 원본 폭풍.
#  전역 ability_on=False = 원본이 전역 끔일 때(FRB·지자기 없음, 허리케인 = 원본 폭풍). 강화판 D가 없으면 sim36과 비트까지 같다(t141b.py eq).
#  아래는 sim36 머리말.
# T141a sim36 = sim35 + 강화판 C(엔진 Comet · BlackHoleSm · DarkNebula). 새 키·항목:
#  lay['comet'] = [소행성 dict(p, v, phase, period | orbit) + item] — 몸통 = 소행성 줄(6 HAZARD), 꼬리 = 프레임마다 중심 → 중심 + 진행 반대 방향
#   × COMET_TAIL_LEN 선분, 우주선 중심 거리 < COMET_TAIL_HALF → 결과 18 COMET(적분 뒤 검사, 엔진 frames = fr − 1, 보호막 막음).
#  lay['smbh'] = [dict(p, phase 도(첫 틈 가운데 각, frame 0), item)] — BB 종류 5 줄(SMBH 수치, 무효면 BH) + 강착원반 고리:
#   |중심 거리 − DISK_RADIUS| <= DISK_HALF_W 또는 프레임 시작 자리와 부호가 바뀜, 그 각이 틈(마주 본 2개, 각 DISK_GAP_DEG) 밖 → 19 DISK.
#   틈 각 = radians(phase) + 2π·f/DISK_PERIOD. 무효면 고리 없음.
#  clouds 항목 strong=True(암흑 성운): 반경 × NEBULA_SCALE, 자리 = p + travel × 삼각파((f·DT + phase)·NEBULA_SPEED, 2|travel| 주기).
#   item='ability_off' = 원본 구름 수준(반경 r, 제자리, 숨김 남김). 전역 ability_on=False는 예전처럼(구름 전부 끔, 혜성·초대질량 = 원본).
#  강화판 C가 없으면 sim35와 비트까지 같다(t141a.py eq). lag 폴백 막음. 아래는 sim35 머리말.
# (INBOX 2026-12-17 13:45) lay['tess'] 선택 키: hole_item = 주황 블랙홀 아이템 배율, goal_on = 본 맵 1 Goal 판정(14:40부터 기본 켬 — 엔진과 같음, lay['G'] 있을 때).
# T136b sim35 = sim34 + 강화판 B(엔진 PulsarMs · WindBelt strong · BlueGiant). 항목 strong=True:
#  pulsar = 켜짐·꺼짐 프레임 ÷ MS_DIV(반올림, 위상 그대로) · wind = acc × SOLAR_WIND · sun = 청색 거성(몸체 112, 영향권 476,
#  세기 1,750만, 코로나 여유 × GIANT_SCALE, 플레어 켜짐 프레임 × GIANT_FLARE). item='ability_off'(또는 전역 ability_on=False)면
#  원본 수준(펄서 박자 · 바람 acc 그대로(띠는 남김; 전역 끔은 예전처럼 바람 전부 끔) · 태양 수치 + 몸체 112).
#  강화판 B가 없으면 sim34와 비트까지 같다(t136b.py eq). 아래는 sim34 머리말.
# T136a sim34 = sim33 + 강화판 A(엔진 AbilityPlanet strong · ReflectorBoost). planets 항목 strong=True(ab 'ice' = 액체질소, 'fire' = 용암):
#  영역 반경 = (몸체 + 여유) × STRONG_ZONE, 감속 = ICE_DRAG × LN2_DRAG / 열 오름 = HEAT_RATE × LAVA_HEAT, 겹치면 센 값 하나.
#  item='ability_off'가 강화판에 걸리면 빼지 않고 원본 수치로 남긴다. refl 항목 boost=True = 튕긴 뒤 × REF_BOOST 뒤 상한(vm)으로 자름,
#  boost + item='ability_off' = 원본(× REF_DAMP). 강화판이 없으면 sim33과 비트까지 같다(t136a.py eq).
#  아래는 sim33 머리말.
# T128a sim33 = sim32 + 공전 달(엔진 NaturalSatellite.gd). lay['moons'] = [dict(c=(x,y) 궤도 중심 전역, cls 0/1/2(MOON 등급), R, w rad/s, ph rad)].
#  자리(frame f) = c + (cos, sin)(ph + w*f*DT)*R — 엔진 sim_tick(sim_time = frame*DT)이 중력 앞. 중력 = 행성 식(MOON 표), 몸체 검사 = 행성과 같은
#  선체 캡슐 < body*HB + HULL_R → 결과 3 MOON. BB 행 종류 3, 커널은 BBP[j, f]에서 자리를 읽음(정지 몸체 = 늘 같은 자리라 sim32와 비트까지 같다).
#  본 맵 2(MAIN2)는 frame 0부터 새 run이라 달 위상은 lay 값 그대로(엔진도 frame 0).
#  아래는 sim32 머리말.
# T126b sim32 = sim31 + 테서랙트(엔진 StageBase._tess_step, T126a). lay['tess'] = dict(hole=[(x,y)] 주황 블랙홀, room=dict(p 방 원점(전역),
#  size, entry 로컬 진입 자리, vel 진입 속도), points=[(x,y)] 전역 포인트 자리(번호 = 순서)). 한 run = 본 맵 1 + 방.
#  주황 블랙홀 = BH 중력(BB 종류 12, 몸체 검사 없음 — KillZone 없음). 판정 = 멈추지 않은 프레임의 접촉 뒤·능력 앞(중심 거리):
#  코어 < 24*HB(20.4) → 방(자리 = p+entry, 속도 vel, 회전 = 속도 각, 길에서 내림, 맵 밖 사각형 = 방, 출력 core_f = 그 frame) /
#  room 없으면 결과 17 CORE. 방 포인트 < TESS_POINT_R+REACH(44) → 결과 16 POINT, 출력 pt = 번호, pt_f = frame. 넘어간 프레임은
#  능력·열·구름·검사·별·웜홀·최고 속력을 건너뜀. tess가 있으면 Goal·별 끔(엔진: 본 맵 2에서만). 본 맵 2 = tess 없이(= sim31) + 오렌지 요소.
#  tess가 없으면 sim31과 비트까지 같다(t126.py eq).
#  아래는 sim31 머리말.
# T118b sim31 = sim30 + 기믹 설치탄(엔진 Turret.gd kind 5 DEPLOY + 자식 Payload). turret kind 'deploy', dep = dict(kind 'mag'(r, spin)|
#  'wind'(size, ang, acc)|'storm'(r)). 탄 = 봉인탄 식(우주선에 무해, 몸체 6 HAZARD), 착탄 나이 h = 중력건 식, 켜짐 ON[f] = 능력 켬 이고
#  ((f+phase)%per − h)%per < DEPLOY_F(240). 설치 자리 = p + 방향*reach. 자기장 = 고정 방향 지자기 줄(GEOon), 바람 = 띠 줄(WBon),
#  폭풍 = 꺼진 프레임 자리를 멀리 + 프레임 시작 infin이면 없음(엔진 Area 모양 sim_tick 값). 설치된 바람·자기장은 그 판정 순간 infin이면 없음
#  (WBon·GEOon: 1 = 평소 줄 늘 켬, 2 = 설치 켜짐, 0 = 꺼짐 — 평소 바람·지자기는 피날레에서도 그대로).
#  item 'ability_off' = 설치 없음. 새 것이 없으면 sim30과 비트까지 같다(t118b.py eq).
#  아래는 sim30 머리말.
# T118a sim30 = sim29 + 구조 캡슐·중력건·구조 보상(엔진 RescueCapsule.gd, Turret.gd kind 4 GRAVGUN, StageBase.ally_help).
#  lay['rescue'] = [dict(p, ang 도(표류 방향), speed(기본 12), len px)]: 자리 = p + 방향*speed*f*(1/60), speed*f*(1/60) >= len이면 잃음.
#   프레임 시작 위치(탄 판정 다음, 길 위·멈춘 프레임에도)와 거리 < RESCUE_HIT(22)면 끌기 시작(tow_f = f) → 추진 가속 TH*0.75(길 위 속력 추진도).
#   resc = 끄는 채 WIN. 한 번에 하나.
#  turret kind 'gun'(up True = ×1.5 / False = ×0.5, target = planets 인덱스): 탄 = 봉인탄 식(우주선에 무해, 몸체 6 HAZARD), 사라지는 나이
#   h = SHELL_WARN + (TU_BODY + 260*a*DT > reach인 첫 a), 효과 = (나이 − h) % period < GUN_F(180) 동안 목표 중력 × 배율(아이템과 곱).
#   item 'ability_off' = 효과 없음. 피날레 진입 뒤(infin) 효과 없음. gun_f = 효과 중 평소 중력 프레임(멈춤·길 위 시작 프레임 제외).
#  run(..., ally=True) = 구조 보상: 레이저 발사 번호((f + phase%period)//period) % 3 == 2 발 없음, 봉인 30·빙결 15.
#  새 것이 없으면 sim29와 비트까지 같다(t118a.py eq). 출력 tow_f·resc·gun_f.
#  아래는 sim29 머리말.
# T110b sim29 = sim28 + 빙결탄(kind 'freeze')·아군 급유선(kind 'tanker', 엔진 Turret.gd kind 2·3). 탄 판정은 봉인탄과 같은 자리·식
#  (프레임 시작 위치, 포대 목록 순서), 종류마다 속도·맞음 반경: 빙결 SHELL_SPEED·SHELL_HIT, 캡슐 CAP_SPEED(180)·CAP_HIT(24), 급유선 기본 period 300.
#  빙결: 보호막 READY면 대신 깨짐, 아니면 fzu = f + FREEZE(30), frz_n += 1. 캡슐: 연료 = min(fuel0, fuel + fuel0*CAP_RATIO), cap_n += 1(보호막 무관).
#  멈춘 프레임(f < fzu, frz_f 셈): 중력·바람·FRB·추진·연료·적분·길·피날레 진입·반사판·길 입구·정거장·능력 영역·열·구름을 건너뛴다.
#  검사(위험물·Goal·맵 밖)·별·웜홀·TGF 잠김 시간은 그대로. 바람(wind_f)·블루(jet_f) 프레임은 멈춘 프레임에 세지 않는다.
#  급유선: 몸체 검사 없음, item 무시(아이템 대상 아님). 새 종류가 없으면 sim28과 비트까지 같다(t110b.py eq). 출력 frz_n·frz_f·cap_n.
#  아래는 sim28 머리말.
# T110a sim28 = sim27 + 적 포대(레이저·추진 봉인탄, 엔진 Turret.gd). lay['turret'] = [dict(p, kind 'laser'|'shell', aim 도(0 = 오른쪽),
#  reach px, period 프레임(기본 240), phase 초, item)]. 나이 g = (f + round(phase*60)) % period.
#  레이저: TU_WARN(60) <= g < 60+TU_ON(30)이면 빔(축 거리 TU_BODY <= along < reach, |옆| < LASER_HALF_W, 우주선 중심) → 결과 15 LASER
#   (적분 뒤 검사 줄, 엔진 frames = fr − 1, 보호막 막음). 포대 몸체: 선체 캡슐 축 거리 < TU_BODY*HB + HULL_R → 6 HAZARD(엔진 frames = fr − 1).
#  봉인탄: g = SHELL_WARN(30)에 발사, 자리 = p + 방향*(TU_BODY + SHELL_SPEED*(g−30)*DT), 거리 <= reach 동안 산다. 프레임 시작 위치(TGF 자리)와
#   중심 거리 < SHELL_HIT면 그 탄(번호 (f+sh)//period) 사라짐 + 잠김 lku = f + SEAL_LOCK(TGF 잠김과 같은 변수). 보호막 READY면 잠김 대신 깨짐.
#   길 위에서도 맞는다. 출력 seal_n = 맞은 탄 수(보호막이 막은 것 제외).
#  item 'ability_off' = 쏘지 않음(몸체는 그대로). 피날레 진입 뒤(infin) 쏘지 않음. 포대가 없으면 sim27과 비트까지 같다(t110a.py eq).
#  아래는 sim27 머리말.
# T96w sim27 = sim26 + 충전 정거장은 은하수 길 위에서도 닿으면 연료를 준다(엔진 ChargeStation `ride_contact` 그룹, 사람 질문 T96w).
#  반사판·길 입구는 그대로 길 위에서 건너뜀. 정거장이 길 위 궤적에 닿지 않는 배치는 sim26과 비트까지 같다.
#  아래는 sim26 머리말.
# T96k sim26 = sim25 + 웜홀 끝점마다 판정 반경(lay['worm'][i]['r'], 기본 WH_R 22 = 엔진 CollisionShape2D 반경). 엔진: Stage 20 피날레 첫 입구가
#  옛 Goal과 같은 반경 26(씬에서 CollisionShape2D 덮어씀)이라 옛 WIN 프레임에 바로 들어간다. 'r'이 없는 배치는 sim25와 비트까지 같다.
#  아래는 sim25 머리말.
# T96j sim25 = sim24 + 서리·열 상쇄(PLAN T96j): 우주선 중심이 서리 영역과 화염 열 영역 안에 동시에 있으면 둘 다 효과 없음 —
#  서리 감속 없음(frost_f도 안 셈), 열 rate 0(오르지도 식지도 않음, 요정 부채꼴 안이어도). 출력 steam_f = 상쇄 프레임(출발 뒤, 엔진 steam_frames).
#  붉은 요정은 상쇄 대상이 아니다(급유 그대로). 얼음·화염 영역이 겹치지 않는 배치는 sim24와 비트까지 같다(t96j.py eq).
#  아래는 sim24 머리말.
# T96g sim24 = sim23 + 피날레 규칙 바꿈(사람 결정 2026-12-10): 피날레(lay['fin']) 진입 뒤에도 평소 프레임 그대로 —
#  추진·TGF 잠김·열·SGR·충돌·맵 밖·별·카운터 모두 평소대로, 승리는 Goal(lay['G'], 판정 GR)에 닿을 때만. 진입이 바꾸는 것은
#  속도 상한(fin['vmax'], 은하수 길 위 포함)뿐. 출력 fin_f = 진입 프레임 + 1(엔진 _finale_enter_frame + 1), fin_age = 끝(결과) 프레임 − 진입 프레임.
#  fin['G']·fin['maxf']는 읽지 않는다(Goal은 lay['G']). 피날레가 없는 배치는 sim23과 비트까지 같다(t96g.py eq).
#  아래는 sim23 머리말(커널 구조는 같음).
#  T106 sim23 = sim22를 numba로 가속(결과는 sim22와 비트까지 같다 — t106.py가 검사). 인자·출력 dict는 sim22.run과 같다.
#  sim22는 원소 n개를 numpy 배열로 한 프레임씩 돈다(파이썬 부담). sim23은 원소 하나를 스칼라로 끝까지 도는 커널을 prange로 병렬.
#  배치 해석(표·폴리라인·각도 cos/sin·round(phase*60))과 프레임에만 의존하는 값(소행성·폭풍 자리, 코로나 반경, 펄서 켜짐)은
#  파이썬에서 sim22와 같은 코드로 미리 계산한다. 커널은 sim22 프레임 안 순서·식(덧셈 순서 포함)을 그대로 옮긴 것이다.
#  규칙: 시뮬 규칙을 바꾸려면 sim24를 만들고 sim22 쪽 설명을 따른다(이 파일의 식은 sim22와 1:1).
#  lag != 0(웜홀 지연)은 sim22로 넘긴다. 스레드 수: 기본 4(2026-12-10 사람 결정: 8스레드에서 과열 전원 꺼짐 두 번), 환경변수 NUMBA_NUM_THREADS 또는 run(..., threads=k).
#  바꿔 끼울 수 있는 상수(호출마다 모듈 값을 읽음): KF·KN 목록(SGR_STEP·MGR_* 등). 그 밖의 상수(PLANET·DT 등)는 컴파일 때 고정.
#  첫 import 뒤 첫 호출은 컴파일(캐시 __pycache__, 다음부터 ~1초 안).
import math
import numpy as np
import numba
from numba import njit, prange
import sim22
from sim22 import (PLANET, BH, DT, TH, REACH, HULL_R, AST_R, HB, ast_xy, WH_R, PULSAR, FROST_MARGIN, ICE_DRAG, HEAT_MARGIN,
                   HEAT_RATE, HEAT_COOL, MAG_MARGIN, MAG_TURN, CH_R, CH_RATIO, pulsar_on, MULT, FUEL_BOOST, SHIELD_GRACE,
                   SHIELD_CODES, MGR_MARGIN, MGR_TURN, SGR_PERIOD, SGR_STEP, SGR_HALF_W, SUN, GATE_R, WIND_ACCEL, WIND_MARGIN,
                   WIND_OUTER, FRB_PERIOD, FRB_STEP, FRB_PUSH, JET_HALF_W, JET_PERIOD, BLUE_ACCEL, BLUE_REACH, GIANT_ON,
                   TGF_MARGIN, TGF_FLASH, TGF_LOCK, FIN_REACH, SPRITE_MARGIN, SPRITE_HALF, SPRITE_FUEL, SPRITE_HEAT,
                   corona_r, rail_poly, storm_xy)
SHIELD_CODES = tuple(SHIELD_CODES) + (15, 18, 19, 20)
TU_BODY = 18.0; TU_WARN = 60; TU_ON = 30; LASER_HALF_W = 10.0; SHELL_WARN = 30; SHELL_SPEED = 260.0; SHELL_HIT = 14.0; SEAL_LOCK = 60
FREEZE = 30; CAP_SPEED = 180.0; CAP_HIT = 24.0; CAP_RATIO = 0.25; TANKER_PERIOD = 300
RAPID_ON = 20; RAPID_GAP = 20; RAPID_SHOTS = 3; GUN_REV = -0.8; CRYO_FREEZE = 45; CRYO_R = 80.0; CRYO_F = 180; BURST_R = 90.0; BURST_F = 12; BURST_LOCK = 90  # T151a·b = BodyClass 강화판 H 표
TESS_POINT_R = 26.0  # T126b BodyClass.TESS_POINT_R
COLLAPSE = dict(body0=24.0, body1=150.0, r0=390.0, r1=1100.0, s0=27.0e6, s1=90.0e6, limit=60.0, fin_u=0.0, kmax=1.6)  # T161a = BodyClass.COLLAPSE
WSEL = 0  # T145c 불안정 웜홀: 엔진 frame = 커널 f + WSEL(OBJ 경계 줄로 잼)
DEPLOY_F = 240; GUN_F = 180; GUN_UP = 1.5; GUN_DOWN = 0.5; RESCUE_SPEED = 12.0; RESCUE_HIT = 22.0; RESCUE_THRUST = 0.75
from sim9 import HULL_HALF, HULL_OFF
from sim12 import REF_HALF, REF_DAMP

# sim22 식과 같은 순서로 미리 계산한 상수
THDT = TH*DT
THT = TH*RESCUE_THRUST; THTDT = THT*DT
import os
if 'NUMBA_NUM_THREADS' not in os.environ: numba.set_num_threads(min(4, numba.config.NUMBA_NUM_THREADS))
ICE_K = 1 - ICE_DRAG*DT
R_FIRE = HEAT_RATE*DT; R_SPR = HEAT_RATE*SPRITE_HEAT*DT; R_COOL = -HEAT_COOL*DT
SPR_FUEL = SPRITE_FUEL*DT
STRONG_ZONE = 1.3; LAVA_HEAT = 2.0; LN2_DRAG = 2.0; REF_BOOST = 1.2  # T136a = BodyClass 강화판 표
REF_HYPER = 1.4; REF_HYPER_LEN = 1.25; FLARE_HYPER_EVERY = 2; FLARE_HYPER_STEP = 13.0  # T161b = BodyClass 초강화판(초가속 반사판·붕괴 마그네타)
COMET_TAIL_LEN = 140.0; COMET_TAIL_HALF = 10.0; COMET_HYPER_TAIL = 1.5; COMET_BODY = 14.0; SMBH = (24.0, 390.0, 27.0e6, 40.0); DISK_RADIUS = 180.0; DISK_HALF_W = 6.0
DISK_GAP_DEG = 60.0; DISK_PERIOD = 360; NEBULA_SCALE = 1.6; NEBULA_SPEED = 12.0  # T141a = BodyClass 강화판 C 표
BLUE_STRONG_HALF_W = 26.0; BLUE_STRONG_REACH = 0.9; BLUE_STRONG_ACCEL = 450.0; SUPER_JET_HALF_W = 32.0; SUPER_JET_REACH = 1.3
TGF_STRONG_MARGIN = 135.0; TGF_STRONG_LOCK = 120  # T145a = BodyClass 강화판 E 표
GIANT_SPRITE_HALF = np.radians(60.0); GIANT_SPRITE_HEAT = 2.0; BLACK_SPRITE_FUEL = 4.0; BLACK_SPRITE_HEAT = 5.0; FLARE_EVERY = 3; FLARE_STEP = 10.0; FLARE_HALF_W = 16.0; FLARE_REACH = 1.6
MAGTAIL_LEN = 260.0; MAGTAIL_END = 30.0; MAGTAIL_TURN = 1.25  # T145b = BodyClass 강화판 F 표
FRB_REPEAT = 3; FRB_REPEAT_GAP = 30; CARRINGTON_DIV = 2.0; CARRINGTON_TURN = 1.5; HURR_SCALE = 1.3; HURR_RING = 2.2; HURR_MULT = 2.0  # T141b = BodyClass 강화판 D 표
MS_DIV = 2.0; SOLAR_WIND = 2.0; GIANT_SCALE = 1.4; GIANT_FLARE = 1.5; GIANT = (112.0, 476.0, 17.5e6, 60)  # T136b = BodyClass 강화판 B 표
TIDAL_TIP0 = 1.5; TIDAL_TIP1 = 0.5  # T161i = BodyClass 조석 거성 꼬리
ACCRETION_WIND = 3.0; ACCRETION_BEND = 360.0  # T161f = BodyClass 강착류 띠 가속 배율 · WindBelt.bend_r 기본


from sim22 import CORONA_CALM, CORONA_FLARE, FLARE_RAMP


def comet_hyper(c, C, f):
    # T161e 빨려 드는 혜성(엔진 Comet.hyper_pos·tail_dir): (x, y, 꼬리 dx, dy, r − 몸)
    x0 = c['p'][0] - C[0]; y0 = c['p'][1] - C[1]; r0 = math.hypot(x0, y0); th0 = math.atan2(y0, x0)
    P = c['period']; s_ = (f*DT + c.get('phase', 0.0)) % P; u = s_/P; sp = c.get('spin', 1.0)
    r = r0*(1.0 - u); th = th0 - sp*math.log(1.0 - u)
    ca = math.cos(th); sa = math.sin(th)
    vx_ = -ca - sp*sa; vy_ = -sa + sp*ca; vl = math.hypot(vx_, vy_)
    return C[0] + r*ca, C[1] + r*sa, -vx_/vl, -vy_/vl, r - COMET_BODY


def _act(o, ability_on):  # T136b: 강화가 걸렸나(강화판 + 무효 아님 + 전역 능력 켬)
    return bool(o.get('strong')) and o.get('item') != 'ability_off' and ability_on


def pulsar_on35(pu, f, act):  # 엔진 PulsarMs.on_frames/off_frames
    on = int(round(pu['on']*60)); off = int(round(pu['off']*60))
    if act: on = int(round(on / MS_DIV)); off = int(round(off / MS_DIV))
    per = on + off
    return per <= 0 or ((f + int(round(pu.get('phase', 0.0)*60))) % per) < on


def corona_r35(s, f, act):  # 엔진 BlueGiant(Sun.corona_radius_at): 몸체 112 + 여유(× GIANT_SCALE), 플레어 켜짐 × GIANT_FLARE
    per = int(round(s.get('period', 4.0)*60)); on = int(round(s.get('on', 1.2)*60))
    if act: on = int(round(on * GIANT_FLARE))
    k = 0.0
    if per > 0:
        kk = (f + int(round(s.get('phase', 0.0)*60))) % per
        if kk < on: k = min(1.0, max(0.0, min(kk, on - kk) / FLARE_RAMP))
    m = GIANT_SCALE if act else 1.0
    return GIANT[0] + CORONA_CALM*m + (CORONA_FLARE - CORONA_CALM)*m*k

STAR_R = 16+REACH
CONTACT = HULL_R + REF_HALF
TWO_PI = 2*np.pi
AB_ICE, AB_FIRE, AB_SKIP, AB_MGR, AB_SPRITE, AB_MAG = 0, 1, 2, 3, 4, 5
J_BLUE, J_GIANT, J_TGF = 0, 1, 2
KF = ['MGR_MARGIN', 'MGR_TURN', 'SGR_STEP', 'SGR_HALF_W', 'MAG_MARGIN', 'MAG_TURN', 'FROST_MARGIN', 'HEAT_MARGIN', 'WIND_ACCEL', 'WIND_MARGIN', 'WIND_OUTER', 'FRB_STEP', 'FRB_PUSH', 'JET_HALF_W', 'BLUE_ACCEL', 'BLUE_REACH', 'TGF_MARGIN', 'FIN_REACH', 'SPRITE_MARGIN', 'SPRITE_HALF', 'GATE_R', 'CH_R', 'CH_RATIO', 'ICE_K', 'R_FIRE', 'R_SPR', 'R_COOL', 'SPR_FUEL', 'ICE_DRAG', 'HEAT_RATE']  # 호출마다 모듈 값을 읽어 커널에 넘기는 실수 상수
KN = ['SGR_PERIOD', 'FRB_PERIOD', 'JET_PERIOD', 'GIANT_ON', 'TGF_FLASH', 'TGF_LOCK', 'SHIELD_GRACE']  # 정수 상수


@njit(cache=True, inline='always')
def _seg(x, y, cx, cy, px, py):
    ox = x + cx*HULL_OFF; oy = y + cy*HULL_OFF
    t = min(max((px-ox)*cx + (py-oy)*cy, -HULL_HALF), HULL_HALF)
    return math.hypot(px-(ox+cx*t), py-(oy+cy*t))


@njit(cache=True, inline='always')
def _cross(ax, ay, bx, by, px, py):
    return (bx-ax)*(py-ay) - (by-ay)*(px-ax)


@njit(cache=True, inline='always')
def _xseg(ax, ay, bx, by, px, py, qx, qy):  # 선분 AB와 PQ가 엇갈리는가(끝점 접촉은 안 셈)
    d1 = _cross(ax, ay, bx, by, px, py); d2 = _cross(ax, ay, bx, by, qx, qy)
    d3 = _cross(px, py, qx, qy, ax, ay); d4 = _cross(px, py, qx, qy, bx, by)
    return d1*d2 < 0.0 and d3*d4 < 0.0


@njit(cache=True, inline='always')
def _tear(x, y, cx, cy, sx, sy, R, hx, hy, m):
    # T161i 조석 거성(엔진 BlueGiant.tear_hits): 선체 축 선분이 원(S, R)과 끝점 T의 볼록 껍질에 닿는가
    if _seg(x, y, cx, cy, sx, sy) < R: return True
    ux = hx - sx; uy = hy - sy; ul = math.hypot(ux, uy)
    if ul <= 1e-9 or m <= 1.0: return False
    ux /= ul; uy /= ul
    tx = sx + ux*R*m; ty = sy + uy*R*m
    ca = 1.0/m; sa = math.sqrt(1.0 - ca*ca)
    p1x = sx + R*(ux*ca - uy*sa); p1y = sy + R*(uy*ca + ux*sa)
    p2x = sx + R*(ux*ca + uy*sa); p2y = sy + R*(uy*ca - ux*sa)
    ox = x + cx*HULL_OFF; oy = y + cy*HULL_OFF
    ax = ox - cx*HULL_HALF; ay = oy - cy*HULL_HALF; bx = ox + cx*HULL_HALF; by = oy + cy*HULL_HALF
    e1 = _cross(tx, ty, p1x, p1y, ax, ay); e2 = _cross(p1x, p1y, p2x, p2y, ax, ay); e3 = _cross(p2x, p2y, tx, ty, ax, ay)
    if (e1 > 0.0 and e2 > 0.0 and e3 > 0.0) or (e1 < 0.0 and e2 < 0.0 and e3 < 0.0): return True
    return _xseg(ax, ay, bx, by, tx, ty, p1x, p1y) or _xseg(ax, ay, bx, by, tx, ty, p2x, p2y)


@njit(cache=True, parallel=True)
def _kern(A, B, A2, B2, A3, B3, hasA3, SH, L, maxf, trace,
          ship, v0, rot0, fuel0, vmax, wb, mg,
          BBf, BBP, PUf, pon, WBf, VENf, JETf, FRBf, MGRf, ABf, GEOf, CLf, RFf, CHf, Wf, SUf, crad, astp, ST_r, stp,
          rpts, roff, rcum, rinfo, star, has_star, goal, goal_r, has_goal, FINf, has_fin, TUf,
          GM, has_gun, rcp, ralive, ally, WBon, GEOon, STdep,
          has_fire, shield, frb_once, grav, pulsar_flag, chk_code, chk_sh, K, KI,
          res, fr, fuel_o, got, peak, warped, bounces, charge_f, bounce_f, heat_o, peak_heat, frost_f, mag_f, cloud_f,
          shield_f, sprite_f, board_f, exit_f, geo_f, wind_f, frb_n, frb_f, jet_f, lock_f, mgr_f, steam_f, fin_f, fin_age, seal_n, frz_n, frz_f, cap_n, tow_f, resc, gun_f, done, tr,
          has_tess, has_room, TCf, TPf, TROOM, core_f, pt, pt_f, CLP, CTP, DKf, DKg, HUf, COLf, has_col, sw_f):
    n = A.shape[0]
    k_mgr_margin = K[0]; k_mgr_turn = K[1]; k_sgr_step = K[2]; k_sgr_half_w = K[3]; k_mag_margin = K[4]; k_mag_turn = K[5]; k_frost_margin = K[6]; k_heat_margin = K[7]; k_wind_accel = K[8]; k_wind_margin = K[9]; k_wind_outer = K[10]; k_frb_step = K[11]; k_frb_push = K[12]; k_jet_half_w = K[13]; k_blue_accel = K[14]; k_blue_reach = K[15]; k_tgf_margin = K[16]; k_fin_reach = K[17]; k_sprite_margin = K[18]; k_sprite_half = K[19]; k_gate_r = K[20]; k_ch_r = K[21]; k_ch_ratio = K[22]; k_ice_k = K[23]; k_r_fire = K[24]; k_r_spr = K[25]; k_r_cool = K[26]; k_spr_fuel = K[27]; k_ice_drag = K[28]; k_heat_rate = K[29]
    k_sgr_period = KI[0]; k_frb_period = KI[1]; k_jet_period = KI[2]; k_giant_on = KI[3]; k_tgf_flash = KI[4]; k_tgf_lock = KI[5]; k_shield_grace = KI[6]
    start = max(L, 0)
    nBB = BBf.shape[0]; nPU = PUf.shape[0]; nWB = WBf.shape[0]; nVEN = VENf.shape[0]; nJ = JETf.shape[0]
    nF = FRBf.shape[0]; nM = MGRf.shape[0]; nAB = ABf.shape[0]; nG = GEOf.shape[0]; nCL = CLf.shape[0]
    nRF = RFf.shape[0]; nCH = CHf.shape[0]; nW = Wf.shape[0]; nSU = SUf.shape[0]; nAS = astp.shape[0]; nST = stp.shape[0]
    nCT = CTP.shape[0]; nDK = DKf.shape[0]; nH = HUf.shape[0]
    DKH = math.radians(DISK_GAP_DEG)*0.5
    has_cryo = False  # T151a 극저온탄이 있는가
    for j in range(TUf.shape[0]):
        if TUf[j, 7] == 2.0 and TUf[j, 11] == 1.0: has_cryo = True
    nRL = rinfo.shape[0]; nchk = chk_code.shape[0]; nTU = TUf.shape[0]; nR = rcp.shape[0]; nTC = TCf.shape[0]; nTP = TPf.shape[0]
    for e in prange(n):
        x = ship[0]; y = ship[1]; vx = 0.0; vy = 0.0; rot = rot0; fuel = fuel0
        r_ = 0; f_r = 0; g_ = False; pk = 0.0; wp = 0; bo = 0; chf = -1; bof = -1
        ht = 0.0; pht = 0.0; frf = 0; mgf = 0; stf = 0; clf = 0; shf = -1; spf = 0; bdf = -1; exf = -1
        gef = 0; maf = 0; wif = 0; fbn = 0; fbf = -1; jtf = 0; lkf = 0; lku = -1; mrf = 0
        finf = -1; fine = -1; fina = -1; infin = False; sln = 0
        fzu = -1; fzn = 0; fzf = 0; cpn = 0
        tow = False; twf = -1; gnf = 0
        tu_last = np.full(nTU, -10**9, np.int64)
        cfp = np.zeros((nTU, 2)); cfu = np.full(nTU, -1, np.int64)  # T151a 서리 자리·끝 프레임(period >= CRYO_F라 포대마다 하나)
        ride = -1; rs = 0.0; rsp = 0.0
        rused = np.zeros(nRL, np.bool_); cool = np.zeros(nW, np.int64); charged = np.zeros(nCH, np.bool_)
        frb_last = np.full((nF, 3), -10**9, np.int64); prev_ov = np.zeros(nchk, np.bool_); cv = np.zeros(nchk, np.bool_)
        prx = x; pry = y; inS = False
        sh = 0 if shield else 2
        last_in = -10**9
        dn = maxf - 1
        tph = 0 if has_tess else 2; cof = -1; ptk = -1; ptf = -1
        cdead = np.zeros(nBB, np.bool_); swf = -1; ch = 0.0; cr = 0.0; cs = 0.0; kk = 0.0  # T161a 붕괴
        sdead = np.zeros(nSU, np.bool_)  # T161i 삼킨 청색 거성
        wbdead = np.zeros(nWB, np.bool_)  # T161f 삼킨 강착류 띠
        rdead = np.zeros(nRF, np.bool_)  # T161b 삼킨 초가속 반사판
        wdead = np.zeros(nW, np.bool_); wblk = np.zeros(nW, np.bool_)  # T161c 삼킨 붕괴 웜홀 끝점 · 죽은 출구 칸에 들어가 막힌 입구
        wx0 = wb[0]; wy0 = wb[1]; ww = wb[2]; wh = wb[3]
        for f in range(start, maxf):
            if f == start:
                vx = v0[0]; vy = v0[1]
            ax = 0.0; ay = 0.0
            if has_col:  # T161a 붕괴 블랙홀: 상태 → 삼킴 → 중력 첫 항
                if infin:
                    kk = min((COLf[7] + (f - fine)*COLf[13])/COLf[6], COLf[8])
                else:
                    kk = min((f + COLf[12])/COLf[6], 1.0)
                ch = COLf[2] + (COLf[3]-COLf[2])*kk; cr = COLf[4] + (COLf[5]-COLf[4])*kk; cs = COLf[9] + (COLf[10]-COLf[9])*kk
                for j in range(nBB):
                    tq = BBf[j, 6]
                    if (not cdead[j]) and (tq == 2 or tq == 3 or tq == 5 or (tq == 12 and TROOM[10] == 1.0)) and math.hypot(BBP[j, f, 0]-COLf[0], BBP[j, f, 1]-COLf[1]) - BBf[j, 2] <= ch:
                        cdead[j] = True
                        if swf < 0: swf = f
                for j in range(nRF):  # T161b 초가속 반사판(엔진 collapse_prey): 판 가운데 거리 − 반길이 ≤ 지평선
                    if (not rdead[j]) and RFf[j, 7] == 1.0 and math.hypot(0.5*(RFf[j, 0]+RFf[j, 2])-COLf[0], 0.5*(RFf[j, 1]+RFf[j, 3])-COLf[1]) - RFf[j, 6] <= ch:
                        rdead[j] = True
                        if swf < 0: swf = f
                for j in range(nW):  # T161c 붕괴 웜홀 끝점(엔진 collapse_prey, collapse_body 22)
                    if (not wdead[j]) and Wf[j, 24] == 1.0 and math.hypot(Wf[j, 0]-COLf[0], Wf[j, 1]-COLf[1]) - 22.0 <= ch:
                        wdead[j] = True
                        if swf < 0: swf = f
                for j in range(nWB):  # T161f 강착류 띠(엔진 collapse_prey, collapse_body = 반길이)
                    if (not wbdead[j]) and WBf[j, 8] == 1.0 and math.hypot(WBf[j, 0]-COLf[0], WBf[j, 1]-COLf[1]) - WBf[j, 5] <= ch:
                        wbdead[j] = True
                        if swf < 0: swf = f
                for j in range(nSU):  # T161i 청색 거성(엔진 Gravity 그룹 collapse_body = 몸 112)
                    if (not sdead[j]) and SUf[j, 4] == 1.0 and math.hypot(SUf[j, 0]-COLf[0], SUf[j, 1]-COLf[1]) - BBf[int(SUf[j, 3]), 2] <= ch:
                        sdead[j] = True; cdead[int(SUf[j, 3])] = True
                        if swf < 0: swf = f
                if grav:
                    dx = COLf[0] - x; dy = COLf[1] - y; raw = math.hypot(dx, dy)
                    d = max(raw, COLf[11])
                    k = 0.0 if ((raw > cr) or (raw <= 1e-4)) else cs/(d*d)/max(raw, 1e-9)
                    ax += dx*k; ay += dy*k
            ride0 = ride; gon = False; infin0 = infin; tj = False
            if grav:
                for j in range(nBB):
                    if cdead[j]: continue
                    m = BBf[j, 7]
                    if has_gun and (not infin):
                        gm = GM[j, f]
                        if gm != 1.0:
                            gon = True; m = m*gm
                    if m != 0.0:
                        dx = BBP[j, f, 0] - x; dy = BBP[j, f, 1] - y; raw = math.hypot(dx, dy)
                        d = max(raw, BBf[j, 5])
                        k = 0.0 if ((raw > BBf[j, 3]) or (raw <= 1e-4)) else BBf[j, 4]/(d*d)/max(raw, 1e-9)
                        ax += dx*k*m; ay += dy*k*m
                for j in range(nPU):
                    m = PUf[j, 2]
                    if pulsar_flag and pon[j, f] and m != 0.0:
                        dx = PUf[j, 0] - x; dy = PUf[j, 1] - y; raw = math.hypot(dx, dy)
                        d = max(raw, PULSAR[3])
                        k = 0.0 if ((raw > PULSAR[1]) or (raw <= 1e-4)) else PULSAR[2]/(d*d)/max(raw, 1e-9)
                        ax += dx*k*m; ay += dy*k*m
            whit = False; hitj = False
            if nWB > 0 or nVEN > 0:
                hit = False
                for j in range(nWB):
                    ca = WBf[j, 2]; sa = WBf[j, 3]; acc = WBf[j, 4]
                    rx = x - WBf[j, 0]; ry = y - WBf[j, 1]; lx = rx*ca + ry*sa; ly = -rx*sa + ry*ca
                    if WBf[j, 7] != 0.0:  # T161f 호 띠
                        if wbdead[j] or not (WBon[j, f] == 1 or (WBon[j, f] == 2 and not infin)): continue
                        rb = abs(WBf[j, 7]); sg = 1.0 if WBf[j, 7] > 0 else -1.0
                        qx = lx; qy = ly - WBf[j, 7]
                        ph = math.atan2(qx, -sg*qy)
                        if abs(math.hypot(qx, qy) - rb) < WBf[j, 6] and abs(ph)*rb < WBf[j, 5]:
                            tx = math.cos(ph); ty = sg*math.sin(ph)
                            ax += (ca*tx - sa*ty)*acc; ay += (sa*tx + ca*ty)*acc; hit = True
                    elif (not wbdead[j]) and (WBon[j, f] == 1 or (WBon[j, f] == 2 and not infin)) and (abs(lx) < WBf[j, 5]) and (abs(ly) < WBf[j, 6]):
                        ax += ca*acc; ay += sa*acc; hit = True
                for j in range(nVEN):
                    rx = x - VENf[j, 0]; ry = y - VENf[j, 1]; d = math.hypot(rx, ry)
                    if (d >= VENf[j, 2] + k_wind_margin) and (d < VENf[j, 3]*k_wind_outer):
                        dd = max(d, 1e-9); spin = VENf[j, 4]
                        ax += -ry/dd*spin*k_wind_accel; ay += rx/dd*spin*k_wind_accel; hit = True
                whit = ride < 0 and hit
            if nJ > 0:
                for j in range(nJ):
                    tp = int(JETf[j, 0]); px = JETf[j, 1]; py = JETf[j, 2]; b = JETf[j, 3]; gr = JETf[j, 4]
                    cd = JETf[j, 5]; sd = JETf[j, 6]; sh_ = int(JETf[j, 7])
                    rx = x - px; ry = y - py
                    if tp == J_BLUE:
                        al = rx*cd + ry*sd; sd_ = -rx*sd + ry*cd
                        if ride < 0 and (al >= b) and (al < gr*JETf[j, 9]) and (abs(sd_) < JETf[j, 8]):
                            ax += cd*JETf[j, 10]; ay += sd*JETf[j, 10]; hitj = True
                    elif tp == J_TGF and (f + sh_) % k_jet_period < k_tgf_flash:
                        if ride < 0 and (math.hypot(rx, ry) < b + JETf[j, 11]):
                            lku = max(lku, f + int(JETf[j, 12]))
            for j in range(nTU):  # T110a 봉인탄 / T110b 빙결탄·캡슐: 프레임 시작 위치, 잠김은 TGF와 같은 lku
                if TUf[j, 7] != 0.0 and TUf[j, 7] < 4.0 and TUf[j, 8] == 1.0 and (not infin):
                    g = f + int(TUf[j, 5]); per = int(TUf[j, 6]); age = g % per; a = age - SHELL_WARN
                    if a >= 0:
                        dd = TU_BODY + TUf[j, 9]*a*DT
                        sid = g // per
                        if dd <= TUf[j, 4] and tu_last[j] != sid:
                            sx = TUf[j, 0] + TUf[j, 2]*dd; sy = TUf[j, 1] + TUf[j, 3]*dd
                            if math.hypot(x-sx, y-sy) < TUf[j, 10]:
                                tu_last[j] = sid
                                if TUf[j, 7] == 3.0:
                                    fuel = min(fuel0, fuel + fuel0*CAP_RATIO); cpn += 1
                                elif sh == 0:
                                    sh = 1; last_in = f; shf = f
                                elif TUf[j, 7] == 2.0:
                                    if TUf[j, 11] == 1.0:
                                        fzu = f + CRYO_FREEZE; fzn += 1
                                        cfp[j, 0] = x; cfp[j, 1] = y; cfu[j] = f + CRYO_F
                                    else:
                                        fzu = f + (FREEZE // 2 if ally else FREEZE); fzn += 1
                                else:
                                    lku = max(lku, f + (BURST_LOCK if TUf[j, 11] == 1.0 else (SEAL_LOCK // 2 if ally else SEAL_LOCK))); sln += 1
                    if TUf[j, 7] == 1.0 and TUf[j, 11] == 1.0:  # T151b 사거리 끝 폭발(엔진 Turret.burst_hits)
                        gb = g - int(TUf[j, 12]); sid = gb // per
                        if gb % per < BURST_F and tu_last[j] != sid and math.hypot(x-(TUf[j, 0] + TUf[j, 2]*TUf[j, 4]), y-(TUf[j, 1] + TUf[j, 3]*TUf[j, 4])) < BURST_R:
                            tu_last[j] = sid
                            if sh == 0:
                                sh = 1; last_in = f; shf = f
                            else:
                                lku = max(lku, f + BURST_LOCK); sln += 1
            if not tow:  # T118a 구조 캡슐: 프레임 시작 위치
                for j in range(nR):
                    if ralive[j, f] and math.hypot(x-rcp[j, f, 0], y-rcp[j, f, 1]) < RESCUE_HIT:
                        tow = True; twf = f
                        break
            locked = f < lku
            if locked: lkf += 1
            frz = f < fzu
            if frz: fzf += 1
            if whit and not frz: wif += 1
            if hitj and not frz: jtf += 1
            if gon and (not frz) and ride0 < 0: gnf += 1
            if not frz:
                for j in range(nF):
                    px = FRBf[j, 0]; py = FRBf[j, 1]; b = FRBf[j, 2]; gr = FRBf[j, 3]; sh_ = int(FRBf[j, 4])
                    for i_ in range(int(FRBf[j, 5])):  # T141b 반복 FRB 겹(원본 = 1)
                        g = f + sh_ - i_*FRB_REPEAT_GAP; wv = g // k_frb_period; k = g - wv*k_frb_period
                        r_now = b + k*k_frb_step
                        if r_now >= gr: continue
                        r_prev = b + (k - 1)*k_frb_step
                        rx = x - px; ry = y - py; d = math.hypot(rx, ry)
                        z = (ride < 0) and (d <= r_now) and (math.hypot(prx - px, pry - py) > r_prev)
                        if frb_once: z = z and (frb_last[j, i_] != wv)
                        if z:
                            dd = max(d, 1e-9)
                            ax += rx/dd*k_frb_push/DT; ay += ry/dd*k_frb_push/DT
                            frb_last[j, i_] = wv; fbn += 1
                            if fbf < 0: fbf = f
                            break
            prx = x; pry = y
            if not frz:
                on = (((f >= A[e]) and (f < B[e])) or ((f >= A2[e]) and (f < B2[e])) or (hasA3 and (f >= A3[e]) and (f < B3[e]))) \
                    and (fuel > 0) and (not locked)
                if on:
                    fuel = max(0.0, fuel - DT)
                    tht = THT if tow else TH
                    ax = ax + math.cos(rot)*tht; ay = ay + math.sin(rot)*tht
                nvx = vx + ax*DT; nvy = vy + ay*DT; sp = math.hypot(nvx, nvy)
                vm = FINf[5] if (has_fin and infin) else vmax
                if sp > vm:
                    sc = vm/max(sp, 1e-9); nvx *= sc; nvy *= sc
                if nvx*nvx+nvy*nvy > 1: rot = math.atan2(nvy, nvx)
                vx = nvx; vy = nvy
                x = x+vx*DT; y = y+vy*DT
                wr = ride >= 0
                if wr:
                    j = ride
                    if on: rsp = min(rsp + (THTDT if tow else THDT), vm)
                    rs = rs + rsp*DT
                    o0 = roff[j]; last = roff[j+1] - 1 - o0; Lr = rcum[roff[j+1]-1]
                    s = min(rs, Lr)
                    lo = 0; hi = last + 1  # searchsorted(cum, s, 'right')
                    while lo < hi:
                        mid = (lo + hi) >> 1
                        if rcum[o0+mid] <= s: lo = mid + 1
                        else: hi = mid
                    i = min(max(lo, 1), last)
                    sgx = rpts[o0+i, 0] - rpts[o0+i-1, 0]; sgy = rpts[o0+i, 1] - rpts[o0+i-1, 1]; sl = math.hypot(sgx, sgy)
                    dx_ = sgx/max(sl, 1e-12); dy_ = sgy/max(sl, 1e-12)
                    u = min(max((s - rcum[o0+i-1]) / max(rcum[o0+i] - rcum[o0+i-1], 1e-9), 0.0), 1.0)
                    px_ = rpts[o0+i-1, 0] + sgx*u; py_ = rpts[o0+i-1, 1] + sgy*u
                    ex = rs >= Lr
                    if ex:
                        px_ = rinfo[j, 0] + rinfo[j, 2]*(rs - Lr); py_ = rinfo[j, 1] + rinfo[j, 3]*(rs - Lr)
                        dx_ = rinfo[j, 2]; dy_ = rinfo[j, 3]
                    x = px_; y = py_; vx = dx_*rsp; vy = dy_*rsp
                    rot = math.atan2(dy_, dx_)
                    if ex:
                        ride = -1; exf = f
                ent = False
                if has_fin:
                    ent = (not infin) and (math.hypot(x-FINf[0], y-FINf[1]) < FINf[2])
                    if ent:
                        infin = True; finf = f+1; fine = f
                nact = not wr
                for j in range(nRF):
                    if rdead[j]: continue
                    cx = math.cos(rot); cy = math.sin(rot); ox = x + cx*HULL_OFF; oy = y + cy*HULL_OFF
                    h0x = ox - cx*HULL_HALF; h0y = oy - cy*HULL_HALF; h1x = ox + cx*HULL_HALF; h1y = oy + cy*HULL_HALF
                    q0x = RFf[j, 0]; q0y = RFf[j, 1]; q1x = RFf[j, 2]; q1y = RFf[j, 3]
                    abx = q1x-q0x; aby = q1y-q0y; den = max(abx*abx+aby*aby, 1e-9)
                    bd = np.inf; bhx = 0.0; bhy = 0.0; bpx = 0.0; bpy = 0.0
                    for c in range(4):
                        if c < 2:
                            hx = h0x if c == 0 else h1x; hy = h0y if c == 0 else h1y
                            t = min(max(((hx-q0x)*abx + (hy-q0y)*aby) / den, 0.0), 1.0)
                            ppx = q0x+abx*t; ppy = q0y+aby*t
                        else:
                            qx = q0x if c == 2 else q1x; qy = q0y if c == 2 else q1y
                            hbx = h1x-h0x; hby = h1y-h0y
                            t = min(max(((qx-h0x)*hbx + (qy-h0y)*hby) / max(hbx*hbx+hby*hby, 1e-9), 0.0), 1.0)
                            hx = h0x+hbx*t; hy = h0y+hby*t; ppx = qx; ppy = qy
                        dd = math.hypot(hx-ppx, hy-ppy)
                        if dd < bd:
                            bd = dd; bhx = hx; bhy = hy; bpx = ppx; bpy = ppy
                    bhx = 0 + bhx; bhy = 0 + bhy; bpx = 0 + bpx; bpy = 0 + bpy  # sim12 sum(np.where(...)) = 0 + 값
                    nx = (bhx-bpx)/max(bd, 1e-9); ny = (bhy-bpy)/max(bd, 1e-9)
                    vn = vx*nx + vy*ny
                    if nact and (bd < CONTACT) and (bd > 1e-6) and (vn < 0):
                        vx = (vx - 2*vn*nx)*RFf[j, 4]; vy = (vy - 2*vn*ny)*RFf[j, 4]
                        if RFf[j, 5] > 0:  # T136a 가속 반사판: 상한으로 자름(엔진 ship.max_speed)
                            vmb = FINf[5] if (has_fin and infin) else vmax
                            spb = math.hypot(vx, vy)
                            if spb > vmb:
                                scb = vmb/spb; vx *= scb; vy *= scb
                        x = x + nx*(CONTACT-bd); y = y + ny*(CONTACT-bd)
                        if vx*vx+vy*vy > 1: rot = math.atan2(vy, vx)
                        bo += 1
                        if bof < 0: bof = f
                for j in range(nRL):
                    if nact and (not rused[j]) and (ride < 0):
                        o0 = roff[j]
                        if math.hypot(x-rpts[o0, 0], y-rpts[o0, 1]) < k_gate_r + REACH:
                            rused[j] = True; ride = j; rs = 0.0
                            rsp = math.hypot(vx, vy); bdf = f
                            x = rpts[o0, 0]; y = rpts[o0, 1]
                            vx = rinfo[j, 4]*rsp; vy = rinfo[j, 5]*rsp; rot = rinfo[j, 6]
                for j in range(nCH):
                    if (not charged[j]) and (math.hypot(x-CHf[j, 0], y-CHf[j, 1]) < k_ch_r + REACH):
                        charged[j] = True; fuel = min(fuel0, fuel + fuel0*k_ch_ratio); chf = f
                tj = False
                if has_tess and tph < 2:  # T126b 테서랙트(엔진 _tess_step: 접촉 뒤·능력 앞, 넘어간 프레임은 능력·검사 없음)
                    if tph == 0:
                        for j in range(nTC):
                            if TROOM[10] == 1.0:  # T161d 끌리는 문: 이 프레임 자리(BBP) · 삼킨 문은 코어 없음
                                jb = int(TROOM[11]) + j
                                if cdead[jb] or math.hypot(x-BBP[jb, f, 0], y-BBP[jb, f, 1]) >= TROOM[8]: continue
                            elif math.hypot(x-TCf[j, 0], y-TCf[j, 1]) >= TROOM[8]: continue
                            if True:
                                tj = True; cof = f
                                if has_room:
                                    tph = 1; ride = -1
                                    x = TROOM[0] + TROOM[4]; y = TROOM[1] + TROOM[5]; vx = TROOM[6]; vy = TROOM[7]
                                    if vx*vx+vy*vy > 1: rot = math.atan2(vy, vx)
                                    prx = x; pry = y
                                    wx0 = TROOM[0]; wy0 = TROOM[1]; ww = TROOM[2]; wh = TROOM[3]
                                else:
                                    r_ = 17; f_r = f+1
                                break
                    else:
                        for j in range(nTP):
                            if math.hypot(x-TPf[j, 0], y-TPf[j, 1]) < TROOM[9]:
                                tj = True; r_ = 16; f_r = f+1; ptk = j; ptf = f
                                break
                if not tj:
                    act2 = ride < 0
                    mv = ride < 0
                    stm = False; smx = 1.0; sfm = 0.0
                    if nAB > 0 or nG > 0 or nH > 0 or has_cryo:
                        inF = False; inM = False; turn = 0.0; mturn = 0.0; inH = False; dmx = 1.0
                        inS = False
                        for j in range(nAB):
                            if cdead[int(ABf[j, 14])]: continue  # T161b 삼킨 능력 행성(엔진 그룹에서 빠짐)
                            tp = int(ABf[j, 0]); px = ABf[j, 1]; py = ABf[j, 2]; b = ABf[j, 3]; spin = ABf[j, 4]
                            d = math.hypot(x-px, y-py)
                            if tp == AB_ICE:
                                if d < (b + k_frost_margin)*ABf[j, 7]:
                                    inF = True; dmx = max(dmx, ABf[j, 8])
                            elif tp == AB_FIRE:
                                if d < (b + k_heat_margin)*ABf[j, 7]: inH = True
                            elif tp == AB_SKIP:
                                pass
                            elif tp == AB_MGR:
                                if d < b + k_mgr_margin:
                                    inM = True; mturn += spin
                                    if act2: mgf += 1
                            elif tp == AB_SPRITE:
                                da = abs((math.atan2(y-py, x-px) - ABf[j, 6] + np.pi) % TWO_PI - np.pi)
                                shf_ = k_sprite_half if ABf[j, 9] == 0.0 else ABf[j, 9]
                                if (d >= b + k_sprite_margin) and (d < ABf[j, 5]) and (da <= shf_):
                                    inS = True
                                    if ABf[j, 10] > smx: smx = ABf[j, 10]
                                    if ABf[j, 15] > sfm: sfm = ABf[j, 15]  # T161g 검은 요정 급유(프레임당)
                            else:
                                inT = d < b + k_mag_margin
                                if (not inT) and ABf[j, 11] == 1.0:  # T145b 자기꼬리 물방울(엔진 in_tail)
                                    tR_ = b + k_mag_margin; tL_ = tR_ + MAGTAIL_LEN - MAGTAIL_END; tx_ = x - px; ty_ = y - py
                                    tq_ = min(max((tx_*ABf[j, 12] + ty_*ABf[j, 13]) / tL_, 0.0), 1.0)
                                    inT = math.hypot(tx_ - ABf[j, 12]*(tq_*tL_), ty_ - ABf[j, 13]*(tq_*tL_)) < tR_ + (MAGTAIL_END - tR_)*tq_
                                if inT:
                                    inM = True
                                    if ABf[j, 11] == 1.0: turn += spin*MAGTAIL_TURN
                                    else: turn += spin
                        if has_cryo and not infin:  # T151a 극저온 서리(엔진 CryoFrost.in_zone, 감속 = 얼음)
                            for j in range(nTU):
                                if f < cfu[j] and math.hypot(x-cfp[j, 0], y-cfp[j, 1]) < CRYO_R: inF = True
                        for j in range(nG):
                            h = int(GEOf[j, 3]); gs = 1 if (f + SH[e] + int(GEOf[j, 4])) % (2*h) < h else -1
                            inG = math.hypot(x-GEOf[j, 0], y-GEOf[j, 1]) < GEOf[j, 2]
                            if (not inG) and GEOf[j, 6] == 1.0:  # T151b 설치된 자기꼬리 물방울(엔진 MagtailZone.in_zone)
                                tR_ = GEOf[j, 2]; tL_ = tR_ + MAGTAIL_LEN - MAGTAIL_END; tx_ = x - GEOf[j, 0]; ty_ = y - GEOf[j, 1]
                                tq_ = min(max((tx_*GEOf[j, 7] + ty_*GEOf[j, 8]) / tL_, 0.0), 1.0)
                                inG = math.hypot(tx_ - GEOf[j, 7]*(tq_*tL_), ty_ - GEOf[j, 8]*(tq_*tL_)) < tR_ + (MAGTAIL_END - tR_)*tq_
                            if inG and (GEOon[j, f] == 1 or (GEOon[j, f] == 2 and not infin)):
                                inM = True; turn += gs*GEOf[j, 5]
                                if act2: gef += 1
                        for j in range(nH):  # T141b 허리케인 바깥 고리(폭풍 자리 = stp[j, f])
                            jj = int(HUf[j, 0])
                            if (HUf[j, 3] == 0.0 or not infin) and math.hypot(x-stp[jj, f, 0], y-stp[jj, f, 1]) < HUf[j, 1]:
                                inM = True; turn += HUf[j, 2]
                        stm = inF and inH and mv  # T96j 상쇄(엔진: 출발 뒤 탄 프레임 밖에서만 _apply_abilities)
                        if stm:
                            inF = False
                            if act2: stf += 1
                        inF = inF and mv
                        if inF and act2: frf += 1
                        if inF:
                            ik = k_ice_k if dmx == 1.0 else 1 - (k_ice_drag*dmx)*DT
                            vx = vx*ik; vy = vy*ik
                        inM = inM and act2
                        if inM: maf += 1
                        th = (turn*k_mag_turn + mturn*k_mgr_turn)*DT
                        if mv and ((turn != 0) or (mturn != 0)):
                            c_ = math.cos(th); s_ = math.sin(th)
                            nvx = vx*c_ - vy*s_; nvy = vx*s_ + vy*c_
                            vx = nvx; vy = nvy
                            if vx*vx+vy*vy > 1: rot = math.atan2(vy, vx)
                        inSm = inS and mv; inS = inS and act2
                        if inS: spf += 1
                        if inSm: fuel = min(fuel0, fuel + (k_spr_fuel if sfm == 0.0 else sfm))
                    if has_fire:
                        inH2 = False; hmx = 1.0
                        for j in range(nAB):
                            if int(ABf[j, 0]) == AB_FIRE:
                                if math.hypot(x-ABf[j, 1], y-ABf[j, 2]) < (ABf[j, 3] + k_heat_margin)*ABf[j, 7]:
                                    inH2 = True; hmx = max(hmx, ABf[j, 8])
                        rfire = k_r_fire if hmx == 1.0 else (k_heat_rate*hmx)*DT
                        rspr = k_r_spr if smx == 1.0 else k_r_spr*smx
                        rate = 0.0 if stm else (rfire if inH2 else (rspr if inS else k_r_cool))
                        if act2: ht = min(max(ht + rate, 0.0), 1.0)
                        pht = max(pht, ht)
                    if nCL > 0:
                        hid = False
                        for j in range(nCL):
                            if math.hypot(x-CLP[j, f, 0], y-CLP[j, f, 1]) < CLf[j, 2]: hid = True
                        if act2 and hid: clf += 1
            if tj:
                if trace:
                    t_ = f - start
                    tr[t_, 0, e] = x; tr[t_, 1, e] = y; tr[t_, 2, e] = vx; tr[t_, 3, e] = vy; tr[t_, 4, e] = fuel
                if r_ != 0:
                    dn = f
                    break
                continue
            for j in range(nW):
                cool[j] = max(0, cool[j] - 1)
            pk = max(pk, math.hypot(vx, vy))
            if has_star and (math.hypot(x-star[0], y-star[1]) < STAR_R): g_ = True
            # 검사 — sim22 checks 순서
            cx = math.cos(rot); cy = math.sin(rot)
            ci = 0
            cv[ci] = ht >= 1.0; ci += 1
            for j in range(nSU):
                if sdead[j]:
                    cv[ci] = False
                elif has_col and SUf[j, 2] == 1.0:
                    cv[ci] = _tear(x, y, cx, cy, SUf[j, 0], SUf[j, 1], crad[j, f], COLf[0], COLf[1], TIDAL_TIP0 + TIDAL_TIP1*min(kk, 1.0))
                else:
                    cv[ci] = _seg(x, y, cx, cy, SUf[j, 0], SUf[j, 1]) < crad[j, f]
                ci += 1
            for j in range(nBB):
                if BBf[j, 6] != 10 and BBf[j, 6] != 12:
                    cv[ci] = (not cdead[j]) and _seg(x, y, cx, cy, BBP[j, f, 0], BBP[j, f, 1]) < BBf[j, 8]; ci += 1
            for j in range(nJ):
                if int(JETf[j, 0]) == J_GIANT:
                    rx = x - JETf[j, 1]; ry = y - JETf[j, 2]; cd = JETf[j, 5]; sd = JETf[j, 6]
                    al = rx*cd + ry*sd; sd_ = -rx*sd + ry*cd
                    on_ = (f + int(JETf[j, 7])) % k_jet_period < k_giant_on
                    cv[ci] = on_ and (al >= JETf[j, 3]) and (al < JETf[j, 4]*JETf[j, 9]) and (abs(sd_) < JETf[j, 8]); ci += 1
            for j in range(nM):
                px = MGRf[j, 0]; py = MGRf[j, 1]
                n_ = f + int(MGRf[j, 4]) + SH[e]
                k = n_ % k_sgr_period; R1 = MGRf[j, 2] + k*k_sgr_step
                ev_ = int(MGRf[j, 7]); stp_ = MGRf[j, 8]; dd_ = cdead[int(MGRf[j, 6])]  # T161b 붕괴 마그네타 간격·속도, 삼킴
                fl = (MGRf[j, 5] == 1.0) and ((n_ // k_sgr_period) % ev_ == ev_ - 1)
                s1 = math.hypot(x-px, y-py) - R1
                hit = abs(s1) <= k_sgr_half_w
                hit = hit or ((k >= 1) and ((math.hypot(prx-px, pry-py) - (R1 - k_sgr_step))*s1 < 0))
                cv[ci] = hit and (R1 < MGRf[j, 3]) and not fl and not dd_; ci += 1
                if MGRf[j, 5] == 1.0:  # T145b 거대 링(엔진 flare_hits)
                    R2 = MGRf[j, 2] + k*stp_; s2 = math.hypot(x-px, y-py) - R2
                    h2 = (abs(s2) <= FLARE_HALF_W) or ((k >= 1) and ((math.hypot(prx-px, pry-py) - (R2 - stp_))*s2 < 0))
                    cv[ci] = fl and h2 and (R2 < MGRf[j, 3]*FLARE_REACH) and not dd_; ci += 1
            for j in range(nTU):  # T110a 포대 몸체(6) + 레이저 빔(15). T110b 급유선은 몸체 검사 없음. T118a 중력건 = 몸체만
                if TUf[j, 7] != 3.0:
                    cv[ci] = _seg(x, y, cx, cy, TUf[j, 0], TUf[j, 1]) < TU_BODY*HB + HULL_R; ci += 1
                if TUf[j, 7] == 0.0:
                    age = (f + int(TUf[j, 5])) % int(TUf[j, 6])
                    rx = x - TUf[j, 0]; ry = y - TUf[j, 1]; al = rx*TUf[j, 2] + ry*TUf[j, 3]; sd_ = -rx*TUf[j, 3] + ry*TUf[j, 2]
                    on_ = (TUf[j, 8] == 1.0) and (not infin) and (age >= TU_WARN) and (age < TU_WARN + TU_ON)
                    if TUf[j, 11] == 1.0:  # T151a 연사: RAPID_ON x RAPID_SHOTS
                        k_ = age - TU_WARN; pr_ = RAPID_ON + RAPID_GAP
                        on_ = (TUf[j, 8] == 1.0) and (not infin) and (k_ >= 0) and (k_ < pr_*RAPID_SHOTS) and (k_ % pr_ < RAPID_ON)
                    if ally and ((f + int(TUf[j, 5])) // int(TUf[j, 6])) % 3 == 2: on_ = False
                    cv[ci] = on_ and (al >= TU_BODY) and (al < TUf[j, 4]) and (abs(sd_) < LASER_HALF_W); ci += 1
            for j in range(nCT):  # T141a 혜성 꼬리(엔진 Comet.tail_hits, 우주선 중심)
                rx = x - CTP[j, f, 0]; ry = y - CTP[j, f, 1]; dx = CTP[j, f, 2]; dy = CTP[j, f, 3]
                al = min(max(rx*dx + ry*dy, 0.0), CTP[j, f, 5])
                cv[ci] = (not (has_col and CTP[j, f, 4] <= ch)) and math.hypot(rx - dx*al, ry - dy*al) < COMET_TAIL_HALF; ci += 1
            for j in range(nDK):  # T141a 강착원반 고리(엔진 BlackHoleSm.disk_hits, 프레임 시작 자리 prx·pry)
                px = DKf[j, 0]; py = DKf[j, 1]
                s1 = math.hypot(x-px, y-py) - DISK_RADIUS
                hit = (abs(s1) <= DISK_HALF_W) or ((math.hypot(prx-px, pry-py) - DISK_RADIUS)*s1 < 0.0)
                if hit:
                    xg = (math.atan2(y-py, x-px) - DKg[j, f]) % math.pi
                    hit = not ((xg < DKH) or (xg > math.pi - DKH))
                cv[ci] = hit; ci += 1
            for j in range(nPU):
                cv[ci] = _seg(x, y, cx, cy, PUf[j, 0], PUf[j, 1]) < PULSAR[0]*HB + HULL_R; ci += 1
            for j in range(nAS):
                cv[ci] = (not (has_col and astp[j, f, 2] <= ch)) and _seg(x, y, cx, cy, astp[j, f, 0], astp[j, f, 1]) < AST_R + HULL_R; ci += 1
            for j in range(nST):
                cv[ci] = (not (STdep[j] and infin0)) and _seg(x, y, cx, cy, stp[j, f, 0], stp[j, f, 1]) < ST_r[j]; ci += 1
            if has_goal:
                cv[ci] = math.hypot(x-goal[0], y-goal[1]) < goal_r; ci += 1
            inb = (x >= wx0-mg) and (x <= wx0+ww+mg) and (y >= wy0-mg) and (y <= wy0+wh+mg)
            cv[ci] = not inb; ci += 1
            a_ = True  # T96g: 피날레 안에서도 실패·Goal 판정
            any_ov = False
            for i in range(nchk):
                c = cv[i]
                if chk_sh[i]:
                    ent2 = a_ and c and (not prev_ov[i]) and (r_ == 0)
                    if ent2 and sh == 0:
                        sh = 1; last_in = f; shf = f
                    inv = (sh == 1) and (f - last_in <= k_shield_grace)
                    hit = (a_ and c and (r_ == 0)) if sh == 2 else (ent2 and (not inv))
                    prev_ov[i] = c; any_ov = any_ov or c
                else:
                    hit = a_ and c and (r_ == 0)
                if hit:
                    r_ = chk_code[i]; f_r = f+1
            if sh == 1 and any_ov: last_in = f
            if has_col and r_ == 0:  # T161a 지평선 → 시간 초과(엔진 _apply_hazards 끝)
                if math.hypot(x-COLf[0], y-COLf[1]) < ch:
                    r_ = 5; f_r = f+1
                elif (not infin) and f + COLf[12] >= COLf[6]:
                    r_ = 21; f_r = f+1
            if r_ != 0 and infin and fina < 0:
                fina = f - fine
            if r_ == 0:
                for j in range(nW):
                    if Wf[j, 17] > 0.5 or wdead[j]:
                        continue
                    if wblk[j]:
                        if math.hypot(x-Wf[j, 0], y-Wf[j, 1]) < Wf[j, 7]+REACH:
                            continue
                        wblk[j] = False
                    if cool[j] <= 0 and (math.hypot(x-Wf[j, 0], y-Wf[j, 1]) < Wf[j, 7]+REACH):
                        if Wf[j, 8] > 0.5 and Wf[j, 18] > 0.5:  # T161c 붕괴 웜홀: 출구 셋
                            sl = min(((f + WSEL + int(Wf[j, 14])) % int(Wf[j, 15])) // int(Wf[j, 16]), 2)
                            tk = int(Wf[j, 2]) if sl == 0 else (int(Wf[j, 13]) if sl == 1 else int(Wf[j, 23]))
                            if wdead[tk]:
                                wblk[j] = True
                            else:
                                cool[tk] = 78; wp += 1
                                if sl == 0:
                                    x = Wf[j, 5]+Wf[j, 3]; y = Wf[j, 6]+Wf[j, 4]
                                elif sl == 1:
                                    x = Wf[j, 9]+Wf[j, 11]; y = Wf[j, 10]+Wf[j, 12]
                                else:
                                    x = Wf[j, 19]+Wf[j, 21]; y = Wf[j, 20]+Wf[j, 22]
                        elif Wf[j, 8] > 0.5 and ((f + WSEL + int(Wf[j, 14])) % int(Wf[j, 15])) >= int(Wf[j, 16]):
                            cool[int(Wf[j, 13])] = 78; wp += 1
                            x = Wf[j, 9]+Wf[j, 11]; y = Wf[j, 10]+Wf[j, 12]
                        else:
                            cool[int(Wf[j, 2])] = 78; wp += 1
                            x = Wf[j, 5]+Wf[j, 3]; y = Wf[j, 6]+Wf[j, 4]
            if trace:
                t_ = f - start
                tr[t_, 0, e] = x; tr[t_, 1, e] = y; tr[t_, 2, e] = vx; tr[t_, 3, e] = vy; tr[t_, 4, e] = fuel
            if r_ != 0:
                dn = f
                break
        if trace:
            for t_ in range(dn + 1 - start, tr.shape[0]):
                tr[t_, 0, e] = x; tr[t_, 1, e] = y; tr[t_, 2, e] = vx; tr[t_, 3, e] = vy; tr[t_, 4, e] = fuel
        res[e] = r_; fr[e] = f_r; fuel_o[e] = fuel; got[e] = g_; peak[e] = pk; warped[e] = wp; bounces[e] = bo
        charge_f[e] = chf; bounce_f[e] = bof; heat_o[e] = ht; peak_heat[e] = pht; frost_f[e] = frf; mag_f[e] = maf; mgr_f[e] = mgf; steam_f[e] = stf
        cloud_f[e] = clf; shield_f[e] = shf; sprite_f[e] = spf; board_f[e] = bdf; exit_f[e] = exf; geo_f[e] = gef
        wind_f[e] = wif; frb_n[e] = fbn; frb_f[e] = fbf; jet_f[e] = jtf; lock_f[e] = lkf; fin_f[e] = finf; fin_age[e] = fina; seal_n[e] = sln
        frz_n[e] = fzn; frz_f[e] = fzf; cap_n[e] = cpn
        tow_f[e] = twf; resc[e] = tow and r_ == 1; gun_f[e] = gnf
        core_f[e] = cof; pt[e] = ptk; pt_f[e] = ptf
        done[e] = dn; sw_f[e] = swf


MOON = {0: (10.0, 90.0, 4.0e5, 40.0), 1: (14.0, 110.0, 7.0e5, 40.0), 2: (18.0, 130.0, 1.1e6, 40.0)}  # BodyClass.MOON


def moon_xy(m, f):
    a = m['ph'] + m['w']*(f*DT)
    return m['c'][0] + math.cos(a)*m['R'], m['c'][1] + math.sin(a)*m['R']


def _bbp(BB, moons, nf):
    P = np.zeros((len(BB), nf, 2))
    for j, b_ in enumerate(BB):
        P[j, :, 0] = b_[0]; P[j, :, 1] = b_[1]
    j0 = len(BB) - len(moons)
    for i, m in enumerate(moons):
        a = m['ph'] + m['w']*(np.arange(nf)*DT)
        P[j0+i, :, 0] = m['c'][0] + np.cos(a)*m['R']; P[j0+i, :, 1] = m['c'][1] + np.sin(a)*m['R']
    return P


def _wrow(w, W, ability_on):  # T145c: 원본 8칸 + 불안정 10칸
    ex = bool(w.get('exit'))
    pa = W[w['partner']]['p'] if (not ex and w.get('partner', -1) >= 0) else (0.0, 0.0)
    off = w.get('off', (0.0, 0.0))
    base = (w['p'][0], w['p'][1], max(0, w.get('partner', 0)), off[0], off[1], pa[0], pa[1], float(w.get('r', WH_R)))
    prey = 1.0 if w.get('hyper') else 0.0  # T161c 붕괴 웜홀 끝점 = 삼킴 대상
    if 'alt' not in w:
        return base + (0.0,)*9 + (1.0 if ex else 0.0,) + (0.0,)*6 + (prey,)
    on = 1.0 if _act(dict(w, strong=True), ability_on) else 0.0
    hy = bool(w.get('hyper'))
    per = int(w.get('per', 240)); pb = W[w['alt']]['p']; ob = w.get('off_b', off)
    tail = (0.0,)*6
    if hy:
        pc = W[w['alt2']]['p']; oc = w.get('off_c', off)
        tail = (1.0, pc[0], pc[1], oc[0], oc[1], w['alt2'])
    return base + (on, pb[0], pb[1], ob[0], ob[1], w['alt'], int(w.get('ph', 0)) % per, per, int(w.get('open', 80 if hy else 120)), 1.0 if ex else 0.0) + tail + (prey,)


def _arr(rows, k):
    return np.array(rows, dtype=np.float64).reshape(-1, k) if rows else np.zeros((0, k))


def _vec(v, n, default=0):
    if v is None: v = default
    return np.ascontiguousarray(np.broadcast_to(np.atleast_1d(np.asarray(v)), (n,)).astype(np.float64))


# INBOX 2026-12-22 09:20: 강화판 × 능력 무효 = 능력 완전히 꺼짐(원본에 무효를 쓸 때와 같음). 원본이 능력 무효 대상인 강화판
#  (용암·액체질소·FRB·제트 셋·요정·마그네타·자기장 행성 · 캐링턴 · 태양풍 · 암흑 성운 · 포대 전부)은 strong을 떼고 item='ability_off'를
#  남겨 원본 무효 규칙(능력 없음·안 쏨·숨김 없음)을 탄다. 원본이 무효 대상이 아닌 것(혜성·초대질량·허리케인·밀리초 펄서·가속 반사판·
#  청색 거성·불안정 웜홀)은 그대로 = 덧붙인 능력만 빠짐. 엔진 AbilityPlanet·GeoStorm·WindBelt·DarkNebula·Turret과 같음.
OFF_FULL_AB = ('ice', 'fire', 'mag', 'sprite', 'frb', 'blue', 'giant', 'tgf', 'magnetar')
def off_full(lay):
    def _f(o, ok=True):
        return dict(o, strong=False) if (ok and o.get('strong') and o.get('item') == 'ability_off') else o
    out = dict(lay)
    if 'planets' in lay: out['planets'] = [_f(p, p.get('ab') in OFF_FULL_AB) for p in lay['planets']]
    for k_ in ('geo', 'wind', 'clouds', 'turret'):
        if k_ in lay: out[k_] = [_f(o) for o in lay[k_]]
    return out


def run(lay, A, B, L=0, A2=None, B2=None, grav=True, maxf=2400, trace=False, lag=0, worm_on=True,
        pulsar_on_flag=True, refl_on=True, charger_on=True, ability_on=True, ship_items=(), A3=None, B3=None, rail_on=True, geo_on=True,
        wind_on=True, frb_once=True, jet_on=True, shift=None, threads=None, ally=False):
    lay = off_full(lay)
    CO = lay.get('collapse')
    if CO:
        # 엔진도 collapse_body()가 있는 것(행성·위성·블랙홀)만 삼킨다 — 나머지 기믹은 양쪽 다 남음. 능력 행성은 엔진이 능력 영역까지 끄므로 T161b 전엔 막음.
        # T162d: 그 밖의 능력 행성(150 장식 초거대 제트)은 지평선 최대(body0 + (body1 − body0)·max(1, kmax)) + 몸체 여유 60보다 멀면 삼켜질 일이 없어 허용
        c0_ = dict(COLLAPSE, **CO); hmax_ = c0_['body0'] + (c0_['body1'] - c0_['body0'])*max(1.0, c0_['kmax'])
        assert not any(p.get('ab') and p.get('ab') not in ('magnetar', 'sprite') and math.hypot(p['p'][0] - CO['p'][0], p['p'][1] - CO['p'][1]) < hmax_ + 60.0 for p in lay.get('planets', [])), 'sim44(T161g·T162d): 지평선이 닿는 능력 행성 삼킴은 마그네타·요정만'
    if lag:
        assert not CO, 'sim44: lag 폴백에는 붕괴 블랙홀이 없음'
        assert not any(o.get('strong') for k_ in ('pulsar', 'wind', 'sun') for o in lay.get(k_, [])), 'sim35: lag 폴백(sim22)에는 강화판 B가 없음'
        assert not (lay.get('comet') or lay.get('smbh') or any(c.get('strong') for c in lay.get('clouds', []))), 'sim36: lag 폴백(sim22)에는 강화판 C가 없음'
        assert not any(o.get('strong') for k_ in ('geo', 'storm') for o in lay.get(k_, [])) and not any(p.get('strong') and p.get('ab') == 'frb' for p in lay.get('planets', [])), 'sim37: lag 폴백(sim22)에는 강화판 D가 없음'
        assert not any(p.get('strong') and p.get('ab') in ('blue', 'giant', 'tgf') for p in lay.get('planets', [])), 'sim38: lag 폴백(sim22)에는 강화판 E가 없음'
        assert not any(('alt' in w) or w.get('exit') for w in lay.get('worm', [])), 'sim40: lag 폴백(sim22)에는 불안정 웜홀이 없음'
        assert not lay.get('fin'), 'sim24: lag + 피날레는 sim22 폴백이 옛 피날레 규칙이라 막음'
        assert not lay.get('turret'), 'sim29: lag 폴백(sim22)에는 포대가 없음'
        assert not lay.get('rescue'), 'sim30: lag 폴백(sim22)에는 구조 캡슐이 없음'
        return sim22.run(lay, A, B, L=L, A2=A2, B2=B2, grav=grav, maxf=maxf, trace=trace, lag=lag, worm_on=worm_on,
                         pulsar_on_flag=pulsar_on_flag, refl_on=refl_on, charger_on=charger_on, ability_on=ability_on,
                         ship_items=ship_items, A3=A3, B3=B3, rail_on=rail_on, geo_on=geo_on, wind_on=wind_on,
                         frb_once=frb_once, jet_on=jet_on, shift=shift)
    if threads: numba.set_num_threads(int(threads))
    A = np.atleast_1d(np.asarray(A)); n = len(A)
    Af = _vec(A, n); Bf = _vec(B, n)
    A2f = _vec(A2, n) if A2 is not None else np.zeros(n); B2f = _vec(B2, n) if A2 is not None else np.zeros(n)
    hasA3 = A3 is not None
    A3f = _vec(A3, n) if hasA3 else np.zeros(n); B3f = _vec(B3, n) if hasA3 else np.zeros(n)
    SH = np.zeros(n, np.int64) if shift is None else np.ascontiguousarray(np.broadcast_to(np.asarray(shift, int), (n,)).astype(np.int64))
    maxf = int(maxf); L = int(L); nf = max(maxf, 1)
    ship_items = set(ship_items) | set(lay.get('ship_items', ()))
    if lay.get('fin') and lay['fin'].get('boosters'):
        lay = dict(lay, planets=list(lay.get('planets', [])) + list(lay['fin']['boosters']))
    planets = lay.get('planets', [])
    vmax = float(lay.get('vmax', 410.0)); goal = lay.get('G'); star = lay.get('star')
    BB = []
    for p in planets:
        b, r, s, md = PLANET[p['cls']]; BB.append((p['p'][0], p['p'][1], b, r, s, md, 2, MULT[p.get('item')], b*HB + HULL_R))
    bh_item = lay.get('bh_item', [])
    for i, h in enumerate(lay.get('bh', [])):
        b, r, s, md = BH; BB.append((h[0], h[1], b, r, s, md, 5, MULT[bh_item[i] if i < len(bh_item) else None], b*HB + HULL_R))
    SM = lay.get('smbh', [])
    for h in SM:  # T141a 초대질량(무효면 블랙홀 수치)
        b, r, s, md = SMBH if _act(dict(h, strong=True), ability_on) else BH
        BB.append((h['p'][0], h['p'][1], b, r, s, md, 5, MULT[h.get('item')], b*HB + HULL_R))
    DK = [h for h in SM if _act(dict(h, strong=True), ability_on)]
    DKf = _arr([(h['p'][0], h['p'][1], DISK_RADIUS) for h in DK], 3)
    DKg = np.array([[math.radians(h.get('phase', 0.0)) + 2*math.pi*f/DISK_PERIOD for f in range(nf)] for h in DK], np.float64).reshape(len(DK), nf)
    TS = lay.get('tess')  # T126b: 주황 블랙홀 = BH 중력(종류 12, 몸체 검사 없음)
    tsi0 = len(BB)  # T161d 첫 주황 블랙홀 줄
    if TS:
        assert not TS.get('pull') or CO, 'sim44(T161d): 끌리는 문은 붕괴 블랙홀이 있어야 함'
        for h in TS.get('hole', []):
            b, r, s, md = BH; BB.append((h[0], h[1], b, r, s, md, 12, MULT[TS.get('hole_item')], b*HB + HULL_R))
        star = None  # 별은 본 맵 2만(엔진 collect_star)
        if not TS.get('goal_on', True): goal = None  # INBOX 2026-12-17 14:40: 엔진도 본 맵 1 Goal 판정(기본 켬, goal_on=False = 옛 셈)
    for m_ in lay.get('moons', []):  # T128a 공전 달
        b, r, s_, md = MOON[m_['cls']]; BB.append((m_['c'][0], m_['c'][1], b, r, s_, md, 3, 1.0, b*HB + HULL_R))
    SU = lay.get('sun', [])
    assert not any(s_.get('hyper') for s_ in SU) or (CO and all(s_.get('strong') for s_ in SU if s_.get('hyper'))), 'sim44: 조석 거성은 strong + 붕괴 블랙홀'
    SUbb = []
    for s_ in SU:
        SUbb.append(len(BB))
        b, r, s, md = SUN
        if s_.get('strong'):  # T136b 청색 거성(무효면 태양 세기·영향권, 몸체 112)
            b = GIANT[0]
            if _act(s_, ability_on): r, s, md = GIANT[1], GIANT[2], GIANT[3]
        BB.append((s_['p'][0], s_['p'][1], b, r, s, md, 10, MULT[s_.get('item')], b*HB + HULL_R))
    SUf = _arr([(s_['p'][0], s_['p'][1], 1.0 if (s_.get('hyper') and _act(s_, ability_on)) else 0.0, SUbb[i_],
                 1.0 if (CO and s_.get('strong')) else 0.0) for i_, s_ in enumerate(SU)], 5)
    crad = np.array([[(corona_r35(s_, f, _act(s_, ability_on)) if s_.get('strong') else corona_r(s_, f)) for f in range(nf)] for s_ in SU],
                    np.float64).reshape(len(SU), nf)
    ST = lay.get('storm', [])
    stp = np.array([[storm_xy(s_, f) for f in range(nf)] for s_ in ST], np.float64).reshape(len(ST), nf, 2)
    ST_r = np.array([(s_['r']*HURR_SCALE if _act(s_, ability_on) else s_['r'])*HB + HULL_R for s_ in ST], np.float64)
    HUf = _arr([(j, s_['r']*HURR_RING, (1.0 if s_.get('spin', -1) > 0 else -1.0)*HURR_MULT, 0.0) for j, s_ in enumerate(ST) if _act(s_, ability_on)], 4)
    W = lay.get('worm', []) if worm_on else []
    Wf = _arr([_wrow(w, W, ability_on) for w in W], 25)
    PU = lay.get('pulsar', [])
    PUf = _arr([(pu['p'][0], pu['p'][1], MULT[pu.get('item')]) for pu in PU], 3)
    pon = np.array([[bool(pulsar_on35(pu, f, _act(pu, ability_on)) if pu.get('strong') else pulsar_on(pu, f)) for f in range(nf)] for pu in PU],
                   np.bool_).reshape(len(PU), nf)
    RF = lay.get('refl', []) if refl_on else []
    rows = []
    for r in RF:
        bst = bool(r.get('boost') or r.get('hyper')) and r.get('item') != 'ability_off' and ability_on  # T136a: 무효면 원본 반사판
        hy = bst and bool(r.get('hyper'))  # T161b 초가속: × REF_HYPER, 길이 × REF_HYPER_LEN(무효면 원본)
        ln = r['len']*(REF_HYPER_LEN if hy else 1.0)
        ux = np.cos(r['ang'])*ln/2; uy = np.sin(r['ang'])*ln/2
        rows.append((r['p'][0]-ux, r['p'][1]-uy, r['p'][0]+ux, r['p'][1]+uy, (REF_HYPER if hy else REF_BOOST) if bst else REF_DAMP, 1.0 if bst else 0.0,
                     ln/2, 1.0 if r.get('hyper') else 0.0))
    RFf = _arr(rows, 8)
    CH = lay.get('charger', []) if (charger_on and not TS) else []  # INBOX 2026-12-23 23:55: 테서랙트 칸 본 맵 1·방 정거장 = 윤곽만, 급유 없음(본 맵 2는 tess 없이 돌림)
    CHf = _arr([(c[0], c[1]) for c in CH], 2)
    RL = [rail_poly(r['pts']) for r in lay.get('rail', [])] if rail_on else []
    roff = np.zeros(len(RL)+1, np.int64); pts = []; cums = []; info = []
    for j, (poly, cum) in enumerate(RL):
        roff[j+1] = roff[j] + len(poly); pts.append(poly); cums.append(cum)
        ed = poly[-1] - poly[-2]; ed = ed / np.hypot(*ed)
        d0 = (poly[1] - poly[0]) / np.hypot(*(poly[1] - poly[0]))
        info.append((poly[-1][0], poly[-1][1], ed[0], ed[1], d0[0], d0[1], np.arctan2(d0[1], d0[0])))
    rpts = np.concatenate(pts).astype(np.float64) if pts else np.zeros((0, 2))
    rcum = np.concatenate(cums).astype(np.float64) if cums else np.zeros(0)
    rinfo = _arr(info, 7)
    wb = np.asarray(lay.get('wb', (0, 0, 1152, 648)), np.float64); mg = float(lay.get('margin', 160))
    fuel0 = float(lay['fuel']) * (FUEL_BOOST if 'fuel_boost' in ship_items else 1.0)
    rot0 = float(np.arctan2(lay['v0'][1], lay['v0'][0]))
    def _st(p):  # T136a: 강화가 걸렸나(강화판 + 무효 아님 + ability_on)
        return bool(p.get('strong')) and p.get('ab') in ('ice', 'fire') and p.get('item') != 'ability_off' and ability_on
    def _fx(p):  # T145b 강화판 F 칸(원본 = 0·1·0·0·0)
        if not (_act(p, ability_on) and p['ab'] in ('sprite', 'magnetar') or (_act(p, ability_on) and p['ab'] not in tcode)):
            return (0.0, 1.0, 0.0, 0.0, 0.0)
        if p['ab'] == 'sprite':
            return (GIANT_SPRITE_HALF, BLACK_SPRITE_HEAT if p.get('hyper') else GIANT_SPRITE_HEAT, 0.0, 0.0, 0.0)
        if p['ab'] == 'magnetar':
            return (0.0, 1.0, 0.0, 0.0, 0.0)
        a_ = np.radians(p.get('tail', 0.0))
        return (0.0, 1.0, 1.0, np.cos(a_), np.sin(a_))
    tcode = {'ice': AB_ICE, 'fire': AB_FIRE, 'wind': AB_SKIP, 'frb': AB_SKIP, 'blue': AB_SKIP, 'giant': AB_SKIP, 'tgf': AB_SKIP,
             'magnetar': AB_MGR, 'sprite': AB_SPRITE}
    AB = [(p['p'][0], p['p'][1], PLANET[p['cls']][0], p['ab'], p.get('spin', 1), PLANET[p['cls']][1], np.radians(p.get('fan', 90)),
           STRONG_ZONE if _st(p) else 1.0, (LN2_DRAG if p['ab'] == 'ice' else LAVA_HEAT) if _st(p) else 1.0) + _fx(p) + (i_, (SPRITE_FUEL*BLACK_SPRITE_FUEL)*DT if (p['ab'] == 'sprite' and p.get('hyper') and _act(p, ability_on)) else 0.0) for i_, p in enumerate(planets)
          if p.get('ab') and (p.get('item') != 'ability_off' or (p.get('strong') and p.get('ab') not in ('wind', 'frb', 'blue', 'giant', 'tgf')))] if ability_on else []
    ABf = _arr([(tcode.get(ab, AB_MAG), px, py, b, spin, gr, fan, zm, sm) + tuple(fx) for (px, py, b, ab, spin, gr, fan, zm, sm, *fx) in AB], 16)  # T161g 15 = 검은 요정 급유
    GEO = [g for g in lay.get('geo', []) if (g.get('item') != 'ability_off' or g.get('strong'))] if (ability_on and geo_on) else []
    def _half(g):  # T141b 캐링턴: 반주기 ÷ CARRINGTON_DIV(엔진 GeoStorm.half_frames)
        h_ = int(round(g.get('flip', 3.0)*60))
        return max(1, int(round(h_ / CARRINGTON_DIV)) if _act(g, ability_on) else h_)
    GEOf = _arr([(g['p'][0], g['p'][1], g['r'], _half(g), int(round(g.get('phase', 0.0)*60)),
                  CARRINGTON_TURN if _act(g, ability_on) else 1.0, 0.0, 0.0, 0.0) for g in GEO], 9)
    WB = [w for w in lay.get('wind', []) if (w.get('item') != 'ability_off' or (w.get('strong') and not w.get('hyper')))] if (ability_on and wind_on) else []
    rows = []
    for w in WB:  # T136b 태양풍: acc × SOLAR_WIND, 무효면 원본 acc로 남김 · T161f 강착류 띠: × ACCRETION_WIND + 호(무효 = 뺌)
        a_ = np.radians(w.get('ang', 0.0)); hy_ = bool(w.get('hyper')); bd_ = 0.0
        if hy_ and CO:
            ly_ = -(CO['p'][0]-w['p'][0])*np.sin(a_) + (CO['p'][1]-w['p'][1])*np.cos(a_)
            bd_ = (1.0 if ly_ >= 0 else -1.0)*float(w.get('bend', ACCRETION_BEND))
        rows.append((w['p'][0], w['p'][1], np.cos(a_), np.sin(a_),
                     w.get('acc', WIND_ACCEL)*(ACCRETION_WIND if hy_ else (SOLAR_WIND if _act(w, ability_on) else 1.0)),
                     w['size'][0]/2, w['size'][1]/2, bd_, 1.0 if hy_ else 0.0))
    WBf = _arr(rows, 9)
    VENf = _arr([(p['p'][0], p['p'][1], PLANET[p['cls']][0], PLANET[p['cls']][1], p.get('spin', 1)) for p in planets
                 if p.get('ab') == 'wind' and p.get('item') != 'ability_off'] if (ability_on and wind_on) else [], 5)
    FRBf = _arr([(p['p'][0], p['p'][1], PLANET[p['cls']][0], PLANET[p['cls']][1], int(round(p.get('phase', 0.0)*60)),
                  FRB_REPEAT if _act(p, ability_on) else 1) for p in planets
                 if p.get('ab') == 'frb' and (p.get('item') != 'ability_off' or p.get('strong'))] if (ability_on and wind_on) else [], 6)
    jc = {'blue': J_BLUE, 'giant': J_GIANT, 'tgf': J_TGF}
    def _jx(p):  # T145a 강화판 E 칸(원본 = 모듈 상수 그대로)
        st = _act(p, ability_on)
        if p['ab'] == 'blue':
            return ((BLUE_STRONG_HALF_W, BLUE_STRONG_REACH, BLUE_STRONG_ACCEL) if st else (JET_HALF_W, BLUE_REACH, BLUE_ACCEL)) + (TGF_MARGIN, TGF_LOCK)
        if p['ab'] == 'giant':
            return ((SUPER_JET_HALF_W, SUPER_JET_REACH) if st else (JET_HALF_W, 1.0)) + (BLUE_ACCEL, TGF_MARGIN, TGF_LOCK)
        return (JET_HALF_W, BLUE_REACH, BLUE_ACCEL) + ((TGF_STRONG_MARGIN, TGF_STRONG_LOCK) if st else (TGF_MARGIN, TGF_LOCK))
    JETf = _arr([(jc[p['ab']], p['p'][0], p['p'][1], PLANET[p['cls']][0], PLANET[p['cls']][1], np.cos(np.radians(p.get('dir', 0.0))),
                  np.sin(np.radians(p.get('dir', 0.0))), int(round(p.get('phase', 0.0)*60))) + _jx(p) for p in planets
                 if p.get('ab') in ('blue', 'giant', 'tgf') and (p.get('item') != 'ability_off' or p.get('strong'))] if (ability_on and jet_on) else [], 13)
    MGRf = _arr([(p['p'][0], p['p'][1], PLANET[p['cls']][0], PLANET[p['cls']][1], int(round(p.get('phase', 0.0)*60)),
                  1.0 if _act(p, ability_on) else 0.0, i_,
                  FLARE_HYPER_EVERY if p.get('hyper') else FLARE_EVERY, FLARE_HYPER_STEP if p.get('hyper') else FLARE_STEP) for i_, p in enumerate(planets)
                 if p.get('ab') == 'magnetar' and (p.get('item') != 'ability_off' or p.get('strong'))] if ability_on else [], 9)
    CL = [c for c in lay.get('clouds', []) if (c.get('item') != 'ability_off' or c.get('strong'))] if ability_on else []
    CLf = _arr([(c['p'][0], c['p'][1], c['r']*(NEBULA_SCALE if _act(c, ability_on) else 1.0)) for c in CL], 3)
    CLP = np.zeros((len(CL), nf, 2))
    for i, c in enumerate(CL):  # T141a 암흑 성운 왕복(엔진 DarkNebula.travel_k)
        CLP[i, :, 0] = c['p'][0]; CLP[i, :, 1] = c['p'][1]
        tv = c.get('travel', (0.0, 0.0)); Lt = math.hypot(tv[0], tv[1])
        if _act(c, ability_on) and Lt > 1e-6:
            for f in range(nf):
                s_ = ((f*DT + c.get('phase', 0.0))*NEBULA_SPEED) % (2.0*Lt)
                k_ = (s_ if s_ <= Lt else 2.0*Lt - s_) / Lt
                CLP[i, f, 0] = c['p'][0] + tv[0]*k_; CLP[i, f, 1] = c['p'][1] + tv[1]*k_
    has_fire = bool(any(p.get('ab') in ('fire', 'sprite') and (p.get('item') != 'ability_off' or p.get('strong')) for p in planets) and ability_on)
    CM = lay.get('comet', [])
    AS = lay.get('ast', []) + CM  # T141a 혜성 몸통 = 소행성 줄
    CMa = [c for c in CM if _act(dict(c, strong=True), ability_on)]
    CTP = np.zeros((len(CMa), nf, 6))
    for i, c in enumerate(CMa):  # 꼬리 = 중심 + 진행 반대 방향(엔진 Comet.tail_dir)
        if c.get('hyper'):  # T161e 빨려 드는 혜성
            for f in range(nf):
                cx_, cy_, dx_, dy_, rr_ = comet_hyper(c, lay['collapse']['p'], f)
                CTP[i, f] = (cx_, cy_, dx_, dy_, rr_, COMET_TAIL_LEN*COMET_HYPER_TAIL)
            continue
        for f in range(nf):
            cx_, cy_ = ast_xy(c, f)
            if 'orbit' in c:
                _, _, _, w_, ph_ = c['orbit']; a_ = ph_ + w_*f*DT; sg = 1.0 if w_ > 0 else (-1.0 if w_ < 0 else 0.0)
                vx_, vy_ = -math.sin(a_)*sg, math.cos(a_)*sg
            else:
                vx_, vy_ = c['v']
            vl = math.hypot(vx_, vy_)
            dx_, dy_ = (-vx_/vl, -vy_/vl) if vl > 1e-6 else (-1.0, 0.0)
            CTP[i, f] = (cx_, cy_, dx_, dy_, 1e18, COMET_TAIL_LEN)
    assert not any(c.get('hyper') for c in CM) or lay.get('collapse'), 'sim44: 빨려 드는 혜성은 붕괴 블랙홀이 있어야 함'
    def _axy(a, f):
        if a.get('hyper'):
            h_ = comet_hyper(a, lay['collapse']['p'], f); return (h_[0], h_[1], h_[4])
        x_, y_ = ast_xy(a, f); return (x_, y_, 1e18)
    astp = np.array([[_axy(a, f) for f in range(nf)] for a in AS], np.float64).reshape(len(AS), nf, 3)
    FIN = lay.get('fin')
    FINf = np.array([FIN['p'][0], FIN['p'][1], FIN['r'], 0.0, 0.0, FIN.get('vmax', 900.0), FIN.get('maxf', 600)], np.float64) \
        if FIN else np.zeros(7)
    TU = lay.get('turret', [])
    rows = []
    for t_ in TU:
        kd = {'laser': 0.0, 'shell': 1.0, 'freeze': 2.0, 'tanker': 3.0, 'gun': 4.0, 'deploy': 5.0}[t_['kind']]
        a_ = np.radians(t_.get('aim', 0.0)); per = int(t_.get('period', TANKER_PERIOD if kd == 3.0 else 240))
        spd = CAP_SPEED if kd == 3.0 else SHELL_SPEED; hr = CAP_HIT if kd == 3.0 else SHELL_HIT
        if kd != 0.0: assert t_['reach'] - TU_BODY < spd*(per - SHELL_WARN)/60, 'sim29: 탄은 다음 탄 전에 사라져야 함'
        assert not t_.get('strong') or kd != 3.0, 'sim42: 급유선은 강화판 없음'
        assert not (kd == 2.0 and t_.get('strong')) or per >= CRYO_F, 'sim41: 극저온탄 period >= CRYO_F'
        act = 1.0 if (kd == 3.0 or ((t_.get('item') != 'ability_off' or t_.get('strong')) and ability_on)) else 0.0
        st_ = 1.0 if _act(t_, ability_on) else 0.0
        h_ = 0
        while TU_BODY + spd*h_*(1.0/60.0) <= float(t_['reach']): h_ += 1
        h_ += SHELL_WARN
        assert not (kd == 1.0 and t_.get('strong')) or per >= h_ + BURST_F, 'sim42: 확산 봉인탄은 다음 주기 전에 터짐이 끝나야 함'
        rows.append((t_['p'][0], t_['p'][1], np.cos(a_), np.sin(a_), float(t_['reach']), int(round(t_.get('phase', 0.0)*60)) % per, per, kd, act, spd, hr, st_, h_))
    TUf = _arr(rows, 13)
    # T118a 중력건: 몸체별 프레임 배율(목표 = planets 인덱스 = BB 행), 꺼진(ability_off) 건은 효과 없음
    GM = np.ones((len(BB), nf), np.float64); has_gun = False
    for t_, r_ in zip(TU, rows):
        if t_['kind'] != 'gun' or r_[8] != 1.0: continue
        per = int(r_[6]); assert per >= GUN_F, 'sim30: 중력건 period >= GUN_F'
        a = 0
        while TU_BODY + SHELL_SPEED*a*(1.0/60.0) <= float(t_['reach']): a += 1
        h = SHELL_WARN + a; mul = GUN_UP if t_.get('up', True) else GUN_DOWN
        if t_.get('strong'): mul = GUN_REV if r_[11] == 1.0 else GUN_DOWN  # T151a 역중력건
        for f in range(nf):
            if ((f + int(r_[5])) % per - h) % per < GUN_F: GM[t_['target'], f] *= mul
        has_gun = True
    # T118b 기믹 설치탄: 켜짐 마스크 → 바람 띠·자기장(지자기 줄)·폭풍 줄을 더한다(기존 줄은 늘 켬)
    WBon = np.ones((len(WBf), nf), np.int8); GEOon = np.ones((len(GEOf), nf), np.int8); STdep = np.zeros(len(ST), np.bool_)
    dW = []; dG = []; dS = []; dH = []
    for t_, r_ in zip(TU, rows):
        if t_['kind'] != 'deploy': continue
        per = int(r_[6]); assert per >= DEPLOY_F, 'sim31: 설치탄 period >= DEPLOY_F'
        a = 0
        while TU_BODY + SHELL_SPEED*a*(1.0/60.0) <= float(t_['reach']): a += 1
        h = SHELL_WARN + a
        on = np.array([2 if (r_[8] == 1.0 and ((f + int(r_[5])) % per - h) % per < DEPLOY_F) else 0 for f in range(nf)], np.int8)
        cx_ = t_['p'][0] + r_[2]*float(t_['reach']); cy_ = t_['p'][1] + r_[3]*float(t_['reach']); d_ = t_['dep']; sg_ = r_[11] == 1.0  # T151b 강화 설치탄
        if d_['kind'] == 'wind':
            a2 = np.radians(d_.get('ang', 0.0))
            dW.append(((cx_, cy_, np.cos(a2), np.sin(a2), d_.get('acc', WIND_ACCEL)*(SOLAR_WIND if sg_ else 1.0), d_['size'][0]/2, d_['size'][1]/2, 0.0, 0.0), on))
        elif d_['kind'] == 'mag':
            hh = 10**8; dG.append(((cx_, cy_, float(d_['r']), hh, 0 if d_.get('spin', 1) > 0 else hh, MAGTAIL_TURN if sg_ else 1.0,
                                      1.0 if sg_ else 0.0, np.cos(np.radians(d_.get('tail', 0.0))), np.sin(np.radians(d_.get('tail', 0.0)))), on))
        else:
            if sg_: dH.append((len(ST) + len(dS), d_['r']*HURR_RING, (1.0 if d_.get('spin', -1) > 0 else -1.0)*HURR_MULT, 1.0))
            dS.append(((cx_, cy_), float(d_['r'])*(HURR_SCALE if sg_ else 1.0)*HB + HULL_R, on))
    if dW:
        WBf = np.vstack([WBf.reshape(-1, 9)] + [np.array([w], np.float64) for w, _ in dW]); WBon = np.vstack([WBon] + [o[None] for _, o in dW])
    if dG:
        GEOf = np.vstack([GEOf.reshape(-1, 9)] + [np.array([g_], np.float64) for g_, _ in dG]); GEOon = np.vstack([GEOon] + [o[None] for _, o in dG])
    if dH: HUf = np.vstack([HUf.reshape(-1, 4), np.array(dH, np.float64)])
    if dS:
        far = np.full((nf, 2), 1e9)
        sp_ = [np.where(o[:, None] > 0, np.array(c_, np.float64)[None, :], far) for c_, _, o in dS]
        stp = np.concatenate([stp.reshape(-1, nf, 2)] + [q[None] for q in sp_]); ST_r = np.concatenate([ST_r, [r2 for _, r2, _ in dS]])
        STdep = np.concatenate([STdep, np.ones(len(dS), np.bool_)])
    RS = [] if TS else lay.get('rescue', [])  # INBOX 2026-12-23 23:55: 테서랙트 칸 본 맵 1·방 구조 캡슐 = 윤곽만, 잡을 수 없음(본 맵 2 frame 0부터 표류)
    rcp = np.zeros((len(RS), nf, 2)); ralive = np.zeros((len(RS), nf), np.bool_)
    for i, r in enumerate(RS):
        a_ = np.radians(r.get('ang', 90.0)); sp = float(r.get('speed', RESCUE_SPEED))
        for f in range(nf):
            d = sp*f*(1.0/60.0)
            ralive[i, f] = d < float(r['len']); rcp[i, f, 0] = r['p'][0] + np.cos(a_)*d; rcp[i, f, 1] = r['p'][1] + np.sin(a_)*d
    has_goal = goal is not None
    TCf = _arr([tuple(h) for h in TS.get('hole', [])], 2) if TS else np.zeros((0, 2))
    TPf = _arr([tuple(p_) for p_ in TS.get('points', [])], 2) if (TS and TS.get('room')) else np.zeros((0, 2))
    TROOM = np.zeros(12)
    if TS:
        rm = TS.get('room') or {}
        rp = rm.get('p', (0, 0)); rsz = rm.get('size', (1152, 648)); ren = rm.get('entry', (120, 324)); rv = rm.get('vel', (160, 0))
        TROOM = np.array([rp[0], rp[1], rsz[0], rsz[1], ren[0], ren[1], rv[0], rv[1], BH[0]*HB, TESS_POINT_R + REACH, 1.0 if TS.get('pull') else 0.0, float(tsi0)], np.float64)
    core_f = np.zeros(n, int) - 1; pt = np.zeros(n, int) - 1; pt_f = np.zeros(n, int) - 1
    goal_a = np.asarray(goal if goal is not None else (0, 0), np.float64); goal_r = float(lay.get('GR', 26+REACH))
    star_a = np.asarray(star if star is not None else (0, 0), np.float64)
    codes = [8] + [10]*len(SU) + [int(b_[6]) for b_ in BB if b_[6] not in (10, 12)] + [11]*int((JETf[:, 0] == J_GIANT).sum()) + sum(([14, 20] if m_[5] == 1.0 else [14] for m_ in MGRf), []) \
        + sum(([6, 15] if t_[7] == 0.0 else ([] if t_[7] == 3.0 else [6]) for t_ in rows), []) + [18]*len(CMa) + [19]*len(DK) + [7]*len(PU) + [6]*len(AS) + [9]*len(ST_r) + ([1] if has_goal else []) + [4]
    chk_code = np.array(codes, np.int64); chk_sh = np.array([c in SHIELD_CODES for c in codes], np.bool_)
    g = globals()  # T106: 스크립트가 sim23.SGR_STEP 등을 바꾸면(sim22와 같이) 다음 호출에 반영
    g.update(ICE_K=1 - g['ICE_DRAG']*DT, R_FIRE=g['HEAT_RATE']*DT, R_SPR=g['HEAT_RATE']*g['SPRITE_HEAT']*DT, R_COOL=-g['HEAT_COOL']*DT,
             SPR_FUEL=g['SPRITE_FUEL']*DT)
    K = np.array([g[k] for k in KF], np.float64); KI = np.array([g[k] for k in KN], np.int64)
    I = lambda: np.zeros(n, int)
    COLf = np.zeros(14)
    if CO:
        c_ = dict(COLLAPSE, **CO); lf = round(c_['limit']*60); fu = round((c_['fin_u'] if c_.get('fin_u', 0) > 0 else c_['limit']*0.9)*60)
        COLf = np.array([CO['p'][0], CO['p'][1], c_['body0'], c_['body1'], c_['r0'], c_['r1'], lf, fu, c_['kmax'], c_['s0'], c_['s1'], 40.0, round(c_.get('age0', 0.0)*60), float(c_.get('rate', 1.0))], np.float64)
    sw_f = I() - 1
    BBP = _bbp(BB, lay.get('moons', []), nf)
    if TS and TS.get('pull'):  # T161d 끌리는 문(엔진 OrangeHole.pull_update): s = min(f/pull_f, 1)²
        pf = max(round(TS['pull']*60), 1); s_ = np.minimum(np.arange(nf)/pf, 1.0)**2
        for j_, h in enumerate(TS.get('hole', [])):
            BBP[tsi0+j_, :, 0] = h[0] + (CO['p'][0]-h[0])*s_; BBP[tsi0+j_, :, 1] = h[1] + (CO['p'][1]-h[1])*s_
    res, fr, warped, bounces, frost_f, mag_f, cloud_f, sprite_f, geo_f, wind_f, frb_n, jet_f, lock_f, mgr_f, steam_f, seal_n, frz_n, frz_f, cap_n, gun_f, done = (I() for _ in range(21))
    tow_f = I() - 1; resc = np.zeros(n, bool)
    charge_f, bounce_f, shield_f, board_f, exit_f, frb_f, fin_f, fin_age = (I() - 1 for _ in range(8))
    fuel = np.zeros(n); peak = np.zeros(n); heat = np.zeros(n); peak_heat = np.zeros(n); got = np.zeros(n, bool)
    start = max(L, 0); T = max(maxf - start, 0) if trace else 0
    tr = np.zeros((T, 5, n if trace else 0))
    if n:
        _kern(Af, Bf, A2f, B2f, A3f, B3f, hasA3, SH, L, maxf, bool(trace),
              np.asarray(lay['ship'], np.float64), np.asarray(lay['v0'], np.float64), rot0, fuel0, vmax, wb, mg,
              _arr([b_[:9] for b_ in BB], 9), BBP, PUf, pon, WBf, VENf, JETf, FRBf, MGRf, ABf, GEOf, CLf, RFf, CHf, Wf, SUf, crad, astp, ST_r, stp,
              rpts, roff, rcum, rinfo, star_a, star is not None, goal_a, goal_r, has_goal, FINf, bool(FIN), TUf,
              GM, has_gun, rcp, ralive, bool(ally), WBon, GEOon, STdep,
              has_fire, 'shield' in ship_items, bool(frb_once), bool(grav), bool(pulsar_on_flag), chk_code, chk_sh, K, KI,
              res, fr, fuel, got, peak, warped, bounces, charge_f, bounce_f, heat, peak_heat, frost_f, mag_f, cloud_f,
              shield_f, sprite_f, board_f, exit_f, geo_f, wind_f, frb_n, frb_f, jet_f, lock_f, mgr_f, steam_f, fin_f, fin_age, seal_n, frz_n, frz_f, cap_n, tow_f, resc, gun_f, done, tr,
              bool(TS), bool(TS and TS.get('room')), TCf, TPf, TROOM, core_f, pt, pt_f, CLP, CTP, DKf, DKg, HUf, COLf, bool(CO), sw_f)
    trl = []
    if trace and n and start < maxf:
        fend = maxf - 1 if (res == 0).any() else int(done.max())
        trl = [tuple(tr[t, k].copy() for k in range(5)) for t in range(fend - start + 1)]
    return dict(res=res, fr=fr, used=1-fuel/fuel0, fuel=fuel, got=got, peak=peak, tr=trl, warped=warped,
                bounces=bounces, charge_f=charge_f, bounce_f=bounce_f, heat=heat, peak_heat=peak_heat, frost_f=frost_f,
                mag_f=mag_f, cloud_f=cloud_f, shield_f=shield_f, sprite_f=sprite_f, board_f=board_f, exit_f=exit_f, geo_f=geo_f,
                wind_f=wind_f, frb_n=frb_n, frb_f=frb_f, jet_f=jet_f, lock_f=lock_f, mgr_f=mgr_f, steam_f=steam_f, fin_f=fin_f, fin_age=fin_age, seal_n=seal_n, frz_n=frz_n, frz_f=frz_f, cap_n=cap_n, tow_f=tow_f, resc=resc, gun_f=gun_f, core_f=core_f, pt=pt, pt_f=pt_f, sw_f=sw_f)

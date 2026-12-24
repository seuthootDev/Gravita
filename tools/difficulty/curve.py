"""난이도 곡선 그림: docs/stages/difficulty-1-60.md(1~60) + difficulty.md(61~) 표 → docs/stages/difficulty-curve.svg (+ PNG, cairosvg 있으면).
사용: python tools/difficulty/curve.py   (저장소 루트에서). 표에 행을 더하면 x축이 늘어난다.
칸 읽기: 출발 창 L·시작 창 A = 셀의 첫 정수(첫 값이 a~b면 폭, A1·A2 이름은 건너뜀, 없으면 없음), 연료 = '기본/별', 판단 = 정수, 기믹 = '수:' 앞 정수,
지름길에 '방치 WIN'이 있으면 ◆, 맵 칸에 🎆 = 피날레, 맵이 1152×648보다 크면 큰 맵, 연료 칸에 ¹·² = 급유 스테이지."""
import re
rows=[l for f in ('docs/stages/difficulty-1-60.md','docs/stages/difficulty.md') for l in open(f,encoding='utf-8') if re.match(r'^\| \d+ \|',l)]
def num(c):
    # T117: 'A1 6~10 · A2 = …'처럼 판단 이름(A1·A2·N1)이 앞에 오면 건너뛰고, 첫 값이 'a~b'면 폭 b-a+1로 읽는다.
    if c.strip().startswith('없음'): return None
    c=re.sub(r'본 맵 \d(?:·\d)?','',c)  # T129: 81~ 층 이름('본 맵 1·2')의 숫자를 창 값으로 읽지 않는다
    c=re.sub(r'밀기 (?:\d|하나)','',c)  # T148: '밀기 1 a 46'의 1은 밀기 번호
    e=re.search(r'엔진 A0 ≥?\s*(\d+)',c)
    if e and re.match(r'\s*[Aa] \d+(?!\s*~|\d)',c): return int(e.group(1))  # T148: 'a 46' 한 점은 폭이 아니라 자리 → 엔진이 잰 띠(≥17f는 17)
    c=re.sub(r'\b[AN]\d','',c)
    m=re.search(r'(\d+)(?:\s*~\s*(\d+))?',c)
    if not m: return None
    return int(m.group(2))-int(m.group(1))+1 if m.group(2) else int(m.group(1))
D={};F={};FIN=set();BIG=set();REFUEL=set()
for l in rows:
    c=[x.strip() for x in l.strip().strip('|').split('|')]
    if not c[5].isdigit(): continue  # T156b: 아직 안 만든 칸 자리 행(141 '없음 — 아직 안 만듦')은 곡선에서 뺌
    n=int(c[0]); fb,_,fs=c[4].partition('/')
    D[n]=(num(c[1]),num(c[2]),None,int(c[5]),int(re.match(r'\d+',c[9]).group()),None,None,None,not c[7].startswith('없음') and '방치 WIN' in re.sub(r'방치 WIN(\([^)]*\))?(이라 \S+| 아\S*)','',c[7]))  # T133: 96·97·100 '방치 WIN…이라 뺌/아님'은 ◆ 아님 · T138: '없음 —'으로 시작하는 칸·'이라 버림'·'아니나'도 ◆ 아님(101·107·109)
    F[n]={'B':int(re.match(r'\d+',fb).group())}
    if re.match(r'\d+',fs): F[n]['S']=int(re.match(r'\d+',fs).group())
    if '¹' in c[4] or '²' in c[4]: REFUEL.add(n)
    if '🎆' in c[8]: FIN.add(n)
    w,h=[int(v) for v in re.findall(r'\d+',c[8])[:2]]
    if w>1152 or h>648: BIG.add(n)
NS=max(D)  # T156b: 빈 칸(141)이 있어도 x축은 끝 번호까지
X0,DX=70,15; Wd=X0+NS*DX+30
def x(n): return X0+(n-0.5)*DX
o=[]; a=o.append
H=650
a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd}" height="{H}" viewBox="0 0 {Wd} {H}" font-family="Malgun Gothic, Apple SD Gothic Neo, Noto Sans CJK KR, sans-serif" font-size="11">')
a(f'<rect width="{Wd}" height="{H}" fill="#ffffff"/>')
a(f'<text x="{X0}" y="20" font-size="15" font-weight="bold" fill="#222">Gravita 난이도 곡선 — Stage 1~{NS} (T104, docs/stages/difficulty.md)</text>')
GMAX=8 if max(D[n][4] for n in D)>5 else 5  # T133: 91~ 기믹 6~7이 0~5 축을 넘었다
panels=[(40,170,'기믹 수(막대) · 판단 수(선)',GMAX),(230,170,'출발 창 L(●) / 추진 시작 창 A(○) 폭, 프레임 (300 넘으면 위 끝)',300),(420,150,'연료 사용률 % — 기본(선) · 별(점) · 급유 스테이지(□)',100)]
for (y,h,t,mx) in panels:
    for n in BIG: a(f'<rect x="{x(n)-DX/2:.1f}" y="{y}" width="{DX}" height="{h}" fill="#eef3fb"/>')
    a(f'<rect x="{X0}" y="{y}" width="{NS*DX}" height="{h}" fill="none" stroke="#888"/>')
    a(f'<text x="{X0+4}" y="{y-4}" fill="#333">{t}</text>')
    for k in range(5):
        v=mx*k/4; yy=y+h-h*k/4
        a(f'<line x1="{X0}" x2="{X0+NS*DX}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="#ddd"/>')
        a(f'<text x="{X0-6}" y="{yy+4:.1f}" text-anchor="end" fill="#666">{v:g}</text>')
    for b in range(10,NS,5):
        xx=X0+b*DX; a(f'<line x1="{xx}" x2="{xx}" y1="{y}" y2="{y+h}" stroke="#bbb" stroke-dasharray="3,3"/>')
# panel 1
y,h=40,170
for n in D:
    g=D[n][4]; bh=h*g/GMAX
    a(f'<rect x="{x(n)-5:.1f}" y="{y+h-bh:.1f}" width="10" height="{bh:.1f}" fill="#8fb3e6"/>')
pts=' '.join(f'{x(n):.1f},{y+h-h*D[n][3]/GMAX:.1f}' for n in sorted(D))
a(f'<polyline points="{pts}" fill="none" stroke="#d2691e" stroke-width="2"/>')
for n in D:
    if D[n][8]: a(f'<polygon points="{x(n):.1f},{y+6} {x(n)+5:.1f},{y+12} {x(n):.1f},{y+18} {x(n)-5:.1f},{y+12}" fill="#d62728"/>')
    if n in FIN: a(f'<polygon points="{x(n)-4:.1f},{y+22} {x(n)+4:.1f},{y+22} {x(n):.1f},{y+30}" fill="#9467bd"/>')
# panel 2
y,h=230,170
for n in D:
    L,A=D[n][0],D[n][1]
    for v,fill in ((L,'#1f77b4'),(A,'none')):
        if v:
            yy=y+h-h*min(v,300)/300
            a(f'<circle cx="{x(n):.1f}" cy="{yy:.1f}" r="4" fill="{fill}" stroke="#1f77b4" stroke-width="1.5"/>')
            if v>300: a(f'<text x="{x(n)-7:.1f}" y="{yy+16:.1f}" text-anchor="end" fill="#1f77b4">{v}→</text>')
    if not L and not A: a(f'<text x="{x(n):.1f}" y="{y+h-4}" text-anchor="middle" fill="#999">×</text>')
# panel 3
y,h=420,150
def fy(v): return y+h-h*max(0,min(v,100))/100
pts=' '.join(f'{x(n):.1f},{fy(F[n]["B"]):.1f}' for n in sorted(D))
a(f'<polyline points="{pts}" fill="none" stroke="#2ca02c" stroke-width="2"/>')
for n in sorted(D):
    s=F[n].get('S')
    if s is not None and (n>=9): a(f'<circle cx="{x(n):.1f}" cy="{fy(s):.1f}" r="3" fill="#ff7f0e"/>')
    if n in REFUEL: a(f'<rect x="{x(n)-4:.1f}" y="{fy(F[n]["B"])-4:.1f}" width="8" height="8" fill="none" stroke="#2ca02c"/>')
# x labels
for n in sorted(D):
    if n%5==0 or n==1: a(f'<text x="{x(n):.1f}" y="{y+h+16}" text-anchor="middle" fill="#333">{n}</text>')
units=[(1,10,'단원1'),(11,15,'2'),(16,20,'3'),(21,25,'4'),(26,30,'5 큰맵'),(31,35,'6'),(36,40,'7'),(41,45,'8'),(46,50,'9'),(51,55,'10'),(56,60,'11'),(61,65,'12'),(66,70,'13'),(71,75,'14'),(76,80,'15'),(81,85,'16'),(86,90,'17'),(91,95,'18'),(96,100,'19'),(101,105,'20'),(106,110,'21'),(111,115,'22'),(116,120,'23'),(121,125,'24'),(126,130,'25'),(131,135,'26'),(136,140,'27')]
for s,e,t in units: a(f'<text x="{(x(s)+x(e))/2:.1f}" y="{y+h+32}" text-anchor="middle" fill="#666">{t}</text>')
ly=H-12
a(f'<rect x="{X0}" y="{ly-9}" width="12" height="10" fill="#eef3fb" stroke="#bbb"/><text x="{X0+16}" y="{ly}" fill="#333">큰 맵</text>')
a(f'<polygon points="{X0+70},{ly-8} {X0+78},{ly-8} {X0+74},{ly}" fill="#9467bd"/><text x="{X0+84}" y="{ly}" fill="#333">피날레</text>')
a(f'<polygon points="{X0+140},{ly-10} {X0+145},{ly-4} {X0+140},{ly+2} {X0+135},{ly-4}" fill="#d62728"/><text x="{X0+150}" y="{ly}" fill="#333">아이템 지름길 = 방치 WIN</text>')
a(f'<text x="{X0+330}" y="{ly}" fill="#333">× = 출발·시작 창 없음(길이만 판단) · 점선 = 단원 경계 · 1~8은 별 해법 없음</text>')
a('</svg>')
open('docs/stages/difficulty-curve.svg','w',encoding='utf-8',newline='\n').write('\n'.join(o)+'\n')
try:
    import cairosvg; cairosvg.svg2png(url='docs/stages/difficulty-curve.svg', write_to='docs/stages/difficulty-curve.png')
except ImportError:
    print('cairosvg 없음 — PNG 생략')
print('stages', NS)

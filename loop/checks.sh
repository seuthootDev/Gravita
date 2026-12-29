#!/usr/bin/env bash
# Gravita machine checks. Run from repo root: bash loop/checks.sh
# Rule (PROMPT.md ⑥): a problem seen twice becomes a rule; if measurable, it becomes a check here.
# Each check: name, why, command. Exit non-zero if any check fails.

cd "$(dirname "$0")/.." || exit 2
fail=0
pass() { printf '  ✓ %s\n' "$1"; }
bad()  { printf '  ✗ %s\n    why: %s\n' "$1" "$2"; fail=1; }
done_task() { grep -qE "^- \[x\] $1\." docs/PROGRESS.md; }

echo "[checks]"

# C1 — HANDOFF ≤ 15 lines. why: docs are the next round's context budget.
n=$(awk '/^## HANDOFF/{f=1;next} /^## /{f=0} f && NF' docs/PROGRESS.md | wc -l)
[ "$n" -le 15 ] && pass "HANDOFF ${n}/15 lines" || bad "HANDOFF has $n lines (>15)" "long handoffs don't get read fully"

# C2 — task/stage docs ≤ 150 lines.
for f in docs/tasks/*.md docs/stages/*.md; do
  [ -f "$f" ] || continue
  l=$(wc -l < "$f")
  [ "$l" -le 150 ] || bad "$f has $l lines (>150)" "keep docs short so rules are read"
done
pass "task docs ≤150 lines (checked)"

# C3 — never commit editor cache / logs / STOP.
if git ls-files | grep -qE '^(\.godot/|logs/|loop/STOP$)'; then
  bad "tracked cache/log/STOP files" "these are machine-local and break other checkouts"
else pass "no cache/log/STOP tracked"; fi

# C4 — (after T1) no raster atlas / keying shader references.
if done_task T1; then
  if grep -rlE 'Gemini_Generated|atlas_key_remove' scenes ui 2>/dev/null | grep -q .; then
    bad "atlas/keying references remain" "atlas keying left halos around sprites; SVG only"
  else pass "no atlas/keying references"; fi
fi

# C5 — (after T1) SVGs must not use <filter> and must not paint a background rect.
if done_task T1; then
  if grep -rl '<filter' assets/svg 2>/dev/null | grep -q .; then
    bad "SVG uses <filter>" "ThorVG filter support is unreliable in Godot"
  else pass "no SVG filters"; fi
fi

# C6 — (after T2) deterministic motion: no wall-clock time in gameplay scripts.
if done_task T2; then
  hits=$(grep -rnE 'Time\.get_ticks_(msec|usec)' scenes --include=*.gd | grep -v '^scenes/startScreen/' | grep -v '^scenes/ui/')
  if [ -n "$hits" ]; then
    bad "wall-clock time in gameplay: $hits" "replays must be frame-deterministic"
  else pass "no wall-clock time in gameplay scripts"; fi
fi

# C7 — (after T2) scene changes go through GameState.
if done_task T2; then
  hits=$(grep -rn 'change_scene_to' scenes --include=*.gd | grep -v '^scenes/core/GameState.gd')
  if [ -n "$hits" ]; then
    bad "direct scene change: $hits" "unlock/save logic must live in one place"
  else pass "scene changes via GameState only"; fi
fi

# C8 — every completed stage scene stores a non-empty solution. Stage 11~ (T22) also needs a star
# solution (base solution must skip the star; ReplayRunner checks that).
for i in $(seq 1 90); do
  if [ "$i" -le 5 ]; then t=$((i + 3))     # stage1~5 = T4~T8
  elif [ "$i" -le 10 ]; then t=$((i + 8))  # stage6~10 = T14~T18
  elif [ "$i" -le 15 ]; then t=$((i + 13)) # stage11~15 = T24~T28
  elif [ "$i" -le 20 ]; then t=$((i + 15)) # stage16~20 = T31~T35
  elif [ "$i" -le 25 ]; then t=$((i + 22)) # stage21~25 = T43~T47
  elif [ "$i" -le 30 ]; then t=$((i + 23)) # stage26~30 = T49~T53
  elif [ "$i" -le 35 ]; then t=$((i + 28)) # stage31~35 = T59~T63
  elif [ "$i" -le 40 ]; then t=$((i + 30)) # stage36~40 = T66~T70
  elif [ "$i" -le 45 ]; then t=$((i + 34)) # stage41~45 = T75~T79
  elif [ "$i" -le 49 ]; then t=$((i + 35)) # stage46~49 = T81~T84
  elif [ "$i" -le 50 ]; then t=86          # stage50 = T86
  elif [ "$i" -le 55 ]; then t=$((i + 41)) # stage51~55 = T92~T96
  elif [ "$i" -le 60 ]; then t=$((i + 42)) # stage56~60 = T98~T102
  elif [ "$i" -le 65 ]; then t=$((i + 50)) # stage61~65 = T111~T115
  elif [ "$i" -le 70 ]; then t=116$(echo abcde | cut -c$((i - 65)))  # stage66~70 = T116a~T116e
  elif [ "$i" -le 75 ]; then t=119$(echo abcde | cut -c$((i - 70)))  # stage71~75 = T119a~T119e
  elif [ "$i" -le 80 ]; then t=120$(echo abcde | cut -c$((i - 75)))  # stage76~80 = T120a~T120e
  elif [ "$i" -le 85 ]; then t=127$(echo abcde | cut -c$((i - 80)))  # stage81~85 = T127a~T127e
  else t=128$(echo abcde | cut -c$((i - 85))); fi  # stage86~90 = T128a~T128e
  [ "$i" -eq 42 ] && t=76b                 # stage42 = T76b (T76 cancelled, INBOX 2026-12-09)
  done_task "T$t" || continue
  f="scenes/stages/stage$i/Stage$i.tscn"
  grep -qE '^solution_thrust = PackedInt32Array\([0-9]' "$f" 2>/dev/null \
    && pass "stage$i has solution_thrust" \
    || bad "stage$i missing solution_thrust" "unproven stages silently become unsolvable"
  if [ "$i" -ge 11 ]; then
    grep -qE '^star_solution_thrust = PackedInt32Array\([0-9]' "$f" 2>/dev/null \
      && pass "stage$i has star_solution_thrust" \
      || bad "stage$i missing star_solution_thrust" "stage 11~ proves base and star solutions separately (PLAN 3rd goal)"
  fi
done

# C9 — (after T1) files deleted in T1 must stay deleted. why: a stale Godot editor resurrected
# materials/atlas_key_remove.gdshader on save in T2 (PROMPT ③-14).
if done_task T1; then
  if ls materials/atlas_key_remove.* Gemini_Generated_Image_* node_2d.tscn 2>/dev/null | grep -q .; then
    bad "T1-deleted files reappeared" "stale editor saved old resources; delete them and reload editor from disk"
  else pass "T1-deleted files absent"; fi
fi

# C10 — (T15b) stage scenes pick body size classes only; physics values and ring colors live in
# scenes/core/BodyClass.gd. why: players learn "this size pulls this much" only if a class is the same
# in every stage (human, 2026-12-03). MoonOrbit* (orbit path lines, T128e: two moons) may set their own dash_color.
hits=$(awk 'FNR==1{node=""} /^\[node /{match($0,/name="[^"]*"/); node=substr($0,RSTART+6,RLENGTH-7)}
  /^(gravity_strength|gravity_min_dist|gravity_radius_scale|gravity_radius|body_radius) = /{print FILENAME": "node": "$1}
  /^dash_color = / && node !~ /^MoonOrbit/{print FILENAME": "node": dash_color"}' scenes/stages/stage*/*.tscn)
if [ -n "$hits" ]; then
  bad "stage scene overrides body physics/ring color: $hits" "physics is fixed per size class (BodyClass.gd)"
else pass "stage scenes use size classes only"; fi

# C11 — (T29, T30) every SVG has an imported texture at least as new as the file. why: SVGs written or
# edited on disk are not re-imported by filesystem_manage(reimport); the game then shows the old (or no)
# picture while the file looks right. Fix: write the same content once with filesystem_manage(write_text).
# Skipped when .godot/ is absent (fresh checkout).
if [ -d .godot/imported ]; then
  stale=$(python - <<'PY'
# one process for all files (three per file took minutes on Windows)
import glob,os,re
for f in sorted(glob.glob('assets/svg/*/*.svg')):
    f=f.replace(os.sep,'/')
    try: m=re.search(r'^dest_files=[^"\n]*"(?:res://)?([^"]*)"',open(f+'.import',encoding='utf8').read(),re.M)
    except OSError: m=None
    d=m.group(1) if m else ''
    if not d or not os.path.isfile(d) or os.stat(f).st_mtime_ns>os.stat(d).st_mtime_ns: print(' '+f,end='')
PY
)
  if [ -n "$stale" ]; then
    bad "SVG not (re)imported:$stale" "rewrite it via filesystem_manage(write_text) so the editor imports it"
  else pass "all SVGs imported and up to date"; fi
fi

# C12 — (T73) every built stage (GameState.STAGES id) has a non-empty SLOT_NAMES entry. why: slot 29 (T52)
# and slot 40 (T70) shipped with a blank name on the select screen; nobody noticed until a later round.
names=$(awk '/^const SLOT_NAMES/{f=1} f{print} f&&/\]$/{exit}' scenes/core/GameState.gd | grep -o '"[^"]*"' | tr '
' '|')
blank=""
IFS='|' read -r -d '' -a name_list <<< "$names"
for n in $(grep -oE '\{"id": "stage[0-9]+"' scenes/core/GameState.gd | grep -oE '[0-9]+'); do
  nm=${name_list[$((n - 1))]}
  [ "$nm" = '""' ] || [ -z "$nm" ] && blank="$blank stage$n"
done
if [ -n "$blank" ]; then
  bad "built stage with blank SLOT_NAMES:$blank" "fill the slot name when adding a stage to STAGES"
else pass "every built stage has a slot name"; fi

# C13 — (T91) a magnetar's field zone must not overlap another magnetic zone (magnet planet or magnetar), at most 2
# magnetars per stage. why: overlapping strong fields turn the entry window into a needle (units 4~5 lesson,
# PLAN 7th-goal common rule). Pairs of plain magnet planets are not checked (Stage 22 overlaps them on purpose).
# Puzzle gimmicks only: finale-path gimmicks (FinaleZone `boosters`, after T96c `finale_path`) are exempt from both the
# cap and the overlap check (2026-12-10 INBOX, human decision — the finale ignores input/failure, so no needle window).
# A magnetic zone the puzzle path touches is a puzzle gimmick and must not be listed as finale path.
# The cap applies to Stage 51~60 only (CAP_STAGES in tools/mag_overlap.py): from 61 there is no magnetar count limit
# (2026-12-10 INBOX, human decision — the cap was a loop safety guard). Overlap is checked on every stage.
# (T136a) the same script also fails a lava zone overlapping another heat zone (blaze/lava) and a liquid-nitrogen zone
# overlapping another frost zone (frost/ln2). why: with same-kind overlap you cannot see which numbers apply, and an
# enhanced version is read as 'the original, but stronger'. Lava x LN2 (steam) is allowed.
# (T145b) the magnetotail teardrop (Planet_Magtail, tail_dir_deg) is checked against every magnetic zone, sampled as 21 circles.
ov=$(python tools/mag_overlap.py 2>&1)
if [ -n "$ov" ]; then
  bad "magnetar/strong zone overlap: $ov" "move the magnetar (zone body+60) or lava/LN2 (zone x1.3) clear of same-kind zones"
else pass "magnetar and lava/LN2 zones clear of same-kind zones"; fi

# C14 — (T129) a stage whose scene has a FinaleZone carries 🎆 in the map column of docs/stages/difficulty.md, and 🎆
# appears in no other column. why: curve.py reads the finale ▼ only from the map column; 75·80 (T121) and 90 (T129)
# lost their ▼ — the second time a finale mark was in the wrong place or missing.
# The table is split in two files (1~60, 61~; 2026-12-21): rows must run 1..N once each, or curve.py loses a stage.
fin=$(python - <<'PY'
import re,glob,os
rows={}; ns=[]
for f in ('docs/stages/difficulty-1-60.md','docs/stages/difficulty.md'):
    for l in open(f,encoding='utf-8'):
        if re.match(r'^\| \d+ \|',l):
            c=[x.strip() for x in l.strip().strip('|').split('|')]
            rows[int(c[0])]=c; ns.append(int(c[0]))
bad=[f'{n}:{ns.count(n)}-rows' for n in range(1,max(ns)+1) if ns.count(n)!=1]
for n,c in rows.items():
    sc=f'scenes/stages/stage{n}/Stage{n}.tscn'
    has=os.path.exists(sc) and 'FinaleZone' in open(sc,encoding='utf-8').read()
    if has and '🎆' not in c[8]: bad.append(f'{n}:no-🎆-in-map')
    if any('🎆' in x for i,x in enumerate(c) if i!=8): bad.append(f'{n}:🎆-outside-map')
print(' '.join(bad))
PY
)
if [ -n "$fin" ]; then
  bad "difficulty table: $fin" "one row per stage across difficulty-1-60.md + difficulty.md; 🎆 in the map column of every FinaleZone stage, nowhere else"
else pass "difficulty rows 1..N once each, finale marks in map column"; fi

# C15/C16 — (2026-12-14 INBOX, human decision: default language = English + ~10-language setting) new screen text goes
# through Godot translation from the start so it never has to be rewritten: key in `assets/i18n/strings.csv` (English =
# `en` column), code shows it with tr(). C15 = no Hangul string literal in any scenes/**/*.gd|*.tscn outside scenes/tests
# (comments, print/push_*/assert and @export_enum lines may stay Korean). Widened from stage 91+ to everything 2026-12-28.
# C16 = every key used (tr("KEY"), SLOT_NAMES/UNIT_NAMES values shaped like KEY) exists in the CSV with a non-empty
# `en`, and the CSV keeps the 13-locale header (2026-12-14: +pl,tr,it) with full rows. why: a missing key shows its raw id on screen.
i18n=$(python - <<'PY'
import re,glob,os,csv
HANGUL=re.compile('[가-힣]')
KEY=re.compile(r'^[A-Z][A-Z0-9_]+$')
LOCS=['keys','en','ko','ja','zh_CN','zh_TW','es','fr','de','pt_BR','ru','pl','tr','it']
out=[]
def strings(line):
    # string literals outside a trailing # comment
    res=[];i=0;q=None;buf=''
    while i<len(line):
        c=line[i]
        if q:
            if c=='\\': buf+=line[i:i+2]; i+=2; continue
            if c==q: res.append(buf); buf=''; q=None
            else: buf+=c
        elif c in '"\'': q=c
        elif c=='#': break
        i+=1
    return res
files=[f.replace('\\','/') for e in ('gd','tscn') for f in glob.glob('scenes/**/*.'+e,recursive=True)]
files=[f for f in files if not f.startswith('scenes/tests/')]
DEV=re.compile(r'^\s*(print|push_error|push_warning|assert|@export_enum)\b')  # never on the player's screen
for f in files:
    for n,l in enumerate(open(f,encoding='utf-8'),1):
        if HANGUL.search(l) and not DEV.match(l) and any(HANGUL.search(x) for x in strings(l)): out.append(f'C15:{f}:{n}')
gs=open('scenes/core/GameState.gd',encoding='utf-8').read()
m=re.search(r'const SLOT_NAMES[^\[]*\[(.*?)\]\n',gs,re.S)
slots=re.findall(r'"([^"]*)"',m.group(1)) if m else []
for i,nm in enumerate(slots,1):
    if HANGUL.search(nm): out.append(f'C15:SLOT_NAMES[{i}]')
ss=open('scenes/ui/StageSelect.gd',encoding='utf-8').read()
m=re.search(r'const UNIT_NAMES := \{(.*?)\}',ss,re.S)
units=dict((int(a),b) for a,b in re.findall(r'(\d+): "([^"]*)"',m.group(1))) if m else {}
for u,nm in units.items():
    if HANGUL.search(nm): out.append(f'C15:UNIT_NAMES[{u}]')
rows=list(csv.reader(open('assets/i18n/strings.csv',encoding='utf-8')))
if not rows or rows[0]!=LOCS: out.append('C16:csv-header')
keys={}
for r in rows[1:]:
    if not r: continue
    if len(r)!=len(LOCS): out.append(f'C16:row-{r[0]}-cols{len(r)}')
    keys[r[0]]=r[1] if len(r)>1 else ''
used=set(x for x in slots+list(units.values()) if KEY.match(x))
for f in glob.glob('scenes/**/*.gd',recursive=True):
    used|=set(re.findall(r'\btr\(\s*&?"([A-Z][A-Z0-9_]+)"',open(f,encoding='utf-8').read()))
for f in files:  # keys kept in tables and scenes (ITEMS, FAIL_TEXT, Keys.LABELS, display_name, label)
    used|=set(re.findall(r'"((?:UI|ITEM|FAIL|TESS_LBL|UNIT\d+|S\d{3})_[A-Z0-9_]+)"',open(f,encoding='utf-8').read()))
for k in sorted(used):
    if not keys.get(k,'').strip(): out.append(f'C16:missing-{k}')
print(' '.join(out))
PY
)
if [ -n "$i18n" ]; then
  bad "translation: $i18n" "new screen text = key in assets/i18n/strings.csv (en filled) + tr(); see ARCHITECTURE 번역"
else pass "new screen text goes through translation keys"; fi

# C17 — (2026-12-14 INBOX, human decision: bundle 13-language fonts) every character the game draws (strings.csv all
# languages + string literals in scenes/**/*.gd + *.tscn strings) has a glyph in the bundled OFL subsets
# assets/fonts/*.ttf, and every font import has system fallback off (so a PC without CJK fonts shows no tofu).
fonts=$(python tools/fonts/subset.py --check 2>&1 | tail -1)
sysfb=$(grep -L "^allow_system_fallback=false" assets/fonts/*.ttf.import 2>/dev/null | tr '\n' ' ')
if [ "${fonts#OK}" = "$fonts" ] || [ -n "$sysfb" ]; then
  bad "fonts: $fonts ${sysfb:+system-fallback-on: $sysfb}" "run python tools/fonts/subset.py (sources in tools/fonts/src, see assets/fonts/README.md); imports allow_system_fallback=false"
else pass "game text glyphs all in bundled fonts"; fi

# C18 — (2026-12-14 INBOX, human decision: Windows export) export_presets.cfg keeps the Windows preset that the
# pck smoke test proved: dev-only folders out (scenes/tests, tools), translations in, build under ignored build/.
# (2026-12-14 INBOX release strip) dev tools out of the release build: addons/godot_ai, loop_sync, release_strip
# excluded AND the release_strip export plugin enabled (it hides autoload _mcp_game_helper at export time only —
# without it the build would boot with a missing autoload script). project.godot keeps the autoload for the editor.
exp=""
if [ ! -f export_presets.cfg ]; then exp="missing export_presets.cfg"; else
  grep -q '^name="Windows Desktop"' export_presets.cfg || exp="$exp no-windows-preset"
  ex=$(grep '^exclude_filter=' export_presets.cfg | head -1); inc=$(grep '^include_filter=' export_presets.cfg | head -1)
  case "$ex" in *scenes/tests/*) ;; *) exp="$exp tests-not-excluded";; esac
  case "$ex" in *'tools/*'*) ;; *) exp="$exp tools-not-excluded";; esac
  for d in godot_ai loop_sync release_strip; do
    case "$ex" in *"addons/$d/*"*) ;; *) exp="$exp $d-not-excluded";; esac
  done
  grep -q '^enabled=.*res://addons/release_strip/plugin.cfg' project.godot || exp="$exp release_strip-plugin-off"
  grep -q 'ProjectSettings.clear(AUTOLOAD_KEY)' addons/release_strip/export_plugin.gd 2>/dev/null || exp="$exp release_strip-no-autoload-strip"
  grep -q '^_mcp_game_helper=' project.godot || exp="$exp mcp-autoload-gone-from-project(editor needs it)"
  case "$inc" in *'assets/i18n/*.translation'*) ;; *) exp="$exp translations-not-included";; esac
  grep -q '^export_path="build/' export_presets.cfg || exp="$exp export-path-not-build"
  grep -qx 'build/' .gitignore || exp="$exp build-not-ignored"
fi
if [ -n "$exp" ]; then
  bad "export preset:$exp" "see docs/tasks/INBOX-export.md + INBOX-release-strip.md (proven by pck smoke tests)"
else pass "Windows export preset filters intact + dev tools stripped"; fi

# C19 — (2026-12-14 INBOX 17:40, human found) wormhole endpoint art matches its link colour: a WormholeLink with
# pair_style = 1 (Amber dotted line) has both endpoints on wormhole_amber.svg, a Blue link (0/unset) on the default
# wormhole.svg. why: Stage 70·75 finale pairs drew an amber line between default (blue/green) holes.
wh=$(python tools/wormhole_style.py 2>&1)
if [ -n "$wh" ]; then
  bad "wormhole endpoint art vs link colour: $wh" "override the endpoint Sprite2D texture (see Stage10 AmberIn)"
else pass "wormhole endpoint art matches link pair_style"; fi

# C20 — (2026-12-19 INBOX 01:03, human decision) a repeating drift obstacle (drift_period > 0) jumps from its end
# point back to its start point, so both must be outside world_bounds by its visual radius (24), comets also by the
# tail (140). why: Stage 111 comet/asteroid and Stage 92 asteroids vanished and reappeared mid-screen.
db=$(python tools/drift_bounds.py 2>&1)
if [ -n "$db" ]; then
  bad "drift obstacle teleports on screen: $db" "extend the path off-map both ends (same speed, several nodes phase-shifted by the old period — see Stage 111)"
else pass "repeating drift obstacles enter and leave off-map"; fi

# C21 — (2026-12-21 INBOX 10:55 + 11:05, human decision) stages with a rescue capsule = the `stage` rows of
# scenes/core/Rescues.gd, one to one, and none after Stage 140 (so the all-12 reward can be used in 141~150).
# why: a capsule without a row records no rescue (no creature, no item) and nothing on screen says so.
rs=$(python - <<'PY'
import re,glob
want=set(re.findall(r'"stage": "(stage\d+)"',open('scenes/core/Rescues.gd',encoding='utf-8').read()))
rows=re.findall(r'"stage": "(stage\d+)"',open('scenes/core/Rescues.gd',encoding='utf-8').read())
have=set('stage'+re.search(r'Stage(\d+)\.tscn',f.replace('\\','/')).group(1) for f in glob.glob('scenes/stages/stage*/Stage*.tscn') if 'Rescue_Capsule.tscn' in open(f,encoding='utf-8').read())
out=[f'{s}:capsule-without-row' for s in sorted(have-want)]+[f'{s}:row-without-capsule' for s in sorted(want-have)]
if len(rows)!=len(want): out.append('duplicate-stage-row')
out+=[f'{s}:after-140' for s in sorted(have|want) if int(s[5:])>140]
print(' '.join(out))
PY
)
if [ -n "$rs" ]; then
  bad "rescue capsules vs Rescues.gd: $rs" "fill the stage of an empty row in scenes/core/Rescues.gd when a stage gets a capsule (<= 140)"
else pass "rescue capsules match the rescue log table"; fi

# C22 — (2026-12-22 INBOX 11:00, human decision) the base solution launches within 6 s: `launch_frame` (and a
# tesseract stage's tess_solution launch_frame — each main map counts from its own prep phase) <= 360. Star and item
# solutions are exempt. Exempt stages (human checked — the reason to wait is visible): 9, 77, 78, 95.
# why: in the 114/120/125/129/130 answer videos nothing on screen said to wait 6~7 s (120 was 432f, 129 was 490f).
lw=$(python - <<'PY'
import re,glob
EXEMPT={9,77,78,95}; out=[]
for f in glob.glob('scenes/stages/stage*/Stage*.tscn'):
    n=int(re.search(r'Stage(\d+)\.tscn',f.replace('\\','/')).group(1)); s=open(f,encoding='utf-8').read()
    v=[int(x) for x in re.findall(r'^launch_frame = (\d+)',s,re.M)]+[int(x) for x in re.findall(r'tess_solution = \{[^}]*"launch_frame": (\d+)',s)]
    if n not in EXEMPT and any(x>360 for x in v): out.append(f'stage{n}:{max(v)}f')
print(' '.join(sorted(out)))
PY
)
if [ -n "$lw" ]; then
  bad "base solution launches after 360f (6 s): $lw" "find base inputs that launch <= 300f (else <= 360f) without moving the layout (INBOX 2026-12-22 11:00, docs/tasks/INBOX-launch-6s.md)"
else pass "base solutions launch within 6 s (exempt 9/77/78/95)"; fi

# C23 — (T156b) a wind belt outline (root WindBelt*, rotated rect) stays >= 30px clear of every root turret body (r 18).
# why: twice (139 hurricane ring x strong deploy turret, 142 solar-wind belt x cryo/rapid) the belt drew over the
# turrets when it switched on, failing "graphics are clean". Fix by sliding the turret back along its own beam line
# (tools/stage_sim/t156b_slide.py: reach +d, shells phase +d/260 s -> identical sim results).
tc=$(python tools/turret_clear.py 2>&1)
if [ -n "$tc" ]; then
  bad "wind belt outline too close to a turret: $tc" "slide the turret back along its beam (t156b_slide.py) or move the belt"
else pass "wind belts clear of turret bodies (>= 30px)"; fi

[ $fail -eq 0 ] && echo "[checks] PASS" || echo "[checks] FAIL"
exit $fail

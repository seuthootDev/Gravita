# T122 인공위성 배치: 스테이지마다 SatDump(헤드리스)로 _tmp/<id>.json을 쓴다. 한 칸 30~160초 — timeout 290에 2~3칸씩.
#   timeout 290 bash tools/sat/dump.sh stage21 stage22
G="${GODOT:-$HOME/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe}"  # 다른 곳에 있으면 GODOT=<실행 파일>
mkdir -p _tmp
for s in "$@"; do
  start=$(date +%s)
  "$G" --headless --fixed-fps 60 --path . res://scenes/tests/SatDump.tscn -- $s 200 "$(pwd -W 2>/dev/null || pwd)/_tmp/$s.json" 2>&1 | grep SATDUMP
  echo "  $(( $(date +%s) - start ))s"
done

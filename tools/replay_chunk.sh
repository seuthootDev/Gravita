#!/bin/bash
# usage: bash tools/replay_chunk.sh FROM TO  — runs ReplayRunner chunk, stops godot once DONE line appears (exit hang)
G="${GODOT:-$HOME/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe}"  # 다른 곳에 있으면 GODOT=<실행 파일>
mkdir -p _tmp; L=_tmp/reg_$1_$2.log
s=$(date +%s)
"$G" --headless --fixed-fps 60 --path . res://scenes/tests/ReplayRunner.tscn -- from=$1 to=$2 obj=zzz > $L 2>&1 &
p=$!
while kill -0 $p 2>/dev/null; do
  if grep -q "REPLAY\] DONE" $L; then sleep 1; kill $p 2>/dev/null; break; fi
  if [ $(( $(date +%s)-s )) -gt 285 ]; then kill $p; echo TIMEOUT; break; fi
  sleep 2
done
echo "chunk $1-$2 $(( $(date +%s)-s ))s"; grep "REPLAY\] DONE" $L | head -1

#!/bin/zsh
set -euo pipefail
here=${0:A:h};top=${here:h:h:h}
folder="$top/临时/修订"
export DAWN_BLENDER="$here/blender-audit"
i=$1
if [[ "$i" = 1 ]]; then start=1449;else start=5576;fi
"$here/../重渲染.command" "$i" --start "$start" --count 8 --width 1280 --aa 2 --out "$folder/$i/native-test.mp4" > "$folder/$i/native.log" 2>&1 || { tail -22 "$folder/$i/native.log";exit 1; }
tail -6 "$folder/$i/native.log"

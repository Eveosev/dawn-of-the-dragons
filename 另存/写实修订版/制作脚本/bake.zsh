#!/bin/zsh
set -euo pipefail
kitbase=${0:A:h}
top=${kitbase:h:h:h}
k=$1;[[ $k = 1 || $k = 2 ]] || exit 2
ch=一; [[ $k = 2 ]] && ch=二
src="$top/outputs/巨龙的黎明·第${ch}集"
out="${kitbase:h}/第${ch}集"
cd "$top/临时/修订/$k"
blender -b --factory-startup --disable-autoexec -noaudio "$src/"*.blend --python-exit-code 1 -P "$kitbase/bake.py" -- "$k"
blender -b --factory-startup --disable-autoexec -noaudio "$out/"*.blend --python-exit-code 1 -P "$out/制作资料/重渲染/export.py" -- master "0$k"

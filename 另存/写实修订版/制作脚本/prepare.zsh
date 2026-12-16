#!/bin/zsh
set -eu
scripts=${0:A:h}
base=${scripts:h:h:h}
for i in 1 2; do
 k=一; [[ "$i" = 2 ]] && k=二
 src="$base/outputs/巨龙的黎明·第${k}集"
 kit="${scripts:h}/第${k}集/制作资料/重渲染"
 mkdir -p "$base/临时/修订/$i"
 cd "$base/临时/修订/$i"
 cp "$kit/episode.cuts" "$kit/cine.metal" "$kit/"*.json .
 for f in "$kit/"*.gz "$kit/geo/"*.gz(N); do name=${f#$kit/}; mkdir -p "${name:h}"; gzip -dc "$f" > "${name:r}"; done
 /usr/bin/clang++ -std=c++17 -fobjc-arc -O3 -framework Foundation -framework Metal "$kit/renderer.mm" -o render
 blender -b --factory-startup --disable-autoexec -noaudio "$src/"*.blend --python-exit-code 1 -P "$scripts/extract.py" -- "$kit/export.py" "0$i" original
done

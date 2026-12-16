#!/bin/zsh
# 从修订工程创建新片，已有文件由 rebuild.py 保护。
emulate -LR zsh
set -euo pipefail
here=${0:A:h}
top=${here:h:h}
export PATH="/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin:$PATH"
python_bin="$top/本地环境/studio/bin/python"
blender_bin="${DAWN_BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
case "${1:-}" in
  1|01) ep="第一集"; name="01 独归者"; shadows=6144 ;;
  2|02) ep="第二集"; name="02 世界之树下"; shadows=8192 ;;
  *) print -r -- '示例  ./重渲染.command 2 --shot 75 --width 1920 --aa 4'
     print -r -- '单帧  ./重渲染.command 2 --start 5576 --count 1'
     print -r -- '整集  ./重渲染.command 1 --out "$HOME/Movies/独归者-4K.mp4"'
     print -r -- '帮助  ./重渲染.command 1 --help'
     [[ $# -eq 0 || "$1" = '--help' ]] && exit 0
     exit 2 ;;
esac
shift
kit="$here/$ep/制作资料/重渲染"
if [[ ! -x "$python_bin" ]]; then
 python_bin="$(command -v python3)"
fi
if [[ ! -x "$blender_bin" ]] && command -v blender >/dev/null; then
 blender_bin="$(command -v blender)"
fi
target="$here/另存片段/$name · $(date +%Y%m%d-%H%M%S).mp4"
project="$here/$ep/$name.blend"
source_lib="$top/outputs/巨龙的黎明·第二集"
output_given=0
project_given=0
for option in "$@"; do
 case "$option" in
  --out|--out=*|--help|-h) output_given=1 ;;
  --project|--project=*) project_given=1 ;;
  --cast) if [[ "$ep" = 第二集 ]]; then project="$source_lib/角色资产库/五人角色.blend"; fi ;;
  --turntable) project="$source_lib/角色资产库/萨尔 · 造型室.blend" ;;
  --trial) project="$source_lib/制作资料/萨尔 · 对白试演.blend" ;;
 esac
done
args=("--width" 3840 "--aa" 8 "--blender" "$blender_bin")
if (( ! project_given )); then args+=("--project" "$project"); fi
if [[ "$ep" = 第二集 ]]; then args+=("--shadow" "$shadows"); fi
if (( ! output_given )); then
 mkdir -p "${target:h}"
 args+=("--out" "$target")
fi
exec /usr/bin/caffeinate -i "$python_bin" -EsB "$kit/rebuild.py" "${args[@]}" "$@"

#!/bin/zsh
# 在本目录内使用已核对的 Apple 芯片运行环境。不会联网、写入系统目录或更改 Git 全局选项。
emulate -LR zsh
set -eu
setopt PIPE_FAIL
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
base="${0:A:h:h}"
bundle="$base/本地环境/Apple芯片Python.zip"
checksum='8ef9f7fc8465e1be7c5dda584558336cd38251b30a8bf7dd47f9b602c2213304'
localenv="$base/本地环境/运行时-${checksum[1,10]}"
studio="$localenv/studio/bin/python3.11"
voice="$localenv/voice/bin/python3.12"
model="$base/work/film/Qwen3-TTS"
blender="${DAWN_BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
if [[ ! -x "$blender" ]] && command -v blender >/dev/null; then blender="$(command -v blender)"; fi
osver="$(/usr/bin/sw_vers -productVersion)"
archname="$(/usr/bin/uname -m)"
action="${1:-check}"
if (( $# )); then shift; fi
function require_apple_silicon {
    if [[ "$archname" != arm64 ]]; then
        print -u2 -- "请在 Apple 芯片 Mac 的原生 arm64 终端运行。"
        exit 1
    fi
}
function voice_supported {
    autoload -Uz is-at-least
    is-at-least 26.2 "$osver"
}
function need_blender {
    if [[ ! -x "$blender" ]]; then
        print -u2 -- "找不到 Blender。请安装 Blender 5.3.1，或将 DAWN_BLENDER 设为应用内可执行文件的路径。"
        exit 1
    fi
}
function require_tools {
    local app
    for app in "$@"; do
        if ! command -v "$app" >/dev/null; then
            print -u2 -- "缺少 $app。请按 README.md 中的要求准备新机。"
            exit 1
        fi
    done
}
function init_local_runtime {
    require_apple_silicon
    if [[ -d "$localenv" ]]; then
        if [[ -L "$localenv" || ! -x "$studio" || ! -x "$voice" || ! -f "$localenv/已核对" || "$(<"$localenv/已核对")" != "$checksum" ]]; then
            print -u2 -- "原有运行时目录不完整。请先保留并移走它，再重新准备。"
            exit 1
        fi
        return 0
    fi
    if [[ ! -f "$bundle" || -L "$bundle" ]]; then
        print -u2 -- "缺少随 01 包携带的 Apple芯片Python.zip。"
        exit 1
    fi
    print -- "正在检查并展开仓库内的 Python 环境，约 670 MB。"
    local got="$(/usr/bin/shasum -a 256 "$bundle" | /usr/bin/awk '{print $1}')"
    if [[ "$got" != "$checksum" ]]; then
        print -u2 -- "环境压缩包校验不一致，请从 01 包恢复。"
        exit 1
    fi
    local staging="$(/usr/bin/mktemp -d "$base/本地环境/准备中.XXXXXXXX")"
    /usr/bin/ditto -x -k "$bundle" "$staging"
    if [[ ! -x "$staging/studio/bin/python3.11" || ! -x "$staging/voice/bin/python3.12" ]]; then
        print -u2 -- "请检查磁盘是否允许执行文件。建议把项目复制到新 Mac 本地磁盘后重试。"
        exit 1
    fi
    print -r -- "$checksum" > "$staging/已核对"
    [[ ! -e "$localenv" ]] || exit 1
    /bin/mv -n "$staging" "$localenv"
    print -- "本地环境已就绪。"
}
function describe_setup {
    print -- "《巨龙的黎明》  ·  新 Mac 检查"
    print -- "macOS $osver    $archname"
    if [[ -f "$base/项目总览.html" && -d "$base/.git" && -d "$base/.git/lfs/objects" ]]; then
        print -- "仓库、总览页和 Git LFS 本地目录齐全。"
    else
        print -- "请把 01 完整解压，保留隐藏的 .git 目录。"
    fi
    if [[ -f "$model/model.safetensors" && -f "$model/speech_tokenizer/model.safetensors" && -f "$bundle" ]]; then
        print -- "已找到 Qwen3-TTS 模型和随包环境。"
    else
        print -- "配音模型或本地运行包不完整。"
    fi
    print -- "以下项目供编辑、提交和复拍使用。"
    if [[ -x "$blender" ]]; then
        "$blender" --version | /usr/bin/sed -n '1p'
    else
        print -- "未找到 Blender，制作时使用 5.3.1。"
    fi
    local app
    for app in git git-lfs ffmpeg ffprobe clang++; do
        if command -v "$app" >/dev/null; then
            print -- "  $app   $(command -v "$app")"
        else
            print -- "  未找到 $app"
        fi
    done
    if ! /usr/bin/xcode-select -p >/dev/null 2>&1; then
        print -- "未找到 Apple 命令行开发工具。编译 Metal 渲染器需要 clang++ 和系统 SDK。"
    fi
    if command -v ffmpeg >/dev/null; then
        if ! ffmpeg -hide_banner -encoders 2>/dev/null | /usr/bin/grep -w libx264 >/dev/null; then
            print -- "当前 FFmpeg 不含 libx264。"
        fi
    fi
    if ! voice_supported; then
        print -- "随附的 MLX 动态库标注最低 macOS 26.2。较早系统请先使用现有录音。"
    fi
    print -- "查看静帧、返修项和录音可直接打开项目总览。准备配音和制作环境请在仓库根目录运行"
    print -- '  /bin/zsh "工具/新Mac检查.command" prepare'
    print -- '完整迁移校验可运行'
    print -- '  /bin/zsh "工具/新Mac检查.command" verify'
}
function work_episode {
    case "$1" in
        1|01) target="$base/outputs/巨龙的黎明·第一集";;
        2|02) target="$base/outputs/巨龙的黎明·第二集";;
        *) print -u2 -- "请在 voice 或 render 后指定集号 1 或 2。";exit 2;;
    esac
}
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1
export TOKENIZERS_PARALLELISM=false HF_HOME="$base/本地环境/模型缓存"
case "$action" in
    check)
        describe_setup
        ;;
    prepare)
        init_local_runtime
        "$studio" -IB -c 'import sys,numpy,PIL,scipy,soundfile; print("制作环境",sys.version.split()[0],"NumPy",numpy.__version__,"Pillow",PIL.__version__)'
        if voice_supported; then
            "$voice" -IB -c 'import sys,mlx.core as mx; from mlx_audio.tts.utils import load_model; import scipy.signal; print("配音环境",sys.version.split()[0],"MLX",mx.__version__,mx.default_device())'
        else
            print -- "制作环境可以使用。当前系统早于随包 MLX 动态库所标注的 macOS 26.2。"
        fi
        ;;
    verify)
        require_tools git git-lfs
        init_local_runtime
        "$studio" -IB "$base/工具/检查项目.py" --full --git
        ;;
    restore)
        init_local_runtime
        "$studio" -IB "$base/工具/还原底稿.py" "$@"
        ;;
    scenes)
        need_blender
        "$blender" --background --factory-startup --disable-autoexec -t 2 -noaudio --python-exit-code 1 --python "$base/工具/检查场景.py"
        ;;
    render)
        work_episode "${1:-}"; shift
        need_blender
        require_tools clang++ ffmpeg ffprobe
        init_local_runtime
        "$studio" -EsB "$target/制作资料/重渲染/rebuild.py" --blender "$blender" "$@"
        ;;
    voice)
        work_episode "${1:-}"; shift
        if ! voice_supported; then
            print -u2 -- "随包 MLX 需要 macOS 26.2 或更新版本。可先使用随片的单句录音。"
            exit 1
        fi
        init_local_runtime
        "$voice" -IB "$target/角色资产库/生成对白.py" --model "$model" "$@"
        ;;
    *)
        print -u2 -- '可用参数为 check、prepare、verify、scenes、restore、render 或 voice，详见 README.md。'
        exit 2
        ;;
esac

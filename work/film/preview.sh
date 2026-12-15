set -e
src="../../outputs/巨龙的黎明·第一集/01 独归者.mp4"
dst="../../outputs/巨龙的黎明·第一集/制作资料/独归者 · 1080p 审片版.mp4"
ffmpeg -n -nostdin -v error -threads 6 -i "$src" -map 0:v -map 0:a -map_chapters 0 -vf scale=1920:1080:flags=lanczos -c:v libx264 -crf 19.3 -preset medium -maxrate 12M -bufsize 21M -g 48 -pix_fmt yuv420p -threads 6 -c:a aac -b:a 192k -metadata title="独归者 · 1080p 审片" -movflags +faststart "$dst"
ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,nb_frames,duration,channels -show_entries format=size,duration -of compact "$dst"

set -e
ffmpeg -loglevel error -nostdin -y -i ../film/prev/poster.jpg -i "${1:-prev/stills006.jpg}" -filter_complex "[0:v]scale=1280:720:flags=lanczos,pad=1290:720:0:0:color=0x101619[left];[1:v]scale=1280:720:flags=lanczos[right];[left][right]hstack=inputs=2" -q:v 2 -frames:v 1 "../stageB/制作资料/第12镜 · 造型前后.jpg"

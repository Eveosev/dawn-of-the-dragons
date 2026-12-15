from film_render import *
for codec in ['hevc','x264','h264']:
 try:encode('master',f'comp-{codec}.mp4',start=1752,count=48,aa=4,codec=codec)
 except SystemExit as e:print(e)

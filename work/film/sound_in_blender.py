from pathlib import Path
import bpy, os
root=Path('../../outputs/巨龙的黎明·第一集').resolve()
bpy.ops.wm.open_mainfile(filepath=str(Path('shoot.blend').resolve()))
bpy.context.preferences.filepaths.save_version=0
s=next(s for s in bpy.data.scenes if s.name.startswith('01'))
bpy.context.window.scene=s
seq=s.sequence_editor_create()
for i,p in enumerate(sorted((root/'制作资料/音轨').glob('*.flac'))):
 strip=seq.strips.new_sound(p.stem,filepath=str(p),channel=i+1,frame_start=1)
 strip.show_waveform=True
 print('Stem',p.name,strip.frame_final_duration,strip.sound.filepath)
 strip.sound.use_memory_cache=True
s.render.use_sequencer=False;s.render.use_compositing=True
s.render.ffmpeg.audio_codec='AAC';s.render.ffmpeg.audio_mixrate=48000;s.render.ffmpeg.audio_bitrate=320
s.render.ffmpeg.audio_channels='STEREO'
s.frame_set(1549)
def text_block(name,body):
 tx=bpy.data.texts.new(name);tx.write(body)
text_block('00  打开须知','''巨龙的黎明  /  第一集  独归者
主场景 01  独归者  1—7200 帧  ·  24 fps
第二场景 02  造型室  1—960 帧  ·  24 fps

打开时停在第 1549 帧，展示三头青铜龙的相对位置。用 Shift + 左箭头回到开头，空格播放。
时间轴有 60 个镜头标记。三条声音放在序列编辑器中，按 1、2、3 通道排列为对白、配乐、音效。
打开场景集合下的眼睛图标可显示骨架，启用叠加层即可选择骨骼。F 曲线按关节分组。
角色以局部坐标绑定，骨骼版本为“龙族 1.0”。同一代号的资产库角色与本片对应角色的姿态兼容。
素材库中的独立角色只保留试镜动作，不携带电影调度。
Blender 用于模型、骨架、变形、灯光、摄影和时间轴。原生视口与 Cycles 可看几何和动作。
成片使用附带的 Apple Metal 渲染器。天象、时沙、后期光效和字幕在该渲染器中计算。直接按 F12 只显示原生材质预览。
详细说明、对白与分镜在“制作资料”目录。角色资产库可以独立于本工程使用。''')
text_block('01  镜头索引','\n'.join('%4d  %s'%(m.frame,m.name) for m in sorted(s.timeline_markers,key=lambda m:m.frame)))
text_block('02  对白时间码',(root/'01 独归者.srt').read_text(encoding='utf-8-sig'))
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='TEXT_EDITOR':area.spaces.active.text=bpy.data.texts['00  打开须知']
bpy.ops.file.pack_all()
for sound in bpy.data.sounds:
 print('Sound',sound.name,'packed',bool(sound.packed_file))
bpy.ops.wm.save_as_mainfile(filepath=str(root/'01 独归者.blend'),compress=True,relative_remap=True)
for sound in bpy.data.sounds:print('Relative',sound.name,sound.filepath)
bpy.ops.file.make_paths_relative()
for sound in bpy.data.sounds:
 print('Local',sound.name,sound.filepath,bool(sound.packed_file));assert sound.filepath.startswith('//')
 assert sound.packed_file
bpy.ops.wm.save_as_mainfile(filepath=str(root/'01 独归者.blend'),compress=True)

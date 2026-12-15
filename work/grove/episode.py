from studio import *
import shutil
def pack(s,cuts):
 ed=s.sequence_editor_create()
 for i,p in enumerate(sorted((OUT/'制作资料'/'音轨').glob('*.flac'))):
  track=ed.strips.new_sound(p.stem,filepath=str(p),channel=i+1,frame_start=1)
  track.show_waveform=True;track.sound.use_memory_cache=True
  log('sound',p,track.frame_final_duration)
  assert track.frame_final_duration==7200
 s.render.use_sequencer=False;s.render.use_compositing=True
 s.render.ffmpeg.audio_codec='AAC';s.render.ffmpeg.audio_mixrate=48000;s.render.ffmpeg.audio_bitrate=320
 s.render.ffmpeg.audio_channels='STEREO'
 def insert(n,t):bpy.data.texts.new(n).write(t)
 insert('00  打开须知','''巨龙的黎明    第二集    世界之树下
1—7200 帧，24 fps，4K 横版。时间轴有 95 个镜头标记。
打开时是萨尔接过泥土的场景。按 Shift + 左箭头回到片头，空格播放。
场景右上角可切换显示模式。灯光和骨架默认隐藏，打开大纲视图的眼睛图标和视口叠加层可选取它们。
角色的手指、眼神与表情都有独立骨骼。切换到姿态模式后，在曲线编辑器中按骨骼名查找动作。
萨尔有 67 根骨骼。播放时兜帽由“出场”曲线控制。新段落建议从角色资产库追加他的全身模型和动作。
试用萨尔的另一套造型，在角色库的「14   萨尔」场景中同时关闭「萨尔 · 仪式兜帽」的视口与渲染可见性。
单独的角色库包含五套全身绑定与 34 项动作。各角色与本工程的骨骼命名、比例和基础姿态一致。
序列编辑器有三个已打包的声音通道，分别为对白、配乐与音效。分轨文件另存于“制作资料”。
原生视口展示动作和基础色，Cycles 可预览网格与灯光。片中细发、风动植被、水气、景深、调色及字幕由随附的 Metal 程序处理。
F12 可查看原生材质与光照。复现成片请看“制作资料 / 重渲染 / 用法.md”。
改编自本地分册《巨龙的黎明》楔子〈龙王的职责〉，非官方作品。''')
 insert('01  镜头索引','\n'.join('%04d—%04d   %02d   %s     %s'%(x['first']+1,x['last']+1,i+1,x['name'],x['desc']) for i,x in enumerate(cuts)))
 insert('02  对白时间码',(OUT/'制作资料/02 世界之树下.srt').read_text(encoding='utf-8-sig'))
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='TEXT_EDITOR':area.spaces.active.text=bpy.data.texts['00  打开须知']
 bpy.ops.file.pack_all()
 assert len(bpy.data.sounds)==3
 for snd in bpy.data.sounds:
  assert snd.packed_file
  snd.filepath='//制作资料/音轨/'+Path(snd.filepath).name
  log('packed',snd.name,snd.filepath)
 assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
def produce():
 cuts=json.load(open('sequence.json'))
 assert len(cuts)==95 and cuts[-1]['last']==7199
 s,collections,U=init_scene('02  世界之树下','stage','sequence')
 shoot(s,U,np.array([r['first'] for r in cuts]),[f"{j:02d}   {r['name']}" for j,r in enumerate(cuts,1)])
 pack(s,cuts)
 save(s,'episode34.blend',5642)
if __name__=='__main__':produce()

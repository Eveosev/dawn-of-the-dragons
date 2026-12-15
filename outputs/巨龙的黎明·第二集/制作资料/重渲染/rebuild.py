"""《世界之树下》逐镜或整集重渲染。保留源文件，输出新 MP4。"""
import argparse,gzip,json,os,shutil,struct,subprocess as sp,sys,tempfile
from pathlib import Path
sys.dont_write_bytecode=True
import film_render

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
LIB=ROOT/'角色资产库'
STEMS=HERE.parent/'音轨'
FPS=24
def execute(cmd):
    sp.run(list(map(str,cmd)),check=True)
def resource(filename):
    with gzip.open(HERE/(filename+'.gz'),'rb') as source,open(filename,'xb') as dst:
        shutil.copyfileobj(source,dst)
def titleset(a):
    if a.trial or a.turntable:return
    name='cards.bin' if a.cast else 'clean.bin' if a.clean else 'titles.bin'
    if a.typeset:
        try:
            import titles
        except ImportError as ex:
            raise SystemExit('排字时需要 NumPy、Pillow 和系统字体。') from ex
        if a.cast:titles.cast()
        else:titles.episode(not a.clean)
    else:resource(name)
    with open(name,'rb') as f:
        count=struct.unpack('I',f.read(4))[0]
        for j in range(count):
            start,end,_,_,x,y,w,h=struct.unpack('8i',f.read(32))
            if not 0<=x<x+w<=3840 or not 0<=y<y+h<=2160 or not 0<=start<end:
                raise ValueError('字卡范围异常')
            f.seek(w*h*4,1)
        if f.tell()!=Path(name).stat().st_size:raise ValueError('字卡文件长度异常')
def mux(a,frames,full):
    cmd=['ffmpeg','-nostdin','-v','error','-n','-i','picture.mp4']
    cut=['-ss',f'{a.start/FPS:.12f}','-t',f'{frames/FPS:.12f}']
    if a.trial:
        if not Path('trial.wav').exists(): raise ValueError('缺少单句声音')
        pos=int(Path('trial.offset').read_text())
        audio='[1:a]aresample=48000,'
        if pos>0:audio+=f'adelay={pos*2000}S:all=1,'
        if pos<0:audio+=f'atrim=start_sample={-pos*2000},asetpts=PTS-STARTPTS,'
        audio+=f'apad,atrim=start_sample={a.start*2000}:end_sample={(a.start+frames)*2000},asetpts=PTS-STARTPTS[m]'
        cmd+=['-i','trial.wav','-filter_complex',audio,'-map','0:v','-map','[m]','-metadata','title=世界之树下 · 单句试演']
    elif a.turntable:
        cmd+=['-map','0:v:0','-an','-metadata','title=萨尔 · 造型室']
    elif a.cast:
        cmd+=cut+['-i',HERE/'试镜配乐.flac','-map','0:v:0','-map','1:a:0','-metadata','title=世界之树下 · 五人试镜']
    else:
        for stem in ('01 对白.flac','02 配乐.flac','03 音效.flac'):
            cmd+=cut+['-i',STEMS/stem]
        if full:cmd+=['-f','ffmetadata','-i',HERE/'chapters.ffmeta','-map_metadata','4','-map_chapters','4']
        else:cmd+=['-metadata','title=世界之树下 · 试片']
        cmd+=['-filter_complex','[1:a][2:a][3:a]amix=inputs=3:normalize=0:duration=longest[m]',
              '-map','0:v:0','-map','[m]']
    if not a.turntable:
        cmd+=['-c:a','aac','-ar','48000','-b:a','320k']
        if not a.cast:cmd+=['-metadata:s:a:0','language=zho','-metadata:s:a:0','title=普通话']
    cmd+=['-c:v','copy','-video_track_timescale','24000','-movie_timescale','24000','-movflags','+faststart','finished.mp4']
    execute(cmd)
    data=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json','finished.mp4']))
    streams=data['streams']
    v=next(s for s in streams if s['codec_type']=='video')
    if int(v['nb_frames'])!=frames or v['width']!=a.width or v['height']!=a.width*9//16 or v['r_frame_rate']!='24/1':
        raise ValueError('帧数、画幅或速率异常。')
    if not a.turntable:
        sound=next(s for s in streams if s['codec_type']=='audio')
        if abs(float(sound['duration'])-frames/FPS)>.024:raise ValueError('声音时长异常。')
    os.link('finished.mp4',a.out)

def main():
    p=argparse.ArgumentParser(description='从 Blender 工程渲染正片、单镜头、群像试镜、萨尔造型室或单句试演。')
    p.add_argument('--out',type=Path,required=True,help='一个尚不存在的 .mp4 路径')
    p.add_argument('--project',type=Path,help='使用修改过的工程或另一条对白试演')
    p.add_argument('--blender',default='/Applications/Blender.app/Contents/MacOS/Blender')
    g=p.add_mutually_exclusive_group()
    g.add_argument('--cast',action='store_true',help='五人角色库的 32 秒试镜')
    g.add_argument('--turntable',action='store_true',help='萨尔造型室的 20 秒无声转台')
    g.add_argument('--trial',action='store_true',help='单句对白工程和工程内打包的语音')
    p.add_argument('--clean',action='store_true',help='正片保留地名和片头片尾，去掉对白字幕')
    p.add_argument('--typeset',action='store_true',help='运行 titles.py 排字，读取 allcues.json，需 Pillow、NumPy')
    p.add_argument('--width',type=int,choices=[960,1280,1920,2560,3840],default=3840)
    p.add_argument('--aa',type=int,choices=[1,2,4,8,16],default=16,help='每帧采样数')
    p.add_argument('--shadow',type=int,choices=[2048,3072,4096,6144,7168,8192],help='阴影贴图宽度')
    p.add_argument('--shot',type=int,help='正片 1–95，群像 1–5，萨尔转台 1–4')
    p.add_argument('--start',type=int,default=0,help='起始帧偏移量，0 对应 Blender 的第 1 帧')
    p.add_argument('--count',type=int,help='渲染帧数，默认到片尾')
    a=p.parse_args()
    a.out=a.out.expanduser().absolute()
    if a.out.exists() or a.out.is_symlink() or a.out.suffix.lower()!='.mp4' or not a.out.parent.is_dir():
        p.error('请给出一个未使用的 .mp4 路径并确保父目录存在。')
    a.blender=str(Path(a.blender).expanduser())
    for x in ('ffmpeg','ffprobe','clang++',a.blender):
        if not shutil.which(x):p.error('未找到 '+x)
    if a.cast:base,prefix,filename,cuts='cast','02',LIB/'五人角色.blend','turn.cuts'
    elif a.trial:base,prefix,filename,cuts='trial','03',HERE.parent/'萨尔 · 对白试演.blend',None
    elif a.turntable:base,prefix,filename,cuts='slate','04',LIB/'萨尔 · 造型室.blend','show.cuts'
    else:base,prefix,filename,cuts='master','02',ROOT/'02 世界之树下.blend','episode.cuts'
    project=(a.project or filename).expanduser().resolve()
    if not project.is_file():p.error('未找到 '+str(project))
    if (a.typeset and (a.turntable or a.trial)) or (a.clean and base!='master'):p.error('此模式没有相应的字幕选项。')
    if a.start<0 or (a.count is not None and a.count<1):p.error('请指定有效的帧范围。')
    borders=list(map(int,(HERE/cuts).read_text().split())) if cuts else []
    if a.shot is not None:
        if a.start!=0 or a.count is not None:p.error('镜号与帧范围不能同时指定。')
        if not 1<=a.shot<len(borders):p.error('镜号超出范围。单句试演请按帧范围选择。')
        a.start=borders[a.shot-1];a.count=borders[a.shot]-a.start
    shadow=a.shadow or (8192 if a.width>=2560 else 4096)
    original=Path.cwd()
    print('读取',project,'场景',prefix,flush=True)
    with tempfile.TemporaryDirectory(dir=a.out.parent,prefix='.dawn02-') as d:
        os.chdir(d)
        try:
            Path('geo').mkdir()
            for tag in ['fa','ma','cloth','robes','robes2','grove']:resource('geo/'+tag+'.tx')
            for filename in ('cine.metal','allcues.json'):shutil.copyfile(HERE/filename,filename)
            if cuts:shutil.copyfile(HERE/cuts,cuts)
            titleset(a)
            execute(['clang++','-std=c++17','-fobjc-arc','-O3','-framework','Foundation','-framework','Metal',HERE/'renderer.mm','-o','render'])
            execute([a.blender,'-b','--factory-startup','--disable-autoexec',project,'--python-exit-code','1',
                     '-P',HERE/'export.py','--',base,prefix])
            with open(base+'.anim','rb') as f:n=struct.unpack('I',f.read(4))[0]
            if borders and borders[-1]!=n:raise ValueError('场景帧数与剪辑表不一致。')
            frames=a.count if a.count is not None else n-a.start
            if frames<=0 or a.start+frames>n:p.error('帧范围超出场景。')
            if a.trial:Path('trial.cuts').write_text('0\n%d\n'%n)
            print('渲染第',a.start+1,'至',a.start+frames,'帧',flush=True)
            os.environ['SHUTTER']='0.446'
            film_render.encode(base,'picture.mp4',a.start,frames,a.aa,shadow,a.width,'x264',a.clean,not (a.turntable or a.trial))
            mux(a,frames,frames==n)
        finally:os.chdir(original)
    print('已核对',frames,'帧，文件已保存到',a.out,flush=True)
if __name__=='__main__':main()

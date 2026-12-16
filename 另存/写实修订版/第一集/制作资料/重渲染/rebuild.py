"""第一集重渲染。依靠 Blender 与 Metal 读取场景，输出新 MP4。"""
import argparse
import gzip
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess as sp
import sys
import tempfile
sys.dont_write_bytecode=True
import film_render

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
STEMS=HERE.parent/'音轨'
FPS=24
def toolcheck(name):
    if not shutil.which(name):
        raise SystemExit('找不到 '+name+'，请检查安装位置与 PATH。')
def invoke(args):
    sp.run([str(x) for x in args],check=True)
def prepare_text(cast,clean,typeset):
    if typeset:
        try:
            import titles
        except ImportError as e:
            raise SystemExit('重新排字需要在当前 Python 环境中安装 Pillow 和 numpy。') from e
        if cast:
            titles.cast()
        else:
            titles.episode(not clean)
        return
    name='cards.bin' if cast else 'titles.bin'
    target='clean.bin' if clean else name
    with gzip.open(HERE/(name+'.gz'),'rb') as src, open(target,'wb') as dest:
        total=struct.unpack('I',src.read(4))[0]
        count=14 if clean else total
        assert total==(8 if cast else 56)
        dest.write(struct.pack('I',count))
        for j in range(count):
            block=src.read(32)
            x,y,w,h=struct.unpack('8i',block)[4:]
            if not (0<=x<x+w<=3840 and 0<=y<y+h<=2160):
                raise ValueError('字卡范围异常')
            data=src.read(w*h*4)
            if len(data)!=w*h*4:
                raise ValueError('字卡不完整')
            dest.write(block)
            dest.write(data)

def mux(a,count,full,tracks):
    cast=a.cast
    cmd=['ffmpeg','-nostdin','-v','error','-n','-i','picture.mp4']
    for p in tracks:
        cmd+=['-ss',f'{a.start/FPS:.10f}','-t',f'{count/FPS:.10f}','-i',p]
    if cast:
        cmd+=['-map','0:v:0','-map','1:a:0','-metadata','title=龙族造型室 · 四龙']
    else:
        if full:
            cmd+=['-f','ffmetadata','-i',HERE/'chapters.ffmeta','-map_metadata','4','-map_chapters','4']
        cmd+=['-filter_complex','[1:a][2:a][3:a]amix=inputs=3:normalize=0:duration=longest[m]',
              '-map','0:v:0','-map','[m]','-metadata:s:a:0','language=zho','-metadata:s:a:0','title=普通话']
    cmd+=['-c:v','copy','-c:a','aac','-ar','48000','-b:a','256k' if cast else '320k',
          '-movflags','+faststart','finished.mp4']
    invoke(cmd)
    streams=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams','finished.mp4']))['streams']
    v=next(s for s in streams if s['codec_type']=='video')
    sound=next(s for s in streams if s['codec_type']=='audio')
    if (int(v['nb_frames'])!=count or v['width']!=a.width or
        v['height']!=a.width*9//16 or abs(float(sound['duration'])-count/24)>.024):
        raise ValueError('输出的帧数、画幅或声音时长异常。')
    # Same volume. Fail atomically if another file has appeared at this name.
    os.link('finished.mp4',a.out)

def main():
    par=argparse.ArgumentParser(description='从第一集的 Blender 工程生成全片、单个镜头或造型转台，不覆盖已有文件。')
    par.add_argument('--out',type=Path,required=True,help='新 MP4 路径')
    par.add_argument('--project',type=Path,default=ROOT/'01 独归者.blend',help='可指定改过的第一集工程副本')
    par.add_argument('--blender',default='/Applications/Blender.app/Contents/MacOS/Blender')
    par.add_argument('--cast',action='store_true',help='场景 02 的四龙转台，40 秒')
    par.add_argument('--clean',action='store_true',help='正片不压对白字幕，保留地名和片头片尾')
    par.add_argument('--typeset',action='store_true',help='用 titles.py 和 cues.json 重新排字，需 Pillow 和 NumPy')
    par.add_argument('--width',type=int,choices=[960,1280,1920,2560,3840],default=3840)
    par.add_argument('--aa',type=int,choices=[1,2,4,8],default=8,help='每帧采样数')
    par.add_argument('--shot',type=int,help='只做一个镜头，正片 1–60，转台 1–4')
    par.add_argument('--start',default=0,type=int,help='起始偏移，0 对应 Blender 第 1 帧')
    par.add_argument('--count',type=int,help='要渲染的帧数')
    a=par.parse_args()
    a.out=a.out.expanduser().resolve()
    a.project=a.project.expanduser().resolve()
    a.blender=str(Path(a.blender).expanduser())
    if not a.project.is_file():par.error('找不到工程文件 '+str(a.project))
    if not a.out.parent.is_dir():par.error('输出目录不存在')
    if a.out.exists() or a.out.suffix.lower()!='.mp4':par.error('请指定尚不存在的 .mp4 文件')
    if a.cast and a.clean:par.error('--clean 仅适用正片')
    base='cast' if a.cast else 'master'
    prefix='02' if a.cast else '01'
    cutfile='turn.cuts' if a.cast else 'episode.cuts'
    cuts=list(map(int,(HERE/cutfile).read_text().split()))
    if a.shot is not None:
        if a.start!=0 or a.count is not None:par.error('--shot 不能与 --start/--count 同用')
        if not 1<=a.shot<len(cuts):par.error('镜号超出范围')
        a.start=cuts[a.shot-1]
        a.count=cuts[a.shot]-a.start
    n=cuts[-1]
    count=n-a.start if a.count is None else a.count
    if a.start<0 or count<1 or a.start+count>n:par.error('输出范围超出场景')
    tracks=[HERE/'转台音乐.flac'] if a.cast else [STEMS/f for f in ('01 对白.flac','02 配乐.flac','03 音效.flac')]
    for t in tracks:
        if not t.is_file():par.error('缺失音轨 '+str(t))
    for t in ('ffmpeg','ffprobe','clang++',a.blender):toolcheck(t)
    print('读取',a.project,'场景',prefix,'帧',a.start+1,'至',a.start+count,flush=True)
    original=Path.cwd()
    with tempfile.TemporaryDirectory(dir=a.out.parent,prefix='.dawn-') as path:
        os.chdir(path)
        try:
            for fn in ('cine.metal','cues.json',cutfile):shutil.copyfile(HERE/fn,fn)
            prepare_text(a.cast,a.clean,a.typeset)
            invoke(['clang++','-std=c++17','-fobjc-arc','-O3','-framework','Foundation','-framework','Metal',HERE/'renderer.mm','-o','render'])
            # Read only. Export from the scene's actual time-dependent transforms.
            invoke([a.blender,'-b','--factory-startup','--disable-autoexec',a.project,'--python-exit-code','1',
                    '-P',HERE/'export.py','--',base,prefix])
            with open(base+'.anim','rb') as meta:
                if struct.unpack('I',meta.read(4))[0]!=n:
                    raise ValueError('场景总帧数和剪辑点不一致。请保留原片帧范围。')
            os.environ['SHUTTER']='0.446'
            film_render.encode(base,'picture.mp4',start=a.start,count=count,aa=a.aa,S=6144,w=a.width,codec='x264',clean=a.clean)
            mux(a,count,count==n,tracks)
        finally:
            os.chdir(original)
    print('已核对',count,'帧，文件已保存到',a.out,flush=True)
if __name__=='__main__':
    main()

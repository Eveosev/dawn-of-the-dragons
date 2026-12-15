"""Audit the 48 kHz time line against the original dry WAVs and finished encoded sound."""
from pathlib import Path
import json,re,sys,subprocess as sp
import numpy as np,soundfile as sf
from scipy import signal
r=Path('../stage02')
cue=json.loads((r/'角色资产库/配音设置.json').read_text())['cues']
dry=json.load(open('allcues.json'))
rate=48000
def read(path):
    a,sr=sf.read(path,dtype='float32')
    assert sr==rate and np.isfinite(a).all()
    return a
def wave(path):
    b=sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),'-map','0:a:0','-vn','-f','f32le','-c:a','pcm_f32le','pipe:1'])
    return np.frombuffer(b,'<f4').reshape(-1,2)
def spot(x,y,n=14400):
    # Cross-correlate just the useful part and estimate delays around the known time.
    xc=signal.correlate(x,y,method='fft',mode='full')
    st=len(y)-n-1
    search=xc[st:st+n*2+1];i=int(np.argmax(search))
    norm=float(np.linalg.norm(x)*np.linalg.norm(y))
    if norm<=0.:raise ValueError('silent cue')
    return i-n,float(search[i]/norm)
def checks():
    mf=read('master.wav')
    assert mf.shape==(rate*300,2)
    files=sorted((r/'制作资料/音轨').glob('*.flac'))
    assert len(files)==3
    d=read(files[0])
    c=d.copy()
    for t in files[1:]:c+=read(t)
    print('stems max delta',np.max(np.abs(c-mf)),'peak',abs(mf).max(),flush=True)
    assert abs(c-mf).max()<.000001
    del c,mf
    d=d.mean(1)
    srt=(r/'制作资料/02 世界之树下.srt').read_text(encoding='utf-8-sig').strip()
    rows=re.split(r'\n\s*\n',srt)
    assert len(rows)==len(cue)==len(dry)==58
    def sec(t):
        h,m,sf=t.split(':')
        return int(h)*3600+int(m)*60+float(sf.replace(',','.'))
    srts=[];q=[]
    for n,(c,(a,b,who,text,t),sub) in enumerate(zip(cue,dry,rows),1):
        index,time,*chars=sub.splitlines()
        assert int(index)==c['id']==n and ''.join(chars)==text==c['text'],(n,chars,text)
        l,h=map(sec,time.split(' --> '))
        assert max(abs(l-a),abs(h-b))<.00055 and l<h<=300. and (not srts or l>=srts[-1][1]),(l,h,srts[-1])
        srts.append([l,h]);assert abs(a-c['start'])<1.e-6 and abs(t-c['voice_end'])<1.e-6
        w=read(r/'角色资产库'/c['file'])
        assert abs(len(w)/rate-c['wav_s'])<1.e-6 and (max(abs(w))>.01)
        at=round(c['audio_start']*rate);m=len(w)
        lag,val=spot(d[at:at+m],w,9600)
        q.append([n,lag,round(val,5)])
    print('dry sync',sorted(q,key=lambda x:x[2])[:8], 'lags',sorted(q,key=lambda x:-abs(x[1]))[:6],flush=True)
    Path('cueSync.json').write_text(json.dumps(q))
    assert all(x[1]==0 and x[2]>.90 for x in q)
    return q
def muxed(path,ref='master.wav',start_time=0.):
    y=read(ref)
    raw=wave(path);assert len(raw)>=len(y) and len(raw)-len(y)<1024 and np.isfinite(raw).all()
    data=raw[:len(y)]
    rmse=(np.mean((data-y)**2))**.5
    sig=np.sqrt(np.mean(y*y));snr=20*np.log10(sig/rmse)
    print(path,'decoded samples',len(raw),'SNR',snr,'peak',abs(data).max(),flush=True)
    a=data.mean(1);b=y.mean(1)
    rows=[(i,round((r['audio_start']-start_time)*rate),round((r['voice_end']-start_time)*rate)) for i,r in enumerate(cue,1) if r['audio_start']>=start_time and r['voice_end']*rate<=len(y)+start_time*rate] if len(data)>100*rate else [(i+1,i*rate,(i+1)*rate) for i in range(len(data)//rate)]
    stats=[]
    for n,start,end in rows:
        delay,m=spot(a[start:end],b[start:end],2400)
        stats.append([n,delay,round(m,6)])
    print('corr',sorted(stats,key=lambda x:x[2])[:4],'max offset',max(abs(v[1]) for v in stats),flush=True)
    assert all((x[2]>.985 and abs(x[1])<2) for x in stats)
    assert (abs(data).max()<1. and snr>18.)
    return {'snr':float(snr),'corr':stats,'peak':float(abs(data).max())}
if __name__=='__main__':
    if len(sys.argv)==1:checks()
    else:muxed(*sys.argv[1:])


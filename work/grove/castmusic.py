from orchestra import *
from fire_score import fire
def turn():
 for j,(t,d,c1,c2,arp) in enumerate([
  (0,6,(26,45,50,53,64),(34,41,50,57,62),(74,69,70,65,64,62)),
  (6,6,(29,41,48,57,65),(36,43,48,52,60),(77,72,74,69,67,65)),
  (12,8,(38,50,57,65,69),(29,41,48,57,65),(74,79,77,72)),
  (20,6,(31,43,50,55,58),(33,45,49,52,64),(70,65,67,62,61,57)),
  (26,6,(34,41,50,57,62),(26,45,50,53,62),(74,69,70,65,64,62))]):
  chord(t,t+d*.498,c1,1.343 if j!=2 else .618,'open' if j in (1,4) else 'normal')
  chord(t+d*.492,t+d*.99,c2,1.25 if j!=2 else .758,'chorus' if j==4 else 'normal')
  if j!=2:
   motif(t+.387,.031,.872,arp,style='harp' if j in (1,3) else 'bell')
   hit(t+.022,arp[0]-24,.053,'bowl',-.24,4.99)
   drum(t+.113,c1[0],.094 if j!=4 else .145)
   pulse(t+.07,.375,[c1[1],c1[2],c1[3],c1[2],c1[1],c1[2],c1[3],c1[2],c2[1],c2[2],c2[3],c2[2],c2[1],c2[2],c2[3],c2[2]],.014)
  if j==4:hit(29.02,62,.067,'bowl',.04,4.93)
 n=32*fs
 x=hall(score[:n],3.91,.386)+hall(glints[:n],5.17,.413)+hall(batter[:n],3.87,.38)
 x[12*fs:20*fs]+=fire()[::2]*.779
 x*=envelope(tt(32),.38,1.74)[:,None]
 x=x/max(abs(x).max()/.886,np.sqrt(np.mean(x*x))/.088)
 sf.write('turn.wav',sig.resample_poly(x,2,1,axis=0),fs*2,subtype='PCM_24')
if __name__=='__main__':turn()

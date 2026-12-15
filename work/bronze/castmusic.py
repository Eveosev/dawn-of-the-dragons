from score import *
# 4 variations on the returning hour motif
for j,(c1,c2,arp) in enumerate([
 ((26,45,50,53,64),(34,41,50,57,62),(74,69,70,65,64,62)),
 ((29,41,48,57,65),(36,43,48,52,60),(77,72,74,69,67,65)),
 ((31,43,50,55,58),(33,45,49,52,64),(70,65,67,62,61,57)),
 ((34,41,50,57,62),(38,45,53,57,65),(74,69,70,65,64,62))]):
 t=j*10.
 chord(t,t+4.97,c1,1.3,'open' if j!=2 else 'normal');chord(t+4.97,t+9.92,c2,1.365,'chorus' if j==3 else 'normal')
 motif(t+.536,.031,1.431,arp,style='harp' if j in (1,2) else 'bell')
 hit(t+.022,arp[0]-24,.058,'bowl',-.24,5.69)
 drum(t+.1,c1[0],.142)
 if j!=2:
  pulse(t+.082,.61,[c1[1],c1[2],c1[3],c1[2],c1[1],c1[2],c1[3],c1[2],c2[1],c2[2],c2[3],c2[2],c2[1],c2[2],c2[3],c2[2]],.018)
 if j==3:hit(35.01,62,.061,'bowl',.04,4.93)
n=40*fs
x=hall(score[:n],3.91,.386)+hall(glints[:n],5.17,.413)+hall(batter[:n],3.87,.38)
x*=envelope(tt(40),.38,1.69)[:,None]
x=x/max(abs(x).max()/.738,np.sqrt(np.mean(x*x))/.079)
sf.write('turn.wav',sig.resample_poly(x,2,1,axis=0),fs*2,subtype='PCM_24')

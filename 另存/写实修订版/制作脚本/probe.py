from stage import *
import csv
portraits={int(x[:-1]):x[-1] for x in "2Z 7N 10T 11Z 12N 14T 15N 16N 18Z 22Z 23T 24N 28N 30N 32N 33T 37N 38T 42N 44T 45N 47T 48T 49N 50D 52N 54Z 55N 56Z 59N".split()}
def gaze(c):
 return np.array([.39,(-1 if c=='N' else 1)*.742,.249])
def eye(s,i,c):
 return pt(s.M[i,s.idx[c+'.skull']],gaze(c))
def proj(u,p):
 x,y,z=u[4:7,:3]@(p-u[3,:3])
 return np.array([.5+.28125*x/u[3,3]/z,.5-.5*y/u[3,3]/z,z])
def cues(k):return [r for r in csv.DictReader((root/'管理/全剧对白.csv').open(encoding='utf-8-sig')) if int(r['集别'])==k]
if __name__=='__main__':
 s=Stage(1,sys.argv[1] if len(sys.argv)>1 else 'original')
 print(s.meta['props'],s.bones['N.skull']['parent'])
 for j,c in portraits.items():
  a,b=s.cuts[j-1:j+1];i=(a+b)//2;u=s.U[i]
  x=proj(u,eye(s,i,c))
  jaw=np.linalg.inv(s.M[a:b,s.idx[c+'.skull']])@s.M[a:b,s.idx[c+'.jaw']]
  jaw=R.from_matrix(jaw[:,:3,:3]).as_euler('xyz')[:,1]
  print(f'{j:2}{c}',np.round([*x,u[4,3],jaw.min(),jaw.max()],3), 'jaw',s.names[s.bones[c+'.jaw']['parent']])

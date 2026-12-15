from pathlib import Path
p=Path('renderer.mm');s=p.read_text()
s=s.replace('#include <cmath>','#include <cmath>\n#include <cstring>\n#include <algorithm>')
s=s.replace(' vector<float> un(nu);',''' vector<float> un(nu);
 const char*shutterfile=getenv("FILM_CUTS");
 const int fields=nu+bm*16;
 bool motion=aa>1 && shutterfile;
 const float width=getenv("SHUTTER")?atof(getenv("SHUTTER")):0.446f;
 vector<char> starts(nf+1,0);starts[0]=starts[nf]=1;
 vector<float> prior(fields,0.f),after(fields,0.f),current(fields);
 vector<Buf> split(aa);
 Buf full=transforms;
 if(motion){
  FILE*cuts=fo(shutterfile);int x;while(fscanf(cuts,"%d",&x)==1){if(x>=0&&x<nf)starts[x]=1;}fclose(cuts);
  if(start>0){fseeko(ani,16+((off_t)bm*64+nu*4)*(start-1),SEEK_SET);readbuf(ani,prior.data(),fields*4);}
  readbuf(ani,after.data(),fields*4);
  for(int a=0;a<aa;++a)split[a]=[gpu newBufferWithLength:bm*64 options:MTLResourceStorageModeShared];
 }''')
s=s.replace('  readbuf(ani,un.data(),nu*4);readbuf(ani,transforms.contents,bm*64);','''  transforms=full;
  if(motion){
   current.swap(after);
   if(i+1<nf)readbuf(ani,after.data(),fields*4);
   memcpy(un.data(),current.data(),nu*4);
   memcpy(transforms.contents,current.data()+nu,bm*64);
  }else{
   readbuf(ani,un.data(),nu*4);readbuf(ani,transforms.contents,bm*64);
  }''')
s=s.replace('  for(int a=0;a<aa;a++){\n   un[8]', '''  for(int a=0;a<aa;a++){
   if(motion){
    int order=(aa==8?(int[]){3,6,0,4,7,1,5,2}[a]:aa==4?(int[]){1,3,0,2}[a]:a);
    float delta=((order+.5f)/aa-.5f)*width;
    float amount=fabs(delta);
    if((delta<0.f&&starts[i])||(delta>0.f&&starts[i+1]))amount=0.f;
    auto&neigh=delta<0.f?prior:after;
    transforms=split[a];float*dst=(float*)transforms.contents;
    for(int k=nu;k<fields;k++)dst[k-nu]=current[k]*(1.f-amount)+neigh[k]*amount;
    for(int k=4;k<nu;k++)un[k]=current[k]*(1.f-amount)+neigh[k]*amount;
    un[5]=current[5];un[7]=current[7];
   }
   un[8]''')
s=s.replace('   if(aa==4){','''   if(aa==8){un[8]=(float[]){1,-1,5,-3,-5,-7,3,7}[a]/16.f;un[9]=(float[]){-3,3,1,-5,5,-1,7,-7}[a]/16.f;}
   if(aa==4){''')
s=s.replace('  compute(down,@[acc,h2]);','''  if(motion){for(int k=4;k<nu;k++)un[k]=current[k];prior.swap(current);}
  compute(down,@[acc,h2]);''')
p.write_text(s)
from lens import cuts
Path('episode.cuts').write_text(' '.join(map(str,cuts))+'\n')
Path('turn.cuts').write_text('0 240 480 720 960\n')

#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <stdio.h>
#include <stdlib.h>
#include <cmath>
#include <cstring>
#include <algorithm>
#include <vector>
#include <chrono>
using namespace std;
using Buf=id<MTLBuffer>; using Tex=id<MTLTexture>; using PSO=id<MTLRenderPipelineState>; using Kernel=id<MTLComputePipelineState>;
struct Group{uint32_t mask,start,count,unused;};
static id<MTLDevice> gpu; static id<MTLLibrary> sh;static id<MTLCommandQueue> Q;
static MTLPixelFormat hdr=MTLPixelFormatRGBA16Float,depth=MTLPixelFormatDepth32Float;
static void require(bool valid,NSError*err){if(!valid){NSLog(@"%@",err);exit(2);}}
static Tex texture(MTLPixelFormat f,int w,int h,int usage,bool priv=true){
 auto a=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:f width:w height:h mipmapped:NO];a.usage=MTLTextureUsage(usage);a.storageMode=priv?MTLStorageModePrivate:MTLStorageModeShared;
 auto t=[gpu newTextureWithDescriptor:a];require(t!=nil,nil);return t;
}
static PSO pipeline(NSString* vert,NSString* frag,bool blend=false){
 auto a=[MTLRenderPipelineDescriptor new];a.vertexFunction=[sh newFunctionWithName:vert];a.depthAttachmentPixelFormat=depth;
 if(frag){a.fragmentFunction=[sh newFunctionWithName:frag];a.colorAttachments[0].pixelFormat=hdr;
 if(blend){auto c=a.colorAttachments[0];c.blendingEnabled=YES;c.sourceRGBBlendFactor=MTLBlendFactorOne;c.destinationRGBBlendFactor=MTLBlendFactorOne;c.sourceAlphaBlendFactor=MTLBlendFactorZero;c.destinationAlphaBlendFactor=MTLBlendFactorOne;}}
 NSError* e=nil; auto p=[gpu newRenderPipelineStateWithDescriptor:a error:&e];require(p!=nil,e);return p;
}
static Kernel kernel(NSString* n){NSError *e=nil; auto f=[sh newFunctionWithName:n]; if(!f){NSLog(@"kernel %@",n);exit(2);}auto p=[gpu newComputePipelineStateWithFunction:f error:&e];require(p!=nil,e);return p;}
static id<MTLDepthStencilState> depthState(BOOL write){
 auto ds=[MTLDepthStencilDescriptor new];ds.depthCompareFunction=MTLCompareFunctionLessEqual;ds.depthWriteEnabled=write;return [gpu newDepthStencilStateWithDescriptor:ds];
}
static void readbuf(FILE*f,void*ptr,size_t n){if(fread(ptr,1,n,f)!=n){fprintf(stderr,"Read error\n");exit(1);}}
static Buf readGPU(FILE*f,size_t n){Buf a=[gpu newBufferWithLength:n options:MTLResourceStorageModeShared];readbuf(f,a.contents,n);return a;}
static FILE* fo(const char*p){FILE*f=fopen(p,"rb");if(!f){perror(p);exit(1);}return f;}
struct Card{int start,stop,rise,fall,x,y,w,h;};
struct Printed {uint32_t x,y,width,height; float opacity;};
struct Panel {Card layout;Tex picture;};
static vector<Panel> readPanels(const char *path) {
 vector<Panel> panels;
 if(!path|| !*path)return panels;
 FILE*f=fo(path);
 uint32_t n=0;readbuf(f,&n,4);
 for(int j=0;j<n;j++){
  Card c;readbuf(f,&c,sizeof(c));
  if(c.w<1||c.h<1||c.w>3840||c.h>2160||c.x<0||c.y<0){fprintf(stderr,"Invalid title dimensions\n");exit(2);}
  Tex t=texture(MTLPixelFormatRGBA8Unorm,c.w,c.h,1,false);
  vector<unsigned char> buf((size_t)c.w*c.h*4);readbuf(f,buf.data(),buf.size());
  [t replaceRegion:MTLRegionMake2D(0,0,c.w,c.h) mipmapLevel:0 withBytes:buf.data() bytesPerRow:c.w*4];
  panels.push_back(Panel{c,t});
 }
 fclose(f);return panels;
}
static void compose(id<MTLCommandBuffer> cmd,const vector<Panel>&panels,Kernel stamp, Tex result,int i){
 auto ease=[](float x){x=min(1.f,max(0.f,x));return x*x*(3.f-2.f*x);};
 for(auto& p:panels){
  const Card& c=p.layout;
  if(i<c.start||i>=c.stop)continue;
  float f=(c.rise==0?1.f:ease(float(i-c.start)/float(c.rise)))*(c.fall==0?1.f:ease(float(c.stop-i-1)/float(c.fall)));
  if(f<1e-4f)continue;
  float scale=result.width/3840.f;
  Printed u{unsigned(round(c.x*scale)),unsigned(round(c.y*scale)),unsigned(max(1.f,roundf(c.w*scale))),unsigned(max(1.f,roundf(c.h*scale))),f};
  auto en=[cmd computeCommandEncoder];
  [en setComputePipelineState:stamp];[en setBytes:&u length:sizeof(u) atIndex:0];
  [en setTexture:p.picture atIndex:0];[en setTexture:result atIndex:1];
  [en dispatchThreads:MTLSizeMake(u.width,u.height,1) threadsPerThreadgroup:MTLSizeMake(16,8,1)];[en endEncoding];
 }
}

int main(int argc,char**argv){@autoreleasepool{
 if(argc<5){fprintf(stderr,"./render stage.mesh act.anim width height [ssaa] [shadowres] [start] [count]\n");return 1;}
 gpu=MTLCreateSystemDefaultDevice(); if(!gpu){fprintf(stderr,"Metal unavailable\n");return 1;}Q=[gpu newCommandQueue];
 NSError*e=nil;
 auto src=[NSString stringWithContentsOfFile:@"cine.metal" encoding:NSUTF8StringEncoding error:&e];
 sh=[gpu newLibraryWithSource:src options:nil error:&e]; if(e)NSLog(@"%@",e);require(sh!=nil,e);
 int W=atoi(argv[3]),H=atoi(argv[4]),aa=argc>5?atoi(argv[5]):1,S=argc>6?atoi(argv[6]):2048;
 auto shadow=pipeline(@"shadeVertex",nil),sky=pipeline(@"skyVertex",@"skyFragment"),obj=pipeline(@"geometry",@"material"),glow=pipeline(@"moteVert",@"moteFrag",true);
 auto ds=depthState(YES),dro=depthState(NO);
 auto atlas=[](const char*name){
     FILE* t=fo(name);unsigned size[2];readbuf(t,size,8);
     auto tdesc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm width:size[0] height:size[1] mipmapped:YES];
     tdesc.storageMode=MTLStorageModeShared;tdesc.usage=MTLTextureUsageShaderRead;
     auto tex=[gpu newTextureWithDescriptor:tdesc];size_t total=size[0]*size[1]*4;
     vector<uint8_t> data(total);readbuf(t,data.data(),total);fclose(t);
     [tex replaceRegion:MTLRegionMake2D(0,0,size[0],size[1]) mipmapLevel:0 withBytes:data.data() bytesPerRow:size[0]*4];
     auto cmd=[Q commandBuffer];auto blit=[cmd blitCommandEncoder];[blit generateMipmapsForTexture:tex];[blit endEncoding];[cmd commit];return tex;
  };
  Tex female=atlas("geo/fa.tx"),male=atlas("geo/ma.tx"),fabric=atlas("geo/cloth.tx"),robes=atlas("geo/robes.tx"),robes2=atlas("geo/robes2.tx"),grove=atlas("geo/grove.tx");
  auto panels=readPanels(getenv("FILM_TITLES"));auto stamp=kernel(@"printPanel");
 auto post=kernel(@"develop"),down=kernel(@"shrink"),res=kernel(@"resolve");
 FILE* f=fo(argv[1]);uint32_t d[4];readbuf(f,d,16);
 vector<Group> groups(d[3]);readbuf(f,groups.data(),d[3]*16);
 Buf vertices=readGPU(f,d[0]*96),faces=readGPU(f,d[1]*12);fclose(f);
 FILE* ani=fo(argv[2]);uint32_t an[4];readbuf(ani,an,16);
 int nf=an[0],bm=an[1],nu=an[2],start=argc>7?atoi(argv[7]):0;
 int stop=argc>8?min(nf,start+atoi(argv[8])):nf;
 if(bm!=d[2]){fprintf(stderr,"incompatible transforms %d %d\n",bm,d[2]);return 2;}
 fseeko(ani,16+((off_t)bm*64+nu*4)*start,SEEK_SET);
 Buf transforms=[gpu newBufferWithLength:bm*64 options:MTLResourceStorageModeShared];
 vector<float> un(nu);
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
 }
 Tex sm=texture(depth,S,S,5),depthTex=texture(depth,W,H,5),scene=texture(hdr,W,H,5);
 Tex h2=texture(hdr,W/2,H/2,3),h4=texture(hdr,W/4,H/4,3),h8=texture(hdr,W/8,H/8,3),h16=texture(hdr,W/16,H/16,3),h32=texture(hdr,W/32,H/32,3);
 Tex result=texture(MTLPixelFormatRGBA8Unorm,W,H,3,false),acc=texture(hdr,W,H,3);
 vector<unsigned char> out((size_t)W*H*4);
 auto tic=chrono::steady_clock::now();
 for(int i=start;i<stop;i++){@autoreleasepool{
  transforms=full;
  if(motion){
   current.swap(after);
   if(i+1<nf)readbuf(ani,after.data(),fields*4);
   memcpy(un.data(),current.data(),nu*4);
   memcpy(transforms.contents,current.data()+nu,bm*64);
  }else{
   readbuf(ani,un.data(),nu*4);readbuf(ani,transforms.contents,bm*64);
  }
  auto cmd=[Q commandBuffer];
  un[0]=W;un[1]=H;un[2]=S;
  int mask=round(un[3]);int count=round(un[7]);
  auto renderpass=[&](bool shadows){
   auto pass=[MTLRenderPassDescriptor renderPassDescriptor];
   auto z=pass.depthAttachment;z.texture=shadows?sm:depthTex;z.loadAction=MTLLoadActionClear;z.clearDepth=1;z.storeAction=shadows?MTLStoreActionStore:MTLStoreActionDontCare;
   if(!shadows){auto c=pass.colorAttachments[0];c.texture=scene;c.loadAction=MTLLoadActionClear;c.clearColor=MTLClearColorMake(0,0,0,900);c.storeAction=MTLStoreActionStore;}
   auto r=[cmd renderCommandEncoderWithDescriptor:pass];
   [r setDepthStencilState:ds];[r setRenderPipelineState:shadows?shadow:obj];
   [r setVertexBytes:un.data() length:nu*4 atIndex:0];[r setVertexBuffer:vertices offset:0 atIndex:1];[r setVertexBuffer:transforms offset:0 atIndex:2];
   if(!shadows){[r setFragmentBytes:un.data() length:nu*4 atIndex:0];[r setFragmentTexture:sm atIndex:0];[r setFragmentTexture:female atIndex:1];[r setFragmentTexture:male atIndex:2];[r setFragmentTexture:fabric atIndex:3];[r setFragmentTexture:robes atIndex:4];[r setFragmentTexture:robes2 atIndex:5];[r setFragmentTexture:grove atIndex:6];}
   else [r setDepthBias:.000021 slopeScale:1.33 clamp:.00075];
   for(auto &g:groups)if((g.mask&mask)&&!(shadows&&(g.unused&1))&&g.count){
   unsigned copies=max(1u,g.unused>>8);
   if(copies==16 && g.mask<=16 && un[5]!=10.0f){
      float screen=un[19]*un[15];
      if(screen>1.6f)copies=4;
      else if(screen>.88f)copies=8;
   }
   [r drawIndexedPrimitives:MTLPrimitiveTypeTriangle indexCount:g.count indexType:MTLIndexTypeUInt32 indexBuffer:faces indexBufferOffset:(NSUInteger)g.start*4 instanceCount:copies];}
   if(!shadows){
    [r setDepthStencilState:dro];[r setRenderPipelineState:sky];[r drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
    if(count){[r setRenderPipelineState:glow];[r drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:6 instanceCount:count];}
   }
   [r endEncoding];
  };
  auto compute=[&](Kernel k,NSArray<id<MTLTexture>>* ts){
   auto en=[cmd computeCommandEncoder];[en setComputePipelineState:k];
   [en setBytes:un.data() length:nu*4 atIndex:0];int j=0;for(Tex t in ts) [en setTexture:t atIndex:j++];
   auto t=ts.lastObject;[en dispatchThreads:MTLSizeMake(t.width,t.height,1) threadsPerThreadgroup:MTLSizeMake(16,8,1)];[en endEncoding];
  };
  renderpass(true);
  for(int a=0;a<aa;a++){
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
   un[8]=aa==1?0.f:fmodf(.5f+(a+.5f)*.75487766f,1.f)-.5f;
   un[9]=aa==1?0.f:fmodf(.5f+(a+.5f)*.569840296f,1.f)-.5f;
   if(aa==2){un[8]=un[9]=a?-.25:.25;}
   if(aa==16){
     // Each of sixteen strata spans a unique horizontal, vertical and shutter interval.
     un[8]=(float[]){-5,3,-1,9,-15,13,-3,7,-13,11,1,-11,5,-9,-7,15}[a]/32.f;
     un[9]=(float[]){13,-15,-1,11,-9,-3,-11,3,1,-13,9,15,-5,-7,5,7}[a]/32.f;
   }
   if(aa==8){un[8]=(float[]){1,-1,5,-3,-5,-7,3,7}[a]/16.f;un[9]=(float[]){-3,3,1,-5,5,-1,7,-7}[a]/16.f;}
   if(aa==4){un[8]=(float[]){-.375,.125,-.125,.375}[a];un[9]=(float[]){-.125,-.375,.375,.125}[a];}
   un[10]=a;un[11]=aa;
   renderpass(false);compute(res,@[scene,acc]);
  }
  if(motion){for(int k=4;k<nu;k++)un[k]=current[k];prior.swap(current);}
  compute(down,@[acc,h2]);compute(down,@[h2,h4]);compute(down,@[h4,h8]);compute(down,@[h8,h16]);compute(down,@[h16,h32]);
  compute(post,@[acc,h2,h4,h8,h16,h32,result]);compose(cmd,panels,stamp,result,i);[cmd commit];[cmd waitUntilCompleted];require(!cmd.error,cmd.error);
  [result getBytes:out.data() bytesPerRow:W*4 fromRegion:MTLRegionMake2D(0,0,W,H) mipmapLevel:0];
  if(fwrite(out.data(),1,out.size(),stdout)!=out.size())return 3;
  if(i==start||i%48==47||i==stop-1){auto now=chrono::steady_clock::now();double sec=chrono::duration<double>(now-tic).count();fprintf(stderr,"%d / %d   %.3f sec, %.3f FPS\n",i+1,stop,sec,(i-start+1)/sec);}
 }}
 fclose(ani);return 0;
}}

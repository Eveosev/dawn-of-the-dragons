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

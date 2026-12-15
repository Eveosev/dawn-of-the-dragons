from pathlib import Path
r=Path('rev1/renderer.mm').read_text()
r=r.replace('auto panels=readPanels','''auto atlas=[](const char*name){
     FILE* t=fo(name);unsigned size[2];readbuf(t,size,8);
     auto tdesc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm width:size[0] height:size[1] mipmapped:YES];
     tdesc.storageMode=MTLStorageModeShared;tdesc.usage=MTLTextureUsageShaderRead;
     auto tex=[gpu newTextureWithDescriptor:tdesc];size_t total=size[0]*size[1]*4;
     vector<uint8_t> data(total);readbuf(t,data.data(),total);fclose(t);
     [tex replaceRegion:MTLRegionMake2D(0,0,size[0],size[1]) mipmapLevel:0 withBytes:data.data() bytesPerRow:size[0]*4];
     auto cmd=[Q commandBuffer];auto blit=[cmd blitCommandEncoder];[blit generateMipmapsForTexture:tex];[blit endEncoding];[cmd commit];return tex;
  };
  Tex female=atlas("geo/fa.tx"),male=atlas("geo/ma.tx");
  auto panels=readPanels''').replace('[r setFragmentTexture:sm atIndex:0];','[r setFragmentTexture:sm atIndex:0];[r setFragmentTexture:female atIndex:1];[r setFragmentTexture:male atIndex:2];')
Path('renderer.mm').write_text(r)

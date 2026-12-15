from pathlib import Path
p=Path('renderer.mm')
s=Path('cast_v3.mm').read_text().replace('robes2=atlas("geo/robes2.tx");','robes2=atlas("geo/robes2.tx"),grove=atlas("geo/grove.tx");')
s=s.replace('[r setFragmentTexture:robes2 atIndex:5];','[r setFragmentTexture:robes2 atIndex:5];[r setFragmentTexture:grove atIndex:6];')
s=s.replace('&&g.count)\n   [r drawIndexed', '''&&g.count){
   unsigned copies=max(1u,g.unused>>8);
   if(copies==16 && g.mask<=16 && un[5]!=10.0f){
      float screen=un[19]*un[15];
      if(screen>1.6f)copies=4;
      else if(screen>.88f)copies=8;
   }
   [r drawIndexed''').replace('instanceCount:max(1u,(g.unused>>8))];','instanceCount:copies];}')
p.write_text(s)
p=Path('atlas.py')
s=p.read_text().replace("'robes2']","'robes2','grove']")
p.write_text(s)

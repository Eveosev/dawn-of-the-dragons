from pathlib import Path
s=Path('rev2/renderer.mm').read_text().replace("fabric=atlas(\"geo/cloth.tx\");","fabric=atlas(\"geo/cloth.tx\"),robes=atlas(\"geo/robes.tx\"),robes2=atlas(\"geo/robes2.tx\");").replace('[r setFragmentTexture:fabric atIndex:3];','[r setFragmentTexture:fabric atIndex:3];[r setFragmentTexture:robes atIndex:4];[r setFragmentTexture:robes2 atIndex:5];')
s=s.replace('indexBufferOffset:(NSUInteger)g.start*4];','indexBufferOffset:(NSUInteger)g.start*4 instanceCount:max(1u,(g.unused>>8))];')
Path('renderer.mm').write_text(s)

from pathlib import Path
src=Path('rev1/drape.py').read_text().replace('from costume import hairstyle,brooch','from costume import brooch\nfrom fibre import tresses\nfrom regalia import crests')
src=src[:src.index(' # Brocade insert')]+src[src.index(' # waist cinch'):]
src=src[:src.index(' h0=top+')]+''' from vestments import suit
 suit(g,a,body)
'''+src[src.index('def sleeve('):]
src=src[:src.index(' # dome built')]+''' from vestments import shoulders
 g.bone(arm);L=len(g.v)
 shoulders(g,a,s,sd)
'''+src[src.index(' for d in g.v[L:]:'):]
src=src.replace("(.056 if a.fem else .068)*R","(.052 if a.fem else .066)*R").replace("for i in range(2):\n  t=.557+i*.135","for i in range(int(k not in 'NS')):\n  t=.601+i*.135").replace("  fullmodel(g,A[k]);print(k,g.n,flush=True)","  fullmodel(g,A[k]);print(k,g.n,flush=True)").replace("modelHead(g,a);hairstyle(g,a)","modelHead(g,a);tresses(g,a);crests(g,a)").replace("if k!='S':\n  brP=","if k in 'KA':\n  brP=")
src=src.replace("g.save('wardrobe');bake('wardrobe',24)","g.save('wardrobe');bake('wardrobe',65)")
Path('drape.py').write_text(src)
p=Path('renderer.mm')
s=p.read_text().replace('male=atlas("geo/ma.tx");','male=atlas("geo/ma.tx"),fabric=atlas("geo/cloth.tx");').replace('[r setFragmentTexture:male atIndex:2];','[r setFragmentTexture:male atIndex:2];[r setFragmentTexture:fabric atIndex:3];')
p.write_text(s)

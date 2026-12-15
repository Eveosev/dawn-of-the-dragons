from pathlib import Path
p=Path('renderer.mm');s=p.read_text()
s=s.replace('int main(int argc',Path('stamp.mm').read_text()+'\nint main(int argc')
s=s.replace('auto post=kernel(@"develop")','auto panels=readPanels(getenv("FILM_TITLES"));auto stamp=kernel(@"printPanel");\n auto post=kernel(@"develop")')
s=s.replace('h32,result]);[cmd commit];','h32,result]);compose(cmd,panels,stamp,result,i);[cmd commit];')
p.write_text(s)
p=Path('cine.metal');p.write_text(p.read_text()+'\n'+Path('stamp.msl').read_text())

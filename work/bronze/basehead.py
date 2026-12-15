from pathlib import Path
p=Path('beasts.py');x=Path('../film/beasts.py').read_text()
palette="""pal={
 'R':('9f3228','8d2a23','c86a3d','c28b57','3e171e','371725','a9704e','d89749','51c7a6','9e4735'),
 'N':('ad823e','a57633','c59550','e1c387','3a2418','43463a','c4b999','b89152','56a4bb','cbb991'),
 'T':('a27236','935b2a','bb8c4b','d8b37c','3d241a','4c4636','c7b895','c39451','87bb76','c19465'),
 'Z':('806539','755630','a88750','b1a072','34241a','393c2b','aa9d7b','b7955b','9eb876','ad976a'),
 'D':('323342','302c36','575666','918695','211b26','30273f','616170','938da9','83bad9','3f344f')}
"""
x=x[:x.index('pal={')]+palette+x[x.index('eyes=lambda'):]
x=x[:x.index('def head')]+"from adult import sculpt\ndef head(g,id):\n sculpt(g,id,pal,eyes)\n"
p.write_text(x)

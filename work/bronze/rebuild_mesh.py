import studio,bake,shutil,json
from pathlib import Path
import sys
Q=int(sys.argv[1]) if len(sys.argv)>1 else 72
studio.create()
def finish(key):
 assert json.load(open(key+'.json'))['bones']==json.load(open('../film/'+key+'.json'))['bones']
 shutil.copyfile(key+'.mesh',key+'.original')
 bake.bake(key,Q)
finish('design')
import build
finish('sun')

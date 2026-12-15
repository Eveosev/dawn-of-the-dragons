from people import *
from occlude import bake
import sys
name=sys.argv[1];who=sys.argv[2] if len(sys.argv)>2 else ids
headTests(name,who,4);bake(name,24)

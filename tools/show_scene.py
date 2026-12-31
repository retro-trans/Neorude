import re
from pathlib import Path
import sys
for f in sys.argv[1:]:
 r=Path('work/source/S_'+f+'.raw').read_bytes()
 for m in re.finditer(rb'\x11\x00(..)\0\0([^\0]*)\0',r,re.S):
    if int.from_bytes(m[1],'little')!=(len(m[2])+8)//2:continue
    if not m[2].startswith(b'_'):continue
    s=m[2].decode('cp932')
    print(f+'-'+format(m.start(),'04X'),re.sub(r'(_[a-zA-Z][0-9]*)+','|',s).strip('|'))


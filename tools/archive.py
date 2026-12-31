from pac import *
from collections import Counter
import re,json
report={}
for f in sorted([*Path('work/source').glob('*/*.PAC'),*Path('work/source').glob('*/*.SPA'),Path('work/source/STARTUP.PAC')]):
    k=f.relative_to('work/source').as_posix()
    b=f.read_bytes()
    if b.startswith(b'SUM'):b=b[32:]
    n=struct.unpack_from('<I',b)[0]
    if n>5000:print(k,n);continue
    stats=Counter()
    for index,i in enumerate(struct.unpack_from('<%dI'%n,b,4)):
        l,size=struct.unpack_from('<II',b,i-16)
        typ=struct.unpack_from('<H',b,i+8)[0]
        if l>2000000 or size>len(b):stats['nonstandard']+=1;continue
        try:
            r=decompress(b[i+16:i+16+size])
            if len(r)!=l:raise ValueError()
        except Exception:stats['unparsed']+=1;continue
        stats['tim' if r[:4]==b'\x10\0\0\0' else f'type_{typ}']+=1
        if typ!=1 and re.search(rb'(?:\x82[\xa0-\xf1]){4,}',r):stats['kana_candidates']+=1
    report[k]=stats
    if k.startswith('SCENE') or 'kana_candidates' in stats:print(k,stats)
Path('docs/archive.json').write_text(json.dumps(report,indent=1))


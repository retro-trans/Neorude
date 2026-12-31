from pac import *
import re
for f in sorted(Path('work/source/SCENE').glob('*.PAC')):
 b=f.read_bytes()
 for idx,i in enumerate(struct.unpack_from('<%dI'%struct.unpack_from('<I',b)[0],b,4)):
    if b[i+8]!=2:continue
    size=struct.unpack_from('<I',b,i-12)[0]
    r=decompress(b[i+16:i+16+size])
    Path('work/source/'+f.stem+'.raw').write_bytes(r)
    m=list(re.finditer(rb'(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]){4,}',r))
    print(f.stem,idx,len(r),size,len(m),r[:16].hex(),m[0][0][:18].decode('cp932','replace') if m else '')

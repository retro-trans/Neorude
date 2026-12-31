from disc import *
from collections import Counter
with src.open('rb') as f:
 for k,(l,n) in files(f).items():
    if k.endswith(('.STR','.XDM')):
        f.seek(l*2352)
        b=f.read(n//2048*2352)
        print(k,Counter(b[i+16:i+20].hex() for i in range(0,len(b),2352)).most_common(6))

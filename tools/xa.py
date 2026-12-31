from disc import *
import subprocess
from collections import defaultdict
dest=Path('work/source/xa')
dest.mkdir(exist_ok=True)
with src.open('rb') as f:
 for k,(l,n) in files(f).items():
    if not k.startswith('/XDM/SCENE'):continue
    channels=defaultdict(bytearray)
    f.seek(l*2352)
    for i in range(n//2048):
        b=f.read(2352)
        if b[18]&4:channels[b[17]].extend(b)
    for ch,b in channels.items():
        name=dest/(Path(k).stem+'-'+str(ch)+'.wav')
        subprocess.run(['ffmpeg','-v','error','-y','-f','psxstr','-i','pipe:','-ac','1','-ar','16000',name],input=b,check=True)
        print(name,len(b)//2352)

from disc import *
import subprocess
with src.open('rb') as f:
 for k,(l,n) in files(f).items():
    if not k.endswith('.STR'):continue
    f.seek(l*2352)
    dest=Path('work/source/'+Path(k).stem)
    dest.with_suffix('.str').write_bytes(f.read(n//2048*2352))
    subprocess.run(['ffmpeg','-v','error','-y','-f','psxstr','-i',dest.with_suffix('.str'),'-an','-vf','fps=1,scale=160:-1,tile=5x7','-frames:v','1',dest.with_suffix('.jpg')])

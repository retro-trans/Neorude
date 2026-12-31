from package import *
import subprocess,sys
delta=target.with_suffix('.xdelta')
test=root/'reapplied.bin'
x=sys.argv[1] if len(sys.argv)>1 else 'xdelta3'
subprocess.run([x,'-f','-e','-s',src,target,delta],check=True)
subprocess.run([x,'-f','-d','-s',src,delta,test],check=True)
def sha(f):
    with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
assert sha(test)==sha(target)
test.unlink()
print(sha(target),delta.stat().st_size)

import subprocess
from strmovie import *
def video(name):
    return subprocess.check_output(['ffmpeg','-v','error','-f','psxstr','-i',root/name,'-an','-vf','crop=512:192:0:0','-pix_fmt','yuvj420p','-f','rawvideo','-'])
assert video('NR_OP2A.str')==video('test.str')
print('Top 192 lines identical')

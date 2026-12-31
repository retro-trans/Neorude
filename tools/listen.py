from pathlib import Path
import subprocess
from faster_whisper import WhisperModel
model=WhisperModel('small',device='cpu',compute_type='int8',local_files_only=True,cpu_threads=4)
for f in Path('work/source').glob('*.str'):
    wav=f.with_suffix('.wav')
    subprocess.run(['ffmpeg','-loglevel','error','-y','-f','psxstr','-i',f,'-vn','-ar','16000',wav],check=True)
    seg,info=model.transcribe(str(wav),language='ja',beam_size=2,vad_filter=True)
    print(f.stem,info.duration,[(s.start,s.end,s.text[:18]) for s in seg],flush=True)

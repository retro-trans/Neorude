from faster_whisper.audio import decode_audio
from faster_whisper.vad import get_speech_timestamps,VadOptions
from pathlib import Path
import json
result={}
for f in Path('work/source/xa').glob('*.wav'):
 a=decode_audio(str(f))
 ts=get_speech_timestamps(a,VadOptions(threshold=.45,min_speech_duration_ms=200,min_silence_duration_ms=450))
 print(f.name,len(a)//16000,len(ts),sum(t['end']-t['start'] for t in ts)//16000,flush=True)
 result[f.name]=ts
Path('work/source/xa/voice.json').write_text(json.dumps(result))

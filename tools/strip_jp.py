"""Keep Japanese script out of the English exports. Current records are authored directly as English JSON."""
import json,re
from pathlib import Path
def export(f):
    data=json.loads(f.read_text(encoding='utf-8-sig'))
    def clean(v):
        if isinstance(v,dict):return {k:clean(s) for k,s in v.items() if k not in ('jp','ja','source_jp')}
        if isinstance(v,list):return [clean(s) for s in v]
        return v
    obj=clean(data)
    rendered=json.dumps(obj,ensure_ascii=False,indent=1)
    if re.search(r'[\u3000-\u30ff\u3400-\u9fff\uff61-\uff9f]',rendered):raise ValueError(f)
    if f.name.endswith('.en.json'):
        if data!=obj:raise ValueError(f)
    else:
        dest=f.with_suffix('.en.json')
        if dest.exists() and json.loads(dest.read_text())!=obj:raise FileExistsError(dest)
        dest.write_text(rendered,encoding='utf8')
if __name__=='__main__':
    for f in Path('work/translation/en').glob('*.json'):export(f)

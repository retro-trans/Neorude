from disc import *
import re,struct,collections
BASE=0x8000f800
root=Path('work/source')
exe=(root/'SLPS_008.23').read_bytes()
def pointers(data,base):
    refs=collections.defaultdict(list)
    for j,(v,) in enumerate(struct.iter_unpack('<I',data)):
        if base<=v<base+len(data):refs[v-base].append(j*4)
    return refs
refs=pointers(exe,BASE)
def records():
    for i in sorted(refs):
        if i<0x89000:continue
        end=exe.find(b'\0',i+2)
        raw=exe[i+2:end]
        if not re.fullmatch(rb'(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|\^.|\n)+',raw):continue
        try:s=raw.decode('cp932')
        except UnicodeError:continue
        if not s.strip():continue
        yield i,dict(id=f'EXE-{i:05X}',jp=s,header=exe[i:i+2].hex(),refs=refs[i],sha=hashlib.sha256(exe[i:end+1]).hexdigest())
rows=dict(records())
def raw(i):return exe[i:exe.index(0,i+2)+1]
if __name__=='__main__':
    (root/'records.json').write_text(json.dumps(list(rows.values()),ensure_ascii=False,indent=1),encoding='utf8')
    print(len(rows),collections.Counter(v['header'] for v in rows.values()).most_common(8))


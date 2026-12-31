from overlay import *
from area import apply_area
items=json.loads(Path('work/translation/en/items.en.json').read_text())
bank=area[0x1938:0x30cf]
def inventory_patch(f):
    src=f.read_bytes()
    out=overlay() if f.stem=='AREA0' else bytearray(src)
    start=src.index(bank)
    ps=pointers(src,AREA_BASE)
    pos=start
    results={}
    for key,s in reversed(list(items.items())):
        old=start+int(key,16)-0x1938
        if key in ['0504','0538']:
            off=int(key,16)
            old=src.index(area[off:area.index(0,off)+1])
        assert ps[old],(key,f)
        try:buf=encode(s)
        except Exception as e:raise ValueError(key,s) from e
        if b'\x0a' in src[old:src.index(0,old)]:buf=buf.replace(bytes.fromhex('8197'),b'\x0a')
        out[pos:pos+len(buf)+1]=buf+b'\0'
        for ref in ps[old]:struct.pack_into('<I',out,ref,AREA_BASE+pos)
        results[f'{f.stem}-{old:04X}']=(pos,buf)
        pos+=len(buf)+1
    assert pos<=start+len(bank),pos-start
    results.update(apply_area(src,out,f.stem,pos,start+len(bank)))
    return '/OVR/'+f.name,src,out,results
if __name__=='__main__':
    for f in (root/'OVR').glob('AREA*'):inventory_patch(f)


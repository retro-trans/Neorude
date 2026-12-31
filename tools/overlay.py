from build import *
AREA_BASE=0x800ce444
area=(root/'OVR/AREA0.OVR').read_bytes()
def overlay():
    out=bytearray(area)
    data=json.loads(Path('work/translation/en/area0.en.json').read_text())
    jobs={}
    for key,s in data.items():
        i=int(key.split('-')[1],16)
        if i==0xa5c:
            buf=encode(s)
            assert len(buf)<=area.index(0,i)-i
            out[i:i+len(buf)+1]=buf+b'\0'
            continue
        addr=struct.pack('<I',0x24420000|((AREA_BASE+i)&65535))
        assert area.count(addr)==1
        p=area.index(addr)
        jobs[i]=(p,encode(s)+b'\0')
    slots=[[0x97c,0xa5c],[0xafc,0xbd8]]
    for i,(p,b) in sorted(jobs.items(),key=lambda x:-len(x[1][1])):
        opts=[r for r in slots if r[0]+len(b)<=r[1]]
        assert opts,(hex(i),len(b),slots)
        r=min(opts,key=lambda r:(r[0]==i,r[1]-r[0]))
        j=r[0]
        out[j:j+len(b)]=b
        struct.pack_into('<H',out,p,(AREA_BASE+j)&65535)
        r[0]+=len(b)
    return out
if __name__=='__main__':overlay()

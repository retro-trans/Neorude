from graphics import textures,graphics,paths,setcard
from vwf import *
translations=json.loads(Path('work/translation/en/tutorial.en.json').read_text())
translations.update(json.loads(Path('work/translation/en/exe.en.json').read_text()))
bitmap=font()
def line(t,tracking=0,spaces=None):
    # The renderer replays one prior pair. Defer only glyphs that
    # would spill past that extra cell, then flush the final carry.
    # The first code can never need a pad, so one there flags extra tracking.
    b=bytearray([PAD+16] if tracking else [])
    x=0
    for pos,c in enumerate(t):
        i=letters.index(c)
        if spaces and pos in spaces:
            assert c==' '
            i=PAD+1+SPACE_STEPS.index(spaces[pos])
        step=bitmap[i*12]+tracking
        while x+step-1-tracking>16*(len(b)//2+2):
            b.append(PAD+16)
        b.append(i+16)
        x+=step
    if len(b)%2:b.append(PAD+16)
    while x-1-tracking>len(b)*8:b.extend([PAD+16]*2)
    if b:b[1]|=128
    return b

def encode(s):
    icon=b''
    if s.startswith('^'):
        icon=s[:2].encode()+bytes.fromhex('81408140')
        s=s[2:]
    lines=[]
    t=''
    for word in s.split():
        nxt=(t+' '+word).strip()
        if len(line(nxt))+(4 if icon and not lines else 0)>32:
            lines.append(line(t))
            t=word
        else:t=nxt
    lines.append(line(t))
    assert len(lines)<=3 and max(map(len,lines))<=32,(s,lines)
    return icon+bytes.fromhex('8197').join(lines)
def extras():
    data=json.loads(Path('work/translation/en/text.en.json').read_text())
    for k,t in data.items():
        i=int(k[5:],16)
        j=exe.index(0,i)
        src=exe[i:j]
        ctrl=src.startswith(bytes.fromhex('81408140'))
        b=encode(('^X' if ctrl else '')+t)
        if ctrl:b=b[2:]
        if i==0x3cba:
            assert exe[i-2:i]==b'%s' and b'%' not in b

        if len(b)>len(src):print('over',k,len(b),len(src),t)
        yield k,i,src,b
def build():
    out=bytearray(exe)
    jobs={}
    for key,s in translations.items():
        i=int(key[4:],16)
        assert re.findall(r'\^.',s)==re.findall(r'\^.',rows[i]['jp'])
        jobs[i]=raw(i)[:2]+encode(s)+b'\0'
    holes=[]
    mapping={}
    def free(i):
        holes.append((i,i+len(raw(i))))
    for i in jobs:free(i)
    first={}
    for i,v in rows.items():
        if i in jobs or v['header']!='0000' or len(raw(i))<9:continue
        b=raw(i)
        if b in first:
            mapping[i]=first[b]
            free(i)
        elif FONT<=i<0xa13de:
            jobs[i]=b
            free(i)
        else:first[b]=i
    for i in [0x9fb33,0x9fb58,0x9fba3]:free(i)
    blocks=[]
    for i,j in sorted(holes):
        if blocks and blocks[-1][1]==i:blocks[-1][1]=j
        else:blocks.append([i,j])
    print([(hex(i),hex(j)) for i,j in blocks if i<0xa1400 and j>0x9fa00])
    print('space',sum(j-i for i,j in blocks),'needed',sum(map(len,jobs.values()))+len(bitmap)+CODE_SIZE+192)
    for l,h in [(CODE,CODE+CODE_SIZE),(FONT,FONT+len(bitmap)),(0x9fb33,0x9fbf4)]:
        block=next(b for b in blocks if b[0]<=l and b[1]>=h)
        blocks.remove(block)
        blocks.extend([[block[0],l],[h,block[1]]])
    existing={}
    for i,s in sorted(jobs.items(),key=lambda x:-len(x[1])):
        if s in existing:
            mapping[i]=existing[s]
            continue
        opts=[b for b in blocks if b[1]-b[0]>=len(s)]
        assert opts,(hex(i),len(s),sum(j-i for i,j in blocks))
        b=min(opts,key=lambda b:(b[0]==i,b[1]-b[0]))
        mapping[i]=existing[s]=b[0]
        out[b[0]:b[0]+len(s)]=s
        b[0]+=len(s)
    for i,j in mapping.items():
        for p in refs[i]:struct.pack_into('<I',out,p,BASE+j)
    for i,j in zip([0x9fb33,0x9fb58,0x9fba3],[0x9e64d,0x9e672,0x9e6bd]):
        assert raw(i)==raw(j)
        for p in refs[i]:struct.pack_into("<I",out,p,BASE+mapping[j])
    for k,i,src,b in extras():
        assert len(b)<=len(src) and out[i:i+len(src)]==src,k
        out[i:i+len(src)]=b.ljust(len(src),b'\0')
    from ui import setconfig
    setconfig(out)
    setcard(out)
    renderer(out)
    for i,j in mapping.items():
        s=jobs.get(i,raw(i))
        assert out[j:j+len(s)]==s
    Path('work/source/map.json').write_text(json.dumps({hex(i):hex(j) for i,j in mapping.items()},indent=1))
    return out
if __name__=='__main__':build()




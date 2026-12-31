from build import *
from pac import compress,decompress
dialog=json.loads(Path('work/translation/en/scenes.en.json').read_text())
ctrl=re.compile(r'((?:_[a-zA-Z][0-9]*)+)')
def layout(runs,allow_tracking=True):
    # The first 256-texel quad ends at x+255, exclusive. Keep that
    # column in whitespace. Only vary word spaces before the seam.
    for tracking in ((1,0) if allow_tracking else (0,)):
        # At each timed segment retain the least added space for each
        # possible end cell. A later segment can start on the second quad.
        states={0:(0,[])}
        for t in runs:
            options={}
            for start,(cost,row) in states.items():
                seam=255-start*16
                x=0
                gaps=[]
                for j,c in enumerate(t):
                    if c==' ' and x<seam:gaps.append(j)
                    x+=bitmap[letters.index(c)*12]+tracking
                for delta in range(-2*len(gaps),5*len(gaps)+1):
                    q,r=divmod(delta,len(gaps) or 1)
                    spaces={j:4+q+(i<r) for i,j in enumerate(gaps) if q+(i<r)}
                    x=0
                    for j,c in enumerate(t):
                        step=spaces.get(j,bitmap[letters.index(c)*12])
                        if c!=' ' and x<=seam<x+step-1:break
                        x+=step+tracking
                    else:
                        buf=line(t,tracking,spaces)
                        end=start+len(buf)//2
                        score=cost+(delta if delta>=0 else -2*delta)
                        if end<=20 and (end not in options or score<options[end][0]):
                            options[end]=(score,row+[(buf,tracking,spaces)])
            # If a pause falls just before the seam, a blank cell can
            # put the next word at column 256 without splitting its letters.
            if 16 not in options:
                for end in (15,14):
                    if end in options:
                        cost,row=options[end]
                        buf,mode,gaps=row[-1]
                        blank=bytes([PAD+16])*2*(16-end)
                        options[16]=(cost+32,row[:-1]+[(buf+blank,mode,gaps)])
                        break
            states=options
        if states:return min(states.values(),key=lambda option:option[0])[1]
    raise ValueError(runs)

def translate(r,name,allow_tracking=True):
    subs={}
    for m in re.finditer(rb'\x11\x00(..)\0\0(_[^\0]*)\0',r,re.S):
        if int.from_bytes(m[1],'little')!=(len(m[2])+8)//2:continue
        i=m.start()
        k=name+'-'+format(i,'04X')
        parts=ctrl.split(m[2].decode('cp932'))
        if not any(parts[::2]):continue
        targets=iter(dialog[k].split('|'))
        text=b''
        group=[]
        for p,v in enumerate(parts):
            if p%2:
                group.append(v.encode())
            elif v:
                group.append(next(targets))
            if (p%2 and '_R' in v) or p==len(parts)-1:
                # Preserve timed segments and choose spacing for the whole row.
                encoded=layout([t for t in group if isinstance(t,str)],allow_tracking)
                runs=iter(buf for buf,_,_ in encoded)
                for t in group:
                    text+=next(runs) if isinstance(t,str) else t
                group=[]
        assert next(targets,None)==None
        old=(len(m[2])+8)//2*2
        size=(len(text)+8)//2*2
        subs[i]=(old,struct.pack('<HHH',17,size//2,0)+text+b'\0'+b'\xcd'*(size-7-len(text)))
    def u(i):return struct.unpack_from('<I',r,i)[0]
    pointers=[]
    for i in range(80,80+4*u(8),4):
        j=u(i)
        assert j+72==u(j+4)
        pointers.extend([i,j+4,j+32])
        pointers.extend(range(j+72,j+72+u(j)*4,4))
        namepos=u(j+32)
        speakers=json.loads(Path('work/glossary/en.json').read_text(encoding='utf8'))['speakers']
        active=set(int(x) for x in re.findall(rb'_[aA](\d\d)',r[j:namepos]))
        if active:
            names=r[namepos:].split(b'\0')[:u(j)]
            orig=sum(len(x)+1 for x in names)
            for index in active:
                jp=names[index].decode('cp932')
                names[index]=encode(speakers[jp])
            rep=b'\0'.join(names)+b'\0'
            subs[namepos]=(orig,rep+b'\0'*((orig-len(rep))%4))
    a=bytearray(r)
    def newpos(x):
        return x+sum(len(b)-l for i,(l,b) in subs.items() if i<x)
    # Keep each object stream aligned after editing the halfword commands.
    for p in sorted(set(u(i) for i in pointers)):
        if newpos(p)%4!=p%4:
            i=max(i for i in subs if i<p)
            old,b=subs[i]
            subs[i]=(old,b[:2]+struct.pack('<H',len(b)//2+1)+b[4:]+b'\0\0')
    for i in pointers:
        struct.pack_into('<I',a,i,newpos(u(i)))
    for i,(l,b) in sorted(subs.items(),reverse=True):
        a[i:i+l]=b
    return a
def scene(f):
    b=f.read_bytes()
    for i in struct.unpack_from('<%dI'%struct.unpack_from('<I',b)[0],b,4):
        if b[i+8]!=2:continue
        l,size=struct.unpack_from('<II',b,i-16)
        r=decompress(b[i+16:i+16+size])
        new=translate(r,f.stem[2:])
        payload=compress(new,True)
        if r==new:return
        if len(payload)>size:
            # Keep the same wide glyphs and drop optional letter spacing.
            new=translate(r,f.stem[2:],False)
            payload=compress(new,True)
        assert len(payload)<=size
        out=bytearray(b)
        struct.pack_into('<II',out,i-16,len(new),len(payload))
        out[i+16:i+16+size]=payload.ljust(size,b'\0')
        assert decompress(out[i+16:i+16+len(payload)])==new
        return '/SCENE/'+f.name,b,out
samples=json.loads(Path('work/translation/en/choices.en.json').read_text())
def scenes():
    for f in sorted((root/'SCENE').glob('*.PAC')):
        x=scene(f)
        if x:yield x
    b=(root/'OVR/SCENE.OVR').read_bytes()
    out=bytearray(b)
    for k,t in samples.items():
        start=int(k[6:],16)
        data=encode(t)+b'\0'
        assert len(data)<=20 and not any(b[b.index(0,start):start+len(data)])
        out[start:start+len(data)]=data
    # Scene dialogue uses underscore commands. No star or percent tokens in these records.
    classifier=asm(f"""lbu $v0,0($a0)
    ori $a1,$zero,1
    addiu $v1,$v0,-16
    sltiu $v1,$v1,{COUNT}
    bnez $v1,done
    srl $v1,$v0,4
    sltiu $v0,$v1,8
    bnez $v0,special
    ori $a1,$zero,2
    sltiu $v0,$v1,10
    bnez $v0,double
    sltiu $v0,$v1,14
    bnez $v0,special
    nop
double:
    ori $a1,$zero,1
special:
    lbu $a0,0($a0)
    ori $v0,$zero,95
    bne $a0,$v0,done
    nop
    ori $a1,$zero,4
done:
    jr $ra
    move $v0,$a1""",0x5948+0x800ce444-BASE)
    assert len(classifier)<=0x59b4-0x5948
    out[0x5948:0x5948+len(classifier)]=classifier
    assert b[0x44c0:0x44c4].hex()=='03004224'
    out[0x44c0]=2
    yield '/OVR/SCENE.OVR',b,out
if __name__=='__main__':
    for k,b,o in scenes():print(k,len(b),len(o))



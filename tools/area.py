from build import *
def apply_area(src,out,name,start,end):
    path=Path('work/translation/en/'+name.lower()+'.en.json')
    if name=='AREA0' or not path.exists():return {}
    if name in ('AREA2A','AREA2B','AREA4A','AREA4B'):
        from room import room
        return room(src,out,name,start,end,json.loads(path.read_text()))
    jobs=[]
    details={}
    for key,s in json.loads(path.read_text()).items():
        i=int(key,16)
        if s.startswith('^!'):
            i-=4
            assert src[i:i+4]==s[:4].encode()
            b=s[:4].encode()+bytes.fromhex('81408140')+encode(s[4:])
        else:b=encode(s)
        imm=(0xe444+i)&65535
        refs=[m.start() for m in re.finditer(re.escape(struct.pack('<H',imm)),src) if m.start()%4==0 and src[m.start()+3]==0x24]
        if name=='AREA1A' and key=='3348':
            assert not refs and len(b)<=src.index(0,i)-i
            out[i:i+len(b)+1]=b+b'\0'
            details[name+'-'+key]=(i,b)
            continue
        assert refs,key
        for p in refs:
            assert src[p-4:p-2]==b'\x0d\x80' and src[p-1]==0x3c,(key,hex(p),src[p-12:p+4].hex())
        j=src.index(0,i)+1
        while j%4 and not src[j]:j+=1
        jobs.append((i,j,refs,b+b'\0',key))
    free=[[start,end]]
    for i,j,*_ in sorted(jobs):
        if free[-1][1]==i:free[-1][1]=j
        else:free.append([i,j])
    for i,j,refs,b,key in sorted(jobs,key=lambda rec:-len(rec[3])):
        opts=[x for x in free if x[1]-x[0]>=len(b)]
        assert opts,(key,len(b),sum(y-x for x,y in free))
        x=min(opts,key=lambda x:(x[0]==i,x[1]-x[0]))
        pos=x[0]
        assert ((0x800ce444+pos+32768)>>16)==0x800d
        for p in refs:struct.pack_into('<H',out,p,(0xe444+pos)&65535)
        out[pos:pos+len(b)]=b
        x[0]+=len(b)
        details[name+'-'+key]=(pos,b[:-1])
    return details



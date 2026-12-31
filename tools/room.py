from build import *
def room(src,out,name,start,end,data):
    base=0x800ce444
    ps=pointers(src,base)
    jobs=[]
    details={}
    for key,t in data.items():
        i=int(key.split('-')[1],16)
        j=src.index(0,i)+1
        control=src[i-4:i] if src[i-4:i-2]==b'^!' else b''
        h=i-len(control)-2
        refs=ps.get(h,[])
        try:
            text=encode(('^X' if control else '')+t)
            if control:text=control+text[2:]
        except Exception:
            print('layout',key,t)
            raise
        header=src[h:h+2]
        if header!=bytes(2):
            lines=text.split(bytes.fromhex('8197'))
            header=bytes([max(map(len,lines))//2,len(lines)])
        if not refs:
            n=i-len(control)
            capacity=j-n
            if len(text)>=capacity:
                raise ValueError((key,len(text),capacity-1))
            if src[h+1] in [1,2,3] and 0<src[h]<=16 and (name!='AREA2A' or i>=0x3300) and (name!='AREA2B' or i>=0x3000):
                out[h:h+2]=header
            out[n:j]=text.ljust(capacity,b'\0')
            details[key]=(n,text)
            continue
        jobs.append((h,j,refs,header+text+b'\0',key))
    holes=[[start,end]]
    for i,j,*_ in sorted(jobs):
        if holes[-1][1]==i:holes[-1][1]=j
        else:holes.append([i,j])
    seen={}
    for i,j,refs,b,key in sorted(jobs,key=lambda x:-len(x[3])):
        if b not in seen:
            fits=[x for x in holes if x[1]-x[0]>=len(b)]
            assert fits,(key,len(b),sum(y-x for x,y in holes))
            slot=min(fits,key=lambda x:x[1]-x[0])
            pos=seen[b]=slot[0]
            out[pos:pos+len(b)]=b
            slot[0]+=len(b)
        pos=seen[b]
        for ref in refs:struct.pack_into('<I',out,ref,base+pos)
        details[key]=(pos,b[:-1])
    for k,(i,b) in details.items():assert out[i:i+len(b)]==b,k
    return details

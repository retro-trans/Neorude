from fusion import fusion,line_mask,dialogue_glyph
import json,struct
from pathlib import Path
from PIL import Image,ImageDraw
from pac import compress,decompress
graphics=json.loads(Path('work/translation/en/graphics.en.json').read_text())
paths={'CARD':'CARD/CARD.SPA','ENDING':'ENDING/ENDING.SPA','MOJI':'BADEND/MOJI.PAC'}
def cardmap():
    widths=[12,4,4,1,3,3,5,14,3,5,3,8,3,3,3,5,2,3,4,4,4,3,5,5,3,1,3,13,3,2,4,6,1,3]
    widths=[min(n,max(1,(line_mask(t,dialogue_glyph).width+15)//16)) for n,t in zip(widths,graphics["CARD"]["2"])]
    slots=[0,0,0,10,0,0,0,0]
    for i in sorted(range(34),key=lambda x:-widths[x]):
        if i in (14,31):continue
        label=graphics['CARD']['2'][i]
        w=widths[i]
        y=min((k for k,n in enumerate(slots) if n+w<=16),key=lambda k:16-slots[k]-w)
        yield i,slots[y]*16,y*16,w
        slots[y]+=w
def setcard(out):
    for i,x,y,w in cardmap():
        for off,n in zip([0x97d58,0x97de0,0x97e68],[x,y,w]):struct.pack_into('<I',out,off+4*i,n)
def paint(r,name,idx,s):
    w,h=struct.unpack_from('<HH',r,60)
    w*=4
    bg,fg=(0,1) if name=='MOJI' else (15,0)
    im=Image.new('L',(w,h),bg)
    draw=ImageDraw.Draw(im)
    draw.fontmode='1'
    def put(x,y,width,label):
        if not label:return
        if name=='CARD':
            mask=line_mask(label,dialogue_glyph)
            if mask.width>width:
                mask=mask.resize((width,11),Image.Resampling.NEAREST)
            im.paste(fg,(x,y+3,x+mask.width,y+14),mask)
            return
        mask=line_mask(label)
        if mask.width<=width-2:
            im.paste(fg,(x+1,y+3,x+1+mask.width,y+14),mask)
            return
        for size in (12,10,8):
            font=fusion(size)
            if font.getlength(label)<=width-2:break
        else:raise ValueError(label)
        draw.text((x+1,y+8),label,font=font,fill=fg,anchor='lm')
    if name=='CARD':
        if idx==2:
            for i,x,y,n in cardmap():put(x,y,n*16,s[i])
            rect=(0,48,160,64)
        else:
            put(80,0,48,s.splitlines()[0])
            put(0,16,96,graphics['CARD']['2'][31])
            rect=(0,0,80,16)
        for y in range(rect[1],rect[3]):
            for x in range(rect[0],rect[2]):im.putpixel((x,y),(r[64+(y*w+x)//2]>>(4*(x%2)))&15)
    else:
        for j,t in enumerate(s.splitlines()):put(0,j*16,w,t)
    im.point(lambda x:255 if x==fg else 0).save('work/source/'+name+str(idx)+'-en.png')
    p=im.tobytes()
    r[64:]=bytes(x+16*y for x,y in zip(p[::2],p[1::2]))
def textures():
    for name,path in paths.items():
        orig=Path('work/source',path).read_bytes()
        b=bytearray(orig)
        base=32 if b.startswith(b'SUM') else 0
        for key,s in graphics[name].items():
            idx=int(key)
            i=base+struct.unpack_from('<I',b,base+4+idx*4)[0]
            length,size=struct.unpack_from('<II',b,i-16)
            raw=decompress(b[i+16:i+16+size])
            assert length==len(raw)
            paint(raw,name,idx,s)
            payload=compress(raw)
            assert len(payload)<=size and decompress(payload)==raw,(name,idx,len(payload),size)
            struct.pack_into('<I',b,i-12,len(payload))
            b[i+16:i+16+size]=payload.ljust(size,b'\0')
        if base:struct.pack_into('<I',b,4,sum(x for x, in struct.iter_unpack('<I',b[32:]))&0xffffffff)
        yield '/'+path,orig,b
if __name__=='__main__':list(textures())

from fusion import dialogue_glyph,line_mask
from pac import *
from PIL import Image
import json
labels=json.loads(Path('work/translation/en/ui.en.json').read_text())
# CONFIG textures use 4-bit pixels. X is in VRAM words, width in pixels.
# Stay clear of CLUTs at x=512..527 and the pointer at x=572..575.
expanded={18:(0x981f8,528,480,60),24:(0x981ec,544,480,60),
          33:(0x98240,528,464,60),34:(0x9824c,555,384,60),
          35:(0x98258,560,480,44)}
def setconfig(out):
    for offset,x,y,width in expanded.values():
        assert struct.unpack_from('<HH',out,offset)==(32,16)
        struct.pack_into('<4H',out,offset,width,16,x,y)
    for off,old,new in [(0x98024,61,76),(0x9803c,32,40),(0x98048,32,40),
                        (0x9804c,568,566),(0x9844e,226,212),(0x98444,361,354),
                        (0x983c2,192,188),(0x983cc,416,412)]:
        assert struct.unpack_from('<H',out,off)[0]==old,hex(off)
        struct.pack_into('<H',out,off,new)

def menu_mask(t,width):
    for tracking in (1,0):
        ink=line_mask(t,dialogue_glyph,tracking)
        if ink.width<=width:return ink
        if ink.getbbox()[2]<=width:return ink.crop((0,0,width,11))
    raise ValueError((t,width,ink.width))

def patch_ui(name):
    f={'CONFIG':'DEMO/CONFIG.SPA',**{t:'DEMO/'+t+'.SPA' for t in ('TITLE','TITLE0','TITLE1')},'GAMEBASE':'MAINGAME/GAMEBASE.PAC'}[name]
    src=Path('work/source/'+f).read_bytes()
    b=bytearray(src)
    base=32 if b.startswith(b'SUM') else 0
    for key,s in labels[name].items():
        idx=int(key)
        i=base+struct.unpack_from('<I',b,base+4+idx*4)[0]
        length,size=struct.unpack_from('<II',b,i-16)
        r=decompress(b[i+16:i+16+size])
        assert len(r)==length
        w,h=struct.unpack_from('<HH',r,60)
        w*=4
        if name=='CONFIG' and idx in expanded:
            _,x,y,w=expanded[idx]
            struct.pack_into('<I4H',r,52,w*h//2+12,x,y,w//4,h)
        bg,fg=15,0
        if name=='GAMEBASE':bg,fg=(7,4) if idx!=286 else (15,6)
        if idx==5:bg=4
        im=Image.new('L',(w,h),bg)
        if idx==3:
            im.putdata([r[64+i//2]>>(4*(i%2))&15 for i in range(w*h)])
            im.paste(15,(0,0,w,10))
            for x,t in zip((0,88),s.split()):
                mask=menu_mask(t,40).crop((0,0,40,9))
                im.paste(0,(x,1,x+40,10),mask)
        else:
            for j,t in enumerate(s.splitlines()):
                mask=menu_mask(t,w)
                x=(w-mask.width)//2
                y=(2*j+1)*h//(2*len(s.splitlines()))
                im.paste(fg,(x,y-5,x+mask.width,y+6),mask)
        if name=='GAMEBASE' and idx!=286:
            for y in range(h):
                for x in (range(w) if y in [0,1,h-2,h-1] else (0,1,2,w-3,w-2,w-1)):
                    v=r[64+(y*w+x)//2]>>(4*(x%2))&15
                    im.putpixel((x,y),v)
        pix=im.tobytes()
        r[64:]=bytes(x+y*16 for x,y in zip(pix[::2],pix[1::2]))
        payload=compress(r)
        if len(payload)>size:payload=compress(r,True)
        assert len(payload)<=size and decompress(payload)==r,(idx,s,len(payload),size)
        struct.pack_into('<I',b,i-16,len(r))
        struct.pack_into('<I',b,i-12,len(payload))
        b[i+16:i+16+size]=payload.ljust(size,b'\0')
    if base:
        struct.pack_into('<I',b,4,sum(x for x, in struct.iter_unpack('<I',b[32:]))&0xffffffff)
    return '/'+f,src,b
if __name__=='__main__':
    for name in labels:patch_ui(name)

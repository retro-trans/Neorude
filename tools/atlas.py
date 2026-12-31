from pac import *
from PIL import Image,ImageDraw
def atlas(f):
    a=Image.new('RGB',(800,1400))
    y=0;x=0;h=0
    for i,b in enumerate(entries(f)):
        try:r=decompress(b)
        except Exception:continue
        if r[:8]!=bytes.fromhex('1000000008000000'):continue
        w,t=struct.unpack_from('<HH',r,60)
        w*=4
        if len(r)!=64+w*t//2:continue
        if x+w+32>800:y+=h;x=h=0
        im=Image.new('RGB',(w,t))
        pal=[tuple(((u>>j)&31)*8 for j in (0,5,10)) for u, in struct.iter_unpack('<H',r[20:52])]
        im.putdata([pal[n] for v in r[64:] for n in [v&15,v>>4]])
        a.paste(im,(x+30,y))
        ImageDraw.Draw(a).text((x,y),str(i))
        x+=w+34;h=max(h,t+6)
    a.crop((0,0,800,y+h)).save('work/source/'+Path(f).stem+'.png')
if __name__=='__main__':
    import sys
    for f in sys.argv[1:]:atlas(f)

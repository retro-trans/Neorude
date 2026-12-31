"""Render target pixels from Fusion, then check fixed-coordinate emulator samples."""
import argparse
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from fusion import fusion, line_mask, dialogue_glyph, glyph

root = Path('work/ui/fusion-0.1.15')
def strings(name):
    return json.loads(Path('work/translation/en', name+'.en.json').read_text())

tutorial = strings('tutorial')['EXE-9E616']
first, second = strings('scenes')['1-09D2'].split('|')
# Fixed coordinates from the original 512x224 field, before 4:3 presentation.
ui = strings('ui')
cases = [('tutorial', tutorial, 136, 106, 248),
         ('dialogue', first, 136, 178, 328),
         ('dialogue', second, 136, 194, 328),
         ('inventory', ui['GAMEBASE']['279'], 244, 63, 68),
         ('inventory', ui['GAMEBASE']['280'], 360, 63, 36),
         ('settings', ui['CONFIG']['14'], 42, 23, 94),
         ('settings', ui['CONFIG']['7'], 217, 135, 74)]

def target(name,text):
    if name!='dialogue':
        return line_mask(text,dialogue_glyph if name=='tutorial' else glyph)
    from nrs import layout
    _,tracking,gaps=layout([text])[0]
    mask=Image.new('L',(400,11))
    x=0
    for j,c in enumerate(text):
        ink,step=dialogue_glyph(c)
        mask.paste(ink,(x,0))
        x+=gaps.get(j,step)+tracking
    assert not mask.crop((255,0,256,11)).getbbox()
    return mask.crop((0,0,x,11))

def proportions():
    # Use unmodified font advances and square pixels for the independent reference.
    sheet=Image.new('L',(520,264),228)
    draw=ImageDraw.Draw(sheet)
    for index,label in enumerate(['Original Fusion Pixel 12 px, square pixels',
                                  '0.1.13 in DuckStation','0.1.15 in DuckStation']):
        y=88*index
        draw.text((14,y+4),label,font=fusion(12),fill=60)
        for j,t in enumerate((first,second)):
            if index==0:
                native=Image.new('L',(240,11))
                ImageDraw.Draw(native).text((0,9),t,font=fusion(12),anchor='ls',fill=255)
                bits=np.array(native)>0
            else:
                folder=Path('work/ui/fusion-0.1.'+('13' if index==1 else '15'))
                frame=np.array(Image.open(folder/'dialogue.png').convert('L'))
                ys=((np.arange(11)+178+16*j+.5)*384/224).astype(int)
                bits=frame[ys,136:464]<120
            width=round(bits.shape[1]*(12/7 if index==0 else 1))
            mask=Image.fromarray(bits).resize((width,19),Image.Resampling.NEAREST)
            sheet.paste(0,(14,y+26+27*j,14+width,y+45+27*j),mask)
    sheet.save(root/'proportions.png')

def simulate():
    root.mkdir(exist_ok=True, parents=True)
    for name in dict.fromkeys(case[0] for case in cases):
        bg,fg={'inventory':('#080808','#21ce00'), 'settings':('#202838','white')}.get(name,('#cecece','black'))
        page = Image.new('RGB',(512,224),bg)
        for key,text,x,y,w in cases:
            if name!=key: continue
            ink = target(name,text)
            assert ink.width<=w
            page.paste(fg,(x,y,x+ink.width,y+11),ink)
        page.resize((512,384),Image.Resampling.BILINEAR).save(root/(name+'-sim.png'))

def check_bitmap():
    """Check every packed glyph, including the gap after its rightmost pixel."""
    from vwf import pack_font, letters, COUNT, PAD, SPACE_STEPS
    data,rows=pack_font()
    assert len(data)==12*COUNT and data[PAD*12:PAD*12+12]==bytes(12)
    for i,space in enumerate(SPACE_STEPS,PAD+1):
        assert data[i*12:(i+1)*12]==bytes([space])+bytes(11)
    for i,c in enumerate(letters):
        ink,step=dialogue_glyph(c)
        block=data[12*i:12*i+12]
        assert 0<step==block[0]<=16,c
        packed=b''.join(rows[2*j:2*j+2][::-1] for j in block[1:])
        decoded=Image.frombytes('1',(16,11),packed).convert('L')
        assert decoded.crop((0,0,ink.width,11)).tobytes()==ink.tobytes(),c
        assert decoded.crop((step-1,0,16,11)).getbbox() is None,c
        assert c==' ' or ink.getbbox() is not None,c

def check(folder):
    check_bitmap()
    results=[]
    sheet=Image.new('RGB',(768,len(cases)*150),'#f4f6fa')
    draw=ImageDraw.Draw(sheet)
    for index,(name,text,x,y,w) in enumerate(cases):
        frame=Image.open(folder/(name+'.png')).convert('RGB')
        assert frame.size==(512,384)
        # Sample each original row at its displayed center, avoiding
        # interpolated edge rows. No registration search or resizing of ink.
        ys=((np.arange(y,y+11)+0.5)*384/224).astype(int)
        rgb=np.asarray(frame)[ys,x:x+w]
        if name=='inventory':
            actual=rgb[:,:,1]>107
        elif name=='settings':
            actual=rgb.min(axis=2)>162
        else:
            actual=rgb.mean(axis=2)<120
        expected=np.zeros_like(actual)
        mask=np.asarray(target(name,text))>0
        expected[:,:mask.shape[1]]=mask
        diff=actual^expected
        results.append(dict(screen=name,text=text,x=x,y=y,width=w,
                            ink=int(expected.sum()),missing=int((diff&expected).sum()),
                            extra=int((diff&actual).sum())))
        for j,(label,bits) in enumerate([('Simulation',expected),('DuckStation',actual),('Difference',diff)]):
            top=index*150+j*46+8
            draw.text((12,top+6),label,fill='#22334b')
            tile=Image.fromarray(np.where(bits,0,255).astype('uint8'))
            sheet.paste(tile.resize((w*2,38),Image.Resampling.NEAREST),(100,top))
    print(json.dumps(results,indent=2))
    if folder==root:
        proportions()
        sheet.save(root/'comparison.png')
        (root/'comparison.json').write_text(json.dumps(results,indent=2)+'\n')
    return sum(r['missing']+r['extra'] for r in results)

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--check',nargs='?',type=Path,const=root)
    args=cli.parse_args()
    simulate()
    if args.check and check(args.check): raise SystemExit('Ink differs')

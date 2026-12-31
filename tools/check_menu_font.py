"""Check fixed PS1 coordinates against captured menus and decoded STR captions."""
from pathlib import Path
import sys, subprocess, json
from PIL import Image
import numpy as np
from ui import menu_mask
from fusion import dialogue_glyph, line_mask
from strmovie import cues,root

def check(folder,inventory,settings):
    results={}
    for n,t,w,x,y in [(inventory,'Settings',104,238,63),(inventory,'Back',64,355,63),
                      (settings,'Cursor speed',104,37,23),(settings,'Inventory',112,210,135),
                      (settings,'Normal',60,212,202),(settings,'Defaults',76,354,202)]:
        a=np.asarray(Image.open(folder/'screenshots'/f'{n:04}.png').convert('RGB'))
        assert a.shape==(384,512,3)
        b=a[:,:,1]>107 if n==inventory else a.min(axis=2)>162
        m=np.asarray(menu_mask(t,w))>0
        ys=((np.arange(y,y+11)+.5)*384/224).astype(int)
        results[t]=int(np.sum(b[ys,x:x+m.shape[1]]^m))
    raw=subprocess.check_output(['ffmpeg','-v','error','-f','psxstr','-i',root/'test.str',
        '-an','-vf','crop=512:48:0:192','-pix_fmt','gray','-f','rawvideo','-'])
    frames=np.frombuffer(raw,np.uint8).reshape(-1,48,512)
    sheet=Image.new('L',(1024,48*len(cues)))
    for i,(start,end,speaker,text) in enumerate(cues):
        sim=Image.new('L',(512,48))
        lines=(speaker+' - '+text).splitlines()
        for j,line in enumerate(lines):
            ink=line_mask(line,dialogue_glyph,1)
            sim.paste(ink,((512-ink.width)//2,14+(2*j+1-len(lines))*8))
        assert end<=len(frames)
        diff=np.count_nonzero((frames[start:end]>120)^(np.asarray(sim)>120),axis=(1,2))
        results[f'cue {i+1} max differing pixels']=int(diff.max())
        brightness=frames[start:end][:,np.asarray(sim)>120].mean(axis=1)
        results[f'cue {i+1} mean ink brightness range']=[round(float(v),1) for v in (brightness.min(),brightness.max())]
        sheet.paste(sim,(0,48*i))
        sheet.paste(Image.fromarray(frames[start+int(diff.argmax())]),(512,48*i))
    sheet.save(folder/'captions.png')
    (folder/'pixels.json').write_text(json.dumps(results,indent=2))
    print(results)
    assert all(v==0 for k,v in results.items() if not k.startswith('cue '))
if __name__=='__main__':
    check(Path(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))

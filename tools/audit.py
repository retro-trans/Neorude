from graphics import textures,graphics,paths,setcard
from ending import ending,endings
from nrs import scenes,dialog,samples
from items import *
from ui import labels,patch_ui
from package import target,fix
from pac import entries,decompress
import sys
def inventory():
    items={}
    built=set(translations)|set(endings)|set(samples)
    for i in [0x9fb33,0x9fb58,0x9fba3]:built.add(f'EXE-{i:05X}')
    built.update(json.loads(Path('work/translation/en/area0.en.json').read_text()))
    for i,v in rows.items():
        if v['header']=='0000':items[v['id']]=v
    for f in sorted((root/'OVR').glob('*.OVR')):
        b=f.read_bytes()
        ps=pointers(b,AREA_BASE)
        for m in re.finditer(rb'(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|\n|\^.){2,}\0',b):
            i=m.start()
            try:s=m[0][:-1].decode('cp932')
            except UnicodeError:continue
            if not s.strip():continue
            key=f'{f.stem}-{i:04X}'
            items[key]=dict(jp=s,refs=ps.get(i,[]),sha=hashlib.sha256(m[0]).hexdigest())
    for k,i,original,new in extras():
        items[k]=dict(jp=original.decode('cp932'),sha=hashlib.sha256(original+b'\0').hexdigest())
        built.add(k)
    for name,strings in (labels|graphics).items():
        f={'CONFIG':'DEMO/CONFIG.SPA',**{t:'DEMO/'+t+'.SPA' for t in ('TITLE','TITLE0','TITLE1')},'GAMEBASE':'MAINGAME/GAMEBASE.PAC',**paths}[name]
        es=list(entries(f))
        for idx in strings:
            k=name+'-'+idx
            items[k]=dict(sha=hashlib.sha256(decompress(es[int(idx)])).hexdigest())
            built.add(k)
    for f in (root/'OVR').glob('AREA*'):built.update(inventory_patch(f)[3])
    assert not built-items.keys(),built-items.keys()
    for key in dialog:
        name,addr=key.split('-')
        r=(root/('S_'+name+'.raw')).read_bytes()
        i=int(addr,16)
        val=r[i+6:r.index(0,i+6)]
        items['NRS-'+key]=dict(jp=val.decode('cp932'),sha=hashlib.sha256(val).hexdigest())
        built.add('NRS-'+key)
    return items,built
def verify():
    with src.open('rb') as a,target.open('rb') as b:
        fs=files(a)
        expected={}
        for k,orig,new in [('/SLPS_008.23',exe,build()),*[inventory_patch(f)[:3] for f in (root/'OVR').glob('AREA*')],patch_ui('CONFIG'),patch_ui('TITLE'),patch_ui('TITLE0'),patch_ui('TITLE1'),patch_ui('GAMEBASE'),ending(),*textures(),*scenes()]:
            l,n=fs[k]
            assert read(a,l,n)==orig and read(b,l,n)==new
            for i in range(0,n,2048):
                if orig[i:i+2048]!=new[i:i+2048]:expected[l+i//2048]=new[i:i+2048]
        from strmovie import patch
        l,n=fs['/STR/NR_OP2A.STR']
        a.seek(l*2352)
        original=a.read(n//2048*2352)
        movie=patch(original)
        for j in range(0,len(movie),2352):
            if movie[j:j+2352]!=original[j:j+2352]:
                expected[l+j//2352]=movie[j+24:j+2072]
        a.seek(0);b.seek(0)
        count=0
        for i in range(src.stat().st_size//2352):
            old=a.read(2352);new=b.read(2352)
            if i in expected:
                buf=bytearray(old)
                buf[24:24+len(expected[i])]=expected[i]
                assert fix(buf)==new
                count+=1
            else:assert old==new
        assert not b.read()
        print(count,'changed sectors')
    return count
if __name__=='__main__':
    items,built=inventory()
    if len(sys.argv)>1:
        for k,v in items.items():
            if sys.argv[1] in k or sys.argv[1] in v.get('jp',''):print(k,v)
    else:
        verify()
        (root/'inventory.json').write_text(json.dumps(items,ensure_ascii=False,indent=1),encoding='utf8')
        status={k:{'source':v['sha'],'inserted':k in built} for k,v in items.items()}
        p=Path('docs/coverage.json')
        if p.exists():
            prev=json.loads(p.read_text())
            assert all(k in status and status[k]['source']==v['source'] for k,v in prev.items())
        p.write_text(json.dumps(status,indent=1))
        print(len(items),len(built),collections.Counter(k.split('-')[0] for k in built))

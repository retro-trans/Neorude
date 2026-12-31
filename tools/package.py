from graphics import textures,graphics,paths,setcard
from ending import ending,endings
from nrs import scenes,dialog
from items import *
from ui import patch_ui
import shutil
def double(i):return ((i<<1)^(0x11d if i&128 else 0))
back={i^double(i):i for i in range(256)}
def ecc(d,maj,minor,mul,step):
    p=bytearray(2*maj)
    for i in range(maj):
        k=(i>>1)*mul+(i&1)
        a=b=0
        for _ in range(minor):
            b^=d[k]
            a=double(a^d[k])
            k=(k+step)%(maj*minor)
        a=back[double(a)^b]
        p[i]=a
        p[i+maj]=a^b
    return p
def fix(s):
    assert s[15]==2 and not s[18]&32
    crc=0
    for x in s[16:2072]:
        crc^=x
        for _ in range(8):crc=(crc>>1)^(0xd8018001 if crc&1 else 0)
    struct.pack_into('<I',s,2072,crc)
    s[2076:2248]=ecc(bytes(4)+s[16:2076],86,24,2,86)
    s[2248:]=ecc(bytes(4)+s[16:2248],52,43,86,88)
    return s
target=Path('work/output/Neorude EN 0.8.0.bin')
if __name__=='__main__':
    assert hashlib.sha256(src.read_bytes()).hexdigest()=='aad7909be500372d7050df026e28d688e55fb7fb5303b34bd61000a51bd25ef9'
    out=build()
    assert len(out)==len(exe)
    shutil.copyfile(src,target)
    with target.open('r+b') as f:
        for key,original,revised in [('/SLPS_008.23',exe,out),*[inventory_patch(f)[:3] for f in (root/'OVR').glob('AREA*')],patch_ui('CONFIG'),patch_ui('TITLE'),patch_ui('TITLE0'),patch_ui('TITLE1'),patch_ui('GAMEBASE'),ending(),*textures(),*scenes()]:
            l,n=files(f)[key]
            assert len(revised)==n and read(f,l,n)==original
            for i in range(0,n,2048):
                part=revised[i:i+2048]
                if part==original[i:i+2048]:continue
                off=(l+i//2048)*2352
                f.seek(off)
                s=f.read(2352)
                b=fix(bytearray(s))
                assert b==s
                b[24:24+len(part)]=part
                f.seek(off)
                f.write(fix(b))
            assert read(f,l,n)==revised
        from strmovie import patch
        l,n=files(f)['/STR/NR_OP2A.STR']
        f.seek(l*2352)
        movie=patch(f.read(n//2048*2352))
        f.seek(l*2352)
        f.write(movie)
        (root/'test.str').write_bytes(movie)
    target.with_suffix('.cue').write_text(f'FILE "{target.name}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n')



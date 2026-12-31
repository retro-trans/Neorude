from build import *
endings=json.loads(Path('work/translation/en/demo.en.json').read_text())
def ending():
    original=(root/'OVR/DEMO.OVR').read_bytes()
    out=bytearray(original)
    for k,t in endings.items():
        i=int(k[5:],16)
        size=40 if i>=0x9c88 else 160 if 0x9338<=i<0x9978 else 120
        b=bytearray()
        for phrase in t.split('|'):
            if b:
                assert len(b)<=64
                b.extend(bytes([16])*(64-len(b)))
            if i<0x9c88:b.extend(bytes.fromhex("81408140"))
            b.extend(line(phrase))
        assert len(b)<size,(k,t)
        out[i:i+size]=b.ljust(size,b'\0')
    return '/OVR/DEMO.OVR',original,out
if __name__=='__main__':ending()

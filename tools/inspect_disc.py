from disc import *
with src.open('rb') as f:
    assert hashlib.file_digest(f,'sha256').hexdigest()=='aad7909be500372d7050df026e28d688e55fb7fb5303b34bd61000a51bd25ef9'
    for k,(l,n) in files(f).items():
        if k.endswith(('.STR','.XDM')):continue
        dest=Path('work/source'+k)
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(read(f,l,n))
        assert dest.stat().st_size==n and dest.read_bytes()==read(f,l,n)

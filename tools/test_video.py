from strmovie import *
b=patch((root/'NR_OP2A.str').read_bytes())
(root/'test.str').write_bytes(b)

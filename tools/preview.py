from vwf import *
import subprocess,sys
def debug(*args):
    res=subprocess.check_output([sys.executable,'work/source/duck/duck.py','debug',*args])
    return json.loads(res)
def readmem(a,l):
    return bytes.fromhex(debug('read',hex(a),str(l))['hex'])
scene=int(sys.argv[1])
mode={'scene':2,'ending':11,'probe':12,'card':6}.get(sys.argv[2] if len(sys.argv)>2 else 'scene')
assert mode and 0<=scene<{2:18,11:3,12:1,6:2}[mode]
entry=0x800d172c
assert readmem(entry,16)==bytes.fromhex('b8ffbd272c00b1af218880004000bfaf')
assert readmem(0x800d3c94,8)==bytes.fromhex('0200053402000634')
arg="lui $a3,1" if mode==6 and scene==1 else f"ori $a3,$zero,{scene}"
code=asm(f"""
addiu $sp,$sp,-40
sw $ra,36($sp)
sw $s1,32($sp)
move $s1,$a0
lw $a0,604($s1)
jal 0x800576fc
nop
ori $a1,$zero,{mode}
ori $a2,$zero,2
sw $zero,16($sp)
lw $a0,8($s1)
jal 0x80053a60
{arg}
move $a0,$s1
ori $a1,$zero,10
move $a2,$zero
jal 0x8006be60
move $a3,$zero
lw $ra,36($sp)
lw $s1,32($sp)
addiu $sp,$sp,40
jr $ra
move $v0,$zero
""",entry-BASE)
debug('write',hex(entry),code.hex())


from fusion import dialogue_glyph
from records import *
from keystone import Ks,KS_ARCH_MIPS,KS_MODE_MIPS32,KS_MODE_LITTLE_ENDIAN
letters=" abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ.,!?'-:123450()69"
CODE=0x8bb14
FONT=0xa0f64
CODE_SIZE=416
BUF=0x9fb40
PAD=len(letters)
SPACE_STEPS=(2,3,5,6,7,8,9)
COUNT=PAD+1+len(SPACE_STEPS)
def pack_font():
    # Each 12-byte record has an advance and eleven row indices.
    data=bytearray()
    patterns={}
    for c in letters:
        ink,advance=dialogue_glyph(c)
        data.append(advance)
        for y in range(11):
            row=sum((ink.getpixel((x,y))>0)<<(15-x) for x in range(ink.width))
            data.append(patterns.setdefault(row,len(patterns)))
    data.extend(bytes(12))  # zero-width pad, row zero is blank
    for step in SPACE_STEPS:data.extend(bytes([step])+bytes(11))
    return data,struct.pack('<%dH'%len(patterns),*patterns)

def font():
    return pack_font()[0]
def asm(source,offset):
    k=Ks(KS_ARCH_MIPS,KS_MODE_MIPS32|KS_MODE_LITTLE_ENDIAN)
    return bytes(k.asm('.set noreorder\n'+source,BASE+offset)[0])
def renderer(out):
    # Incoming a0 points at the head of the two-byte typewriter queue.
    # Keep the original BIOS call for regular SJIS cells.
    addr=BASE+BUF
    # Scratch bytes 0..31 output, 32..33 cursor, 34..35 prior pair,
    # 36..37 prior start, 38 letter spacing. The row table follows.
    table=BUF+40
    code=asm(f"""
    lbu $t0,0($a0)
    lbu $t1,1($a0)
    sltiu $t2,$t0,0x60
    bnez $t2,english
    sll $v0,$t0,8
    j 0x80043090
    or $a0,$v0,$t1
english:
    lui $v0,{addr>>16}
    ori $v0,$v0,{addr&65535}
    lh $t3,32($v0)
    andi $t2,$t1,128
    beqz $t2,clear
    move $t4,$zero
    move $t3,$zero
    xori $t0,$t0,{PAD+16}
    sltiu $t0,$t0,1
    sb $t0,38($v0)
clear:
    addu $t5,$t4,$v0
    sw $zero,0($t5)
    addiu $t4,$t4,4
    sltiu $t5,$t4,32
    bnez $t5,clear
    move $s1,$zero
    move $t9,$a0
    blez $t3,current
    nop
    lh $t3,36($v0)
    addiu $a0,$v0,34
    b pair
    addiu $t3,$t3,-16
current:
    lbu $t0,0($t9)
    lbu $t1,1($t9)
    sb $t0,34($v0)
    sb $t1,35($v0)
    sh $t3,36($v0)
pair:
    addiu $t8,$a0,2
glyph:
    lbu $t0,0($a0)
    addiu $a0,$a0,1
    andi $t0,$t0,127
    addiu $t0,$t0,-16
    sltiu $t1,$t0,{COUNT}
    beqz $t1,done
    sll $t1,$t0,1
    addu $t0,$t0,$t1
    sll $t0,$t0,2
    addu $t0,$t0,$v0
    addiu $t0,$t0,{FONT-BUF}
    addiu $t6,$t3,16
    sltiu $t1,$t6,32
    beqz $t1,advance
    move $t4,$zero
row:
    sll $t5,$t4,1
    addu $t5,$t5,$v0
    addu $t1,$t0,$t4
    lbu $t2,1($t1)
    lhu $t7,4($t5)
    sll $t2,$t2,1
    addu $t2,$t2,$v0
    lhu $t2,{table-BUF}($t2)
    addiu $t4,$t4,1
    sll $t2,$t2,16
    srlv $t2,$t2,$t6
    srl $t1,$t2,8
    andi $t1,$t1,255
    sll $t2,$t2,8
    or $t2,$t2,$t1
    or $t2,$t2,$t7
    sh $t2,4($t5)
    sltiu $t1,$t4,11
    bnez $t1,row
    nop
advance:
    lbu $t1,0($t0)
    lbu $t2,38($v0)
    sltu $t5,$zero,$t1
    and $t5,$t5,$t2
    addu $t1,$t1,$t5
    subu $t2,$a0,$t9
    bne $a0,$t8,glyph
    addu $t3,$t3,$t1
    addiu $t1,$v0,36
    bne $a0,$t1,regular
    nop
    b current
    move $a0,$t9
regular:
    addiu $t1,$t2,-2
    bnez $t1,more
    addiu $t2,$t3,-16
    sh $t2,32($v0)
more:
    slti $t1,$t3,16
    beqz $t1,done
    lb $t2,1($a0)
    lb $t1,0($a0)
    nop
    or $t2,$t1,$t2
    bgez $t2,pair
    nop
done:
    jr $ra
    nop
""",CODE)
    data,lut=pack_font()
    assert table+len(lut)<=0x9fbf4
    out[table:table+len(lut)]=lut
    assert len(code)<=CODE_SIZE and FONT+len(data)<=0xa13de,(len(code),len(font()))
    out[CODE:CODE+len(code)]=code
    out[FONT:FONT+len(data)]=data
    out[0x33638:0x3364c]=asm(f'jal {BASE+CODE}\nnop\nnop\nnop\nnop',0x33638)
    # The alternate window renderer passes the current string in s0.
    out[0x459ec:0x45a08]=asm(f"move $a0,$s0\nsw $s1,16($sp)\njal {BASE+CODE}\nnop\nlw $s1,16($sp)\nnop\nnop",0x459ec)
    out[0x60288:0x60290]=asm("sltiu $v0,$a0,16\nxori $v0,$v0,1",0x60288)






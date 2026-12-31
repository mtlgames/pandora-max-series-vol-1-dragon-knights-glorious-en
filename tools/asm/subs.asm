; English subtitles over RISUTORA.STR (docs/re/fmv.md, D11). The code sits in the string arena; tools/subs.py
; assembles it with CODE = its address and makes the cue bitmaps it reads from CUES.
; The movie is 24bpp: MDEC hands over 20 columns of 16x240 pixels a frame, 48 bytes a row, and the cue is drawn
; into each column before it goes to VRAM.
.psx
.create "subs.bin", CODE

CUES      equ 0x801E1000    ; above every overlay, below the stack
PLAY      equ 0x80025280    ; play(a0 path, a1 skippable)
LOAD_TO   equ 0x800278F0    ; load_file_to(a0 path, a1 address)
VLC       equ 0x800691FC
DEC_IN    equ 0x80068CA0
LOADIMAGE equ 0x8004DE64
PLAYER    equ 0x80084D50    ; the player's state: +20 VLC buffers, +54 which one is being filled

Start:                      ; replaces the call that plays risutora.str
    addiu sp, sp, -32
    sw ra, 16(sp)
    sw a0, 20(sp)
    sw a1, 24(sp)
    li a0, Path
    li a1, CUES
    jal LOAD_TO
    nop
    li t0, 1
    la t1, On
    sw t0, 0(t1)
    lw a0, 20(sp)
    jal PLAY
    lw a1, 24(sp)
    la t1, On
    sw zero, 0(t1)
    lw ra, 16(sp)
    nop
    jr ra
    addiu sp, sp, 32

Frame:                      ; replaces jal VLC: the sector header at 20(sp) has the frame number (from 1)
    lw t0, 20(sp)
    li t1, PLAYER
    lbu t2, 54(t1)
    lw t0, 8(t0)
    sll t2, t2, 2
    la t3, Frames
    addu t3, t3, t2
    addiu t0, t0, -1
    j VLC
    sw t0, 0(t3)

Decode:                     ; replaces jal DecDCTin: t1 = PLAYER + 4 * buffer now being decoded
    li t0, PLAYER
    subu t0, t1, t0
    la t2, Frames
    addu t2, t2, t0
    lw t0, 0(t2)
    la t2, Now
    sw t0, 0(t2)
    la t2, Column
    j DEC_IN
    sw zero, 0(t2)

Blend:                      ; replaces jal LoadImage(a0 rect, a1 column) in the slice callback
    la t0, On
    lw t0, 0(t0)
    la t9, Column
    lw t8, 0(t9)            ; column 0..19
    beq t0, zero, Out
    addiu t0, t8, 1
    sw t0, 0(t9)
    sltiu t0, t8, 20
    beq t0, zero, Out
    la t0, Now
    lw t0, 0(t0)
    li t1, CUES
    lw t2, 0(t1)            ; cue count
    addiu t3, t1, 4         ; entries: u16 first, u16 last, u16 top, u16 rows, u32 offset
Find:
    beq t2, zero, Out
    lhu t4, 0(t3)
    lhu t5, 2(t3)
    sltu at, t0, t4
    bne at, zero, Next
    sltu at, t5, t0
    beq at, zero, Found
    nop
Next:
    addiu t2, t2, -1
    j Find
    addiu t3, t3, 12
Found:
    lhu t4, 4(t3)           ; top row
    lhu t5, 6(t3)           ; rows
    lw t6, 8(t3)
    sll t7, t8, 2           ; 16 pixels at 2 bits = 4 bytes a column
    addu t6, t6, t1
    addu t6, t6, t7         ; bitmap, 80 bytes a row
    sll t7, t4, 5
    sll t4, t4, 4
    addu t7, t7, t4         ; top * 48
    addu t7, t7, a1         ; destination row
Row:
    beq t5, zero, Out
    lw t0, 0(t6)            ; 16 pixels of 2 bits
    move t1, t7
    beq t0, zero, Skip
    li t2, 16
Pixel:
    andi t3, t0, 3
    beq t3, zero, NextPixel
    sltiu at, t3, 2
    beq at, zero, Solid
    li t4, 0x10             ; 2: outline, near black
    lbu t4, 0(t1)           ; 1: shadow, half the picture
    lbu t8, 1(t1)
    lbu t9, 2(t1)
    srl t4, t4, 1
    srl t8, t8, 1
    srl t9, t9, 1
    sb t4, 0(t1)
    sb t8, 1(t1)
    j NextPixel
    sb t9, 2(t1)
Solid:
    sltiu at, t3, 3
    bne at, zero, Put
    nop
    li t4, 0xFF             ; 3: the letter
Put:
    sb t4, 0(t1)
    sb t4, 1(t1)
    sb t4, 2(t1)
NextPixel:
    srl t0, t0, 2
    addiu t2, t2, -1
    bne t2, zero, Pixel
    addiu t1, t1, 3
Skip:
    addiu t7, t7, 48
    addiu t5, t5, -1
    j Row
    addiu t6, t6, 80
Out:
    j LOADIMAGE
    nop

Path:
    .asciiz "\\OVERLAY.GRP\\DKGM_O.BIN"
.align 4
On:     .word 0
Now:    .word 0
Column: .word 0
Frames: .word 0, 0
.close

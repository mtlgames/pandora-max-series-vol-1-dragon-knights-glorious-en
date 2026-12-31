.psx
.open "body.bin", 0x80010000

; 01..1F are command lengths. ASCII space now belongs to the glyph path.
.org 0x80023f38
addiu at, t0, -0x1f

; Called only by normal draw and keep-together lookahead. Both add two
; after return. Font lookup at 800231c4 uses t0..t3, leaving t4 intact.
.org 0x80024340
j Codepoint
sltiu t4, t0, 0x80
.org 0x8002437c
subu s1, s1, t4

; Padding after the seven camp item category descriptions.
.org 0x800109a0
Codepoint:
bnez t4, Ascii
sll a1, t0, 8
j 0x80024348
or a1, a1, t1
Ascii:
j 0x80024348
ori a1, t0, 0x8000

PartyX:
addiu t0, zero, 0x08
sw t0, 0x10(sp)
j 0x8001a4c4
sw v0, 0x14(sp)

; Camp main menu: bypass the 47-byte stack copy of SLPS_023.91_000598 so full
; centred English labels ("Equipment", "Formation") are never truncated.
.org 0x8001b3fc
sw v1, 0x1078(sp)
j 0x8001b4d8
nop

.org 0x8001c37c
lw a3, 0x1078(sp)

; Status screen full name separator: 0x81 0x45 ('・' -> '-') -> 0x80 0x20 (ASCII space).
.org 0x8001b788
addiu v1, zero, 0x80
.org 0x8001b7a4
addiu v1, zero, 0x20

; Camp formation: shift "Party" header X only (0x10 -> 0x08) while keeping Y=0x10 level with cursor.
.org 0x8001a4bc
j PartyX
nop

; Camp formation stat row base X (0x80 -> 0x74) and stat numbers for spacious HP / Attack / Defense with 9px right margin.
.org 0x8001a5b4
addiu t1, zero, 0x74
.org 0x8001a5f0
addiu a1, zero, 0x96
.org 0x8001a614
addiu a1, zero, 0xdf
.org 0x8001a638
addiu a1, zero, 0x130

; Camp items category box: align left edge (0x3c -> 0x2c) to the 78px red highlight bar for centring.
.org 0x8001fe0c
addiu v0, zero, 0x2c

; Camp item/skill target-select bar (0x80079be0): use proportional font 0 instead of 9px fixed font (-1)
; so character names render cleanly ("Daik" instead of "D a i k") while still fitting before x=80 (HP).
.org 0x80079bea
.db 0x00
.close

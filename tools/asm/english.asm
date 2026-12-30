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
.close

.psx
.open "maze.bin", 0x801c9eb8
; MINI3D normally installs the 33-glyph Japanese font from ETC.MAG
; in slot zero. Point it at the resident nine-pixel font instead.
.org 0x801cfadc
lui v0, 0x8007
lw v1, -0x3f58(v0)
; Original jal then sw v1,-0x3f54(v0) in the delay slot.
.close

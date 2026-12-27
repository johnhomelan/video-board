; VideoBeast cartridge test ROM: *VBEAST tests the 16K window
; assemble: ca65 [-D ELECTRON] vbrom.s ; ld65 -C rom.cfg
OSASCI = $FFE3
CMD    = $F2
ROMCPY = $F4
.ifdef ELECTRON
LATCH  = $FE05
.else
LATCH  = $FE30
.endif
result = $A8            ; 0 = pass, else failing step
ptr    = $A9
RUN    = $0900          ; main-RAM buffer, overwritten by the test

.segment "CODE"
header: .byte 0,0,0
        jmp service
        .byte $82
        .byte copyr-header
        .byte 1
        .byte "VideoBeast",0
copyr:  .byte 0,"(C)2026",0

service:
        cmp #4
        bne pass
        pha
        txa
        pha
        tya
        pha
        ldx #0
match:  lda (CMD),y
        and #$DF
        cmp name,x
        bne nomatch
        iny
        inx
        cpx #6
        bne match
        lda (CMD),y
        cmp #$21        ; must end with space or CR
        bcs nomatch
        ldx #0
copy:   lda stub,x
        sta RUN,x
        inx
        cpx #stublen
        bne copy
        jsr RUN
        ldx #okmsg-msgs
        lda result
        beq print
        ldx #badmsg-msgs
print:  lda msgs,x
        beq done
        jsr OSASCI
        inx
        bne print
done:   pla
        tay
        pla
        tax
        pla
        lda #0          ; claim the command
        rts
nomatch:pla
        tay
        pla
        tax
        pla
pass:   rts
name:   .byte "VBEAST"
msgs:
okmsg:  .byte "VideoBeast window OK",13,0
badmsg: .byte "VideoBeast window FAIL",13,0

; position independent: runs at RUN with this ROM paged out
.macro select
.ifdef ELECTRON
        ldx #$0C
        stx ROMCPY
        stx LATCH
.endif
        sta ROMCPY
        sta LATCH
.endmacro
stub:
        php
        sei
        lda ROMCPY
        pha
        ora #1          ; VideoBeast is the odd bank of the pair
        select
        lda #0
        sta $BFFE       ; lock the register overlay
        sta result
        lda $8000
        pha
        ldx #$55
        stx $8000
        cpx $8000
        bne s_bad1
        ldx #$AA
        stx $8000
        cpx $8000
        beq s_addr
s_bad1: inc result
        bne s_rest
s_addr: ; address lines A0..A13: write at 2^n, base must not change
        lda #$00
        sta $8000
        lda #1
        sta ptr
        lda #$80
        sta ptr+1
        ldx #14
        ldy #0
s_loop: lda (ptr),y
        pha
        lda #$FF
        sta (ptr),y
        cmp (ptr),y
        bne s_bad2
        lda $8000
        bne s_bad2
        pla
        sta (ptr),y
        asl ptr
        lda ptr+1
        and #$7F
        rol a
        ora #$80
        sta ptr+1
        dex
        bne s_loop
        beq s_rest
s_bad2: pla
        sta (ptr),y
        lda #2
        sta result
s_rest: pla
        sta $8000
        pla
        select
        plp
        rts
stublen = * - stub
.assert stublen < 256, error

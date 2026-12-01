@ Goal progress line in the pause menu (rom/ui.py).
@ The help box of the STATUS tab shows two lines of 30 glyphs, and the messages of its Transform
@ row (126 to 129 of m_sub_en.bin, text bank 1) use one. rom/ui.py rebuilds the file so those
@ messages carry the vanilla text padded to 30 glyphs, a line break and a blank second line, and
@ the client keeps a buffer in the same layout (line, break, line) with the goal progress. The
@ message pointer routine of the text banks jumps into the cave, which resolves the pointer as the
@ game does and, when the bank is the pause menu's, the index is one of the Transform row's, the
@ bank holds the pause menu file (message 136 starts with "Yo": a message the cave never writes,
@ since the dialogue files of the NPCs share the bank) and the message has the break at byte 30
@ and the end mark at byte 61, copies the buffer's second line over the blank one, or both lines
@ when byte 30 of the buffer is the line break. The signature is read byte by byte, so the
@ rebuilt file needs no alignment.

        .thumb
        .global goal_line_buf

.equ MSG_TABLE_BASES,   0x021211D0  @ u32 offset table of each loaded text bank (1 = pause menu)
.equ MSG_TEXT_BASES,    0x021211D8  @ u32 text base of each bank

        .org    0x0207D524
@ Message pointer routine (bank, index) -> text pointer.
@ was:  lsls    r2, r0, #2 ; ldr r0, [pc, #0x10] ; ldr r3, [r0, r2] ; ldr r0, [pc, #0x10]
        ldr     r3, [pc, #0]
        bx      r3
        .word   goal_line + 1

        .org    0x021A29E0
goal_line:
        push    {r4, r5}
        lsls    r2, r0, #2
        ldr     r4, lit_text_bases
        ldr     r3, [r4, r2]            @ text base of the bank
        ldr     r4, lit_table_bases
        ldr     r4, [r4, r2]            @ offset table of the bank
        lsls    r5, r1, #1
        ldrh    r5, [r4, r5]
        adds    r0, r3, r5              @ the message pointer, as the game computes it
        cmp     r2, #4
        bne     out                     @ another bank
        subs    r1, #126
        cmp     r1, #3
        bhi     out                     @ not a message of the Transform row (126..129)
        movs    r5, #136
        lsls    r5, r5, #1
        ldrh    r5, [r4, r5]
        adds    r5, r3, r5              @ the signature message
        ldrb    r4, [r5]
        cmp     r4, #0x39               @ "Y"
        bne     out
        ldrb    r4, [r5, #1]
        cmp     r4, #0x4F               @ "o"
        bne     out                     @ another file in the bank
        movs    r3, #30
        ldrb    r4, [r0, r3]
        cmp     r4, #0xFC
        bne     out                     @ no break after the first line
        movs    r3, #61
        ldrb    r4, [r0, r3]
        cmp     r4, #0xFE
        bne     out                     @ not the reserved second line
        ldr     r2, lit_buf
        adds    r4, r0, #0
        movs    r5, #30
        ldrb    r5, [r2, r5]
        cmp     r5, #0xFC
        beq     copy                    @ both lines: r3 = 61
        adds    r2, #31
        adds    r4, #31
        movs    r3, #30                 @ the second line only
copy:   ldrb    r5, [r2]
        strb    r5, [r4]
        adds    r2, #1
        adds    r4, #1
        subs    r3, #1
        bne     copy
out:    pop     {r4, r5}
        bx      lr
        mov     r8, r8                  @ pad to a word
lit_text_bases:     .word MSG_TEXT_BASES
lit_table_bases:    .word MSG_TABLE_BASES
lit_buf:            .word goal_line_buf

        .org    0x021A2A60
goal_line_buf:                          @ the client's text: a line, the break, a line
        .space  61

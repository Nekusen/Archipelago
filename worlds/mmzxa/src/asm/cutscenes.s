@ Skip cutscenes and scripted walks (rom/cutscenes.py).
@ Every scene script starts through the routine at 0x02004C14, which sets bit 0 of the script's
@ flag byte, "running". Bit 4 marks the scene as skippable: START then ends it, and the game
@ still runs what the scene would have done. The START reader (0x0200196C) only tested bit 4,
@ and the end of a script clears bit 0 alone, so after a scene had ended on its own START ended
@ it again: the room reloaded and the player landed where the scene had left off. The reader
@ now wants both bits.
@ Three player-control sub-opcodes of the scene interpreter (0x02002CC0, opcode 0x1A: subs 0x0A,
@ 0x12 and 0x13) walk the player to a point by holding a direction on the scene's pad until the
@ player is there. Only the human form and Model A climb the ledge the train scene expects, and
@ any other form stands against it for ever. The first two instructions of each sub go through
@ a cave: when the player's position has not changed for thirty calls, the player is put at the
@ target x, 48 px above the current height so that a ledge up to that size is cleared (the fall
@ is the game's), and the sub finishes on its own. The sub that names x and y puts the player there.
@ The train entrance scene itself (overlay 77) also poses the player in a way only the human form
@ and Model A take: its opening pause record becomes a transformation into the human form
@ (TRAIN_SCENE_PATCH in rom/cutscenes.py; a script record, data rather than code, so no block here).
@ A skipped scene ends at once: nothing past the skip point runs. A boss victory scene clears the
@ two "scene in progress" flags that shut every door some way into its script, so a player who
@ skipped it with START left Train 1 with every door shut. The START reader's two calls to the
@ scene end routine (0x02004AAC) go through a cave that first applies the flag records the script
@ still had ahead: set and clear records of the game flags (0D 00 <flag> 3 / 2), in both copies
@ of the game block, following jumps and the return stack of called scripts up to the end record.

        .thumb
        .global scene_walk_scratch

.equ    scene_end,          0x02004AAC  @ the routine that ends a scene

@ patch: skip_cutscenes

        .org    0x02004C26
@ was:  movs    r1, #1
        movs    r1, #0x11

        .org    0x02001988
@ START reader; r1 = the script's flag byte.
@ was:  movs    r0, #0x10 ; ands r1, r0 ; cmp r1, #0 ; beq 0x020019C0
        movs    r0, #0x11
        ands    r1, r0
        cmp     r1, #0x11
        bne     0x020019C0

@ patch: scene_walks

        .org    0x02002DEA
@ Sub 0x0A, walk to x; r0 = the script record, r5 = the player.
@ was:  ldr     r2, [r0, #4] ; ldr r0, [r5, #0x60]
        bl      walk_x

        .org    0x02002EBA
@ Sub 0x12, walk to x checking the ground; r0 = the script record, r5 = the player.
@ was:  ldr     r1, [r5, #0x60] ; ldr r0, [r0, #4]
        bl      walk_x2

        .org    0x02002F5C
@ Sub 0x13, walk to x and y; r4 = the scene, r1 = its pad (kept), r5 = the player.
@ was:  ldr     r0, [r5, #0x60] ; asrs r3, r0, #8
        bl      walk_xy

        .org    0x021A2940
walk_x:                                 @ r0 = record -> r2 = target x, r0 = player x
        push    {r1, r3, lr}
        ldr     r2, [r0, #4]
        bl      stalled
        cmp     r0, #0
        beq     wx_done
        bl      put_x
wx_done:
        ldr     r0, [r5, #0x60]
        pop     {r1, r3, pc}
walk_x2:                                @ r0 = record -> r1 = player x, r0 = target x
        push    {r2, r3, lr}
        ldr     r2, [r0, #4]
        bl      stalled
        cmp     r0, #0
        beq     wx2_done
        bl      put_x
wx2_done:
        ldr     r1, [r5, #0x60]
        adds    r0, r2, #0
        pop     {r2, r3, pc}
put_x:                                  @ the player at x = r2, 48 px above its height
        str     r2, [r5, #0x60]
        ldr     r0, [r5, #0x64]
        movs    r3, #0x30
        lsls    r3, r3, #8
        subs    r0, r0, r3
        str     r0, [r5, #0x64]
        bx      lr
walk_xy:                                @ -> r0 = player x, r3 = player x in px
        push    {r1, r2, lr}
        bl      stalled
        cmp     r0, #0
        beq     wxy_done
        ldr     r2, [r4, #0x2c]         @ the record: x in px as a halfword, y in px as a word
        movs    r0, #2
        ldrsh   r0, [r2, r0]
        lsls    r0, r0, #8
        str     r0, [r5, #0x60]
        ldr     r0, [r2, #4]
        lsls    r0, r0, #8
        str     r0, [r5, #0x64]
wxy_done:
        ldr     r0, [r5, #0x60]
        asrs    r3, r0, #8
        pop     {r1, r2, pc}
stalled:                                @ -> r0 = 1 once the position has not changed for 30 calls; keeps r2
        ldr     r1, [pc, #0x30]         @ lit_scratch (written by hand: keystone relaxes a labelled load to Thumb-2)
        ldr     r0, [r5, #0x60]
        ldr     r3, [r1]
        cmp     r0, r3
        bne     moved
        ldr     r0, [r5, #0x64]
        ldr     r3, [r1, #4]
        cmp     r0, r3
        bne     moved
        ldr     r0, [r1, #8]
        adds    r0, r0, #1
        str     r0, [r1, #8]
        cmp     r0, #30
        blo     still
        movs    r0, #0
        str     r0, [r1, #8]
        movs    r0, #1
        bx      lr
moved:
        ldr     r0, [r5, #0x60]
        str     r0, [r1]
        ldr     r0, [r5, #0x64]
        str     r0, [r1, #4]
        movs    r0, #0
        str     r0, [r1, #8]
still:
        movs    r0, #0
        bx      lr
lit_scratch:    .word scene_walk_scratch
scene_walk_scratch:                     @ last x, last y, calls without a change
        .space  12

@ patch: skip_flags

        .org    0x020019A4
@ START reader (0x0200196C), the first of its two calls to the scene end routine; r0 = the scene object.
@ was:  bl      scene_end
        bl      skip_flags

        .org    0x020019BC
@ The second call, for the other handler object.
@ was:  bl      scene_end
        bl      skip_flags

        .org    0x021A2DA0
@ r0 = the scene object (instruction pointer at +0x2C, call depth at +7, return stack at +8),
@ r1 = the second argument of the scene end routine; both reach the routine untouched.
skip_flags:
        push    {r0, r1, r4, r5, r6, r7, lr}
        ldr     r3, =scene_end + 1        @ the routine the hook displaced (Thumb)
        movs    r1, #0                    @ records walked
        push    {r1, r3}
        movs    r4, r0
        ldr     r2, [r4, #0x2C]           @ the next record
        ldrb    r5, [r4, #7]              @ call depth
        ldr     r6, =0x02121270           @ the live game block
        ldr     r7, =0x02178F0C           @ its checkpoint copy
sloop:  ldrb    r3, [r2, #0]
        cmp     r3, #0xFF                 @ end: back to the calling script, or done
        bne     srec
        cmp     r5, #0
        beq     sdone
        subs    r5, r5, #1
        lsls    r3, r5, #2
        adds    r3, r4, r3
        ldr     r2, [r3, #8]              @ the record after the call
        b       scount
srec:   cmp     r3, #0x0D
        beq     sflag
        cmp     r3, #0
        bne     snext
        ldrb    r3, [r2, #1]
        cmp     r3, #0                    @ 00 00: a jump
        bne     snext
        ldr     r2, [r2, #4]
        b       scount
sflag:  ldrb    r3, [r2, #1]              @ 0D 00: a flag of the block (other targets: a script slot)
        cmp     r3, #0
        bne     snext
        ldr     r3, [r2, #4]              @ 2 clear, 3 set; anything else waits or writes a byte
        cmp     r3, #2
        blo     snext
        cmp     r3, #3
        bhi     snext
        ldrh    r0, [r2, #2]              @ the flag
        lsrs    r1, r0, #3                @ its byte
        movs    r3, #7
        ands    r0, r3
        movs    r3, #1
        lsls    r3, r0                    @ its bit
        ldrb    r0, [r6, r1]
        orrs    r0, r3
        strb    r0, [r6, r1]
        ldrb    r0, [r7, r1]
        orrs    r0, r3
        strb    r0, [r7, r1]
        ldrb    r0, [r2, #4]
        cmp     r0, #3
        beq     snext
        ldrb    r0, [r6, r1]
        bics    r0, r3
        strb    r0, [r6, r1]
        ldrb    r0, [r7, r1]
        bics    r0, r3
        strb    r0, [r7, r1]
snext:  adds    r2, #8
scount: ldr     r1, [sp]
        adds    r1, r1, #1
        str     r1, [sp]
        cmp     r1, #0xFF                 @ a script that loops on itself
        blo     sloop
sdone:  pop     {r1, r3}                  @ the count, the routine
        pop     {r0, r1, r4, r5, r6, r7}
        pop     {r2}
        mov     lr, r2
        bx      r3
        .ltorg

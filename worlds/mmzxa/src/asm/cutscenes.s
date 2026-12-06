@ Cutscene fixes (rom/cutscenes.py).
@
@ skip_cutscenes: START skips any cutscene, even the first time it is shown.
@ - The game only let you skip scenes you had already seen. That check is removed.
@ - Skipping leaves the game as if the scene had been watched, and marks it as seen.
@ - Ending a script now also turns skipping off. Two scripts (Control Center 4,
@   Quarry 1) left it on, and pressing START after the scene ran the skip again.
@
@ scene_walks: cutscenes that walk the player somewhere can no longer get stuck.
@ - Some forms can't climb a ledge in the train scene and walk into it forever.
@ - If the player hasn't moved for 30 calls, they are placed at the target
@   (48 px higher, so they clear the ledge) and the walk ends.
@ - The train scene also turns the player into the human form at the start
@   (TRAIN_SCENE_PATCH in rom/cutscenes.py).

        .thumb
        .global scene_walk_scratch

.equ    scene_skip,         0x02004AAC  @ ends the script and reloads the section
.equ    mark_seen,          0x0207DCD4  @ sets the scene's bit, writing the system save if it was new

@ patch: skip_cutscenes

        .org    0x020028E4
@ Opcode 0x23 sub 0, opening a block; r2 = the scene's bit in the system save.
@ was:  beq     0x02002916
        mov     r8, r8

        .org    0x020047F8
@ The mask the end of a script clears the flag byte with: the running bit, and now the skippable one.
@ was:  .word   0xFFFE
        .word   0xFFEE

        .org    0x020019A4
@ START reader (0x0200196C), the first of its two calls to the skip routine; r0 = the scene object.
@ was:  bl      scene_skip
        bl      skip_seen

        .org    0x020019BC
@ The second call, for the other handler object.
@ was:  bl      scene_skip
        bl      skip_seen

        .org    0x021A2DA0
@ r0 = the scene object (+3 the scene of the open block, 0xFF after the first skip of the frame),
@ r1 = the second argument of the skip routine; both reach the routine untouched.
skip_seen:
        push    {r0, r1, r4, lr}
        ldrb    r0, [r0, #3]
        cmp     r0, #0xFF
        beq     seen_done
        bl      mark_seen
seen_done:
        pop     {r0, r1}
        bl      scene_skip
        pop     {r4, pc}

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

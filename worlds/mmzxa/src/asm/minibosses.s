@ Mini-bosses that stay beaten (rom/minibosses.py).
@ Each mini-boss room has a handler that starts the fight when the player steps into its
@ rectangle, unless the flag the same handler sets when the mini-boss falls is already there.
@ Two of those flags are kept for good (230 and 231, Highway 3 and 2). The other six are area
@ flags, bits 1 to 6 of the byte at 0x02121274: level_enter (0x02001C44) clears flags 32 to 52
@ whenever the new level belongs to another area, which is why those mini-bosses are back on
@ every visit.
@ The option has two modes and each one hooks level_enter at its own site with its own cave,
@ at the same address since only one of them is ever written:
@   after_first_defeat  the call that clears the area flags goes through a cave that puts
@                       back the mini-boss flags that were set;
@   always              the store of the level word, which every load runs after its clears
@                       and before the room handler's first call, goes through a cave that
@                       sets all of them, the two kept flags included.
@ Flag 35 (bit 3), Tower of Verdure 2, is in neither mask: its mini-boss breaks the floors
@ that lead to the rooms below, so it has to be there on every visit.

        .thumb
        .global AREA_FLAGS_MASK
        .global SAVED_FLAGS_MASK

.equ    flags_clear_range,  0x0207E5E0
.equ    AREA_FLAGS,         0x02121274  @ flags 32 to 39
.equ    AREA_FLAGS_MASK,    0x76        @ the area flags of the mini-bosses skipped
.equ    SAVED_FLAGS_OFF,    0x18        @ from AREA_FLAGS to flags 224 to 231
.equ    SAVED_FLAGS_MASK,   0xC0        @ the kept flags of the mini-bosses skipped
.equ    LEVEL_CONTEXT,      0x0210BA4C  @ +0x14 the level word

@ patch: miniboss_keep

        .org    0x02001C9A
@ level_enter, on a change of area (r0 = 32, r1 = 53)
@ was:  bl      flags_clear_range
        bl      keep_flags

        .org    0x021A2920
@ r0, r1 = the range to clear; the mini-boss flags of the byte come back after the clear
keep_flags:
        push    {r4, r5, lr}
        ldr     r4, =AREA_FLAGS
        ldrb    r5, [r4]
        bl      flags_clear_range
        movs    r0, #AREA_FLAGS_MASK
        ands    r5, r0
        ldrb    r0, [r4]
        orrs    r0, r5
        strb    r0, [r4]
        pop     {r4, r5, pc}
        mov     r8, r8
        .pool

@ patch: miniboss_skip

        .org    0x02001CA8
@ level_enter, every load (r5 = the level word)
@ was:  ldr     r0, [pc, #0x78]         @ =LEVEL_CONTEXT
@ was:  str     r5, [r0, #0x14]
        bl      set_flags

        .org    0x021A2920
@ sets every mini-boss flag, then does what the call replaced
set_flags:
        ldr     r0, =AREA_FLAGS
        ldrb    r1, [r0]
        movs    r2, #AREA_FLAGS_MASK
        orrs    r1, r2
        strb    r1, [r0]
        ldrb    r1, [r0, #SAVED_FLAGS_OFF]
        movs    r2, #SAVED_FLAGS_MASK
        orrs    r1, r2
        strb    r1, [r0, #SAVED_FLAGS_OFF]
        ldr     r0, =LEVEL_CONTEXT
        str     r5, [r0, #0x14]
        bx      lr
        .pool

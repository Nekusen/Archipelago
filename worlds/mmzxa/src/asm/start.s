@ Clean start (rom/start.py).
@ The session state table at 0x020E7AB4 (one handler per state, indexed by the state's high
@ byte) names the routine that sets up a new game (0x02007694: time, flags, the player snapshot
@ and, per character, the first level, the spawn point and the state of the prologue mission)
@ as the handler of state 0, the New Game chosen in the title menu. The opening that plays by
@ itself after the boot runs that same routine through the handler of state 0xB (0x02006164),
@ so the routine stays as it is and the table entry points at a cave instead: it fixes the menu
@ choices to Normal and the character of the YAML, calls the routine, and then moves the start to
@ Hunter's Camp 1 with the prologue closed, the first mission offered and the doors of the camp
@ open, as the arrival scene would have left them. The player is in control from the first frame.

        .thumb
        .global new_game_character

.equ    new_game_init,      0x02007694

        .org    0x020E7AB4
@ State table, entry 0: the handler of the menu's New Game, called with r0 = session.
@ was:  .word   new_game_init + 1
        .word   new_game + 1            @ the cave, Thumb

        .org    0x021A28C0
new_game:
        push    {r4, r5, lr}
        adds    r4, r0, #0
        ldr     r1, [pc, #0x44]         @ lit_menu (the loads are written by hand: keystone relaxes labelled ones to Thumb-2)
        movs    r0, #1
        strb    r0, [r4, r1]            @ Normal
new_game_character:
        movs    r5, #0                  @ 0 Grey, 1 Ashe: the patch writes the character of the YAML over this immediate
        adds    r1, r1, #1
        strb    r5, [r4, r1]
        adds    r0, r4, #0
        bl      new_game_init
        ldr     r1, [pc, #0x38]         @ lit_body
        adds    r1, r4, r1
        ldr     r0, [pc, #0x38]         @ lit_level
        str     r0, [r1]                @ level word of the save body
        adds    r1, #0xe8               @ the checkpoint record: x, y, level word
        str     r0, [r1, #8]
        ldr     r0, [pc, #0x34]         @ lit_x
        str     r0, [r1]
        ldr     r0, [pc, #0x34]         @ lit_y
        str     r0, [r1, #4]
        subs    r1, #0xe4               @ the checkpoint flags
        movs    r2, #0x3b
        ldrb    r0, [r1, r2]
        movs    r3, #8
        orrs    r0, r3
        strb    r0, [r1, r2]            @ flag 475: the doors of the camp
        movs    r2, #0x49
        ldrb    r0, [r1, r2]
        movs    r3, #1
        orrs    r0, r3
        strb    r0, [r1, r2]            @ flag 584: the camp's Transerver works (Nana's introduction set it)
        adds    r1, #0x8f               @ mission 1; mission 2 and mission 3 follow
        movs    r0, #0xff
        strb    r0, [r1, r5]            @ the character's prologue: done
        movs    r0, #1
        strb    r0, [r1, #2]            @ the first mission: offered
        pop     {r4, r5, pc}
lit_menu:   .word 0x00000D12
lit_body:   .word 0x000028F0
lit_level:  .word 0x6404100A            @ Hunter's Camp 1
lit_x:      .word 0x000E8000            @ 3712 px
lit_y:      .word 0x00052000            @ 1312 px

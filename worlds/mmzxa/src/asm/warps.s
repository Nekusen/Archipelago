@ Warp points as checks (rom/warps.py). Only with the warpsanity option.
@ The warp point entity computes its flag as a base plus the level index, from three copies of
@ the base in its literal pools: the init (which decides whether the point is drawn as active),
@ the paid activation and the free one of Beginner. The map reads the same flag through literals
@ of its own, which stay. With the base moved to a byte range of the save block nothing else
@ uses, paying marks the point as bought, the check, while the map keeps waiting for the flag
@ the client sets when the item arrives.
@ Arrival at a point still for sale. With the base moved, the init of a point the player has not
@ bought picks its "for sale" state even when the player is arriving on it by transport, and only
@ the active state serves an arrival: the player keeps waiting for the beam that never comes. The
@ init's "for sale" branch now serves the arrival too (the active graphics hold the beam
@ animations), and when the beam ends the point goes back to "for sale" unless the flag says it
@ was bought.

        .thumb
        .global WARP_FLAG_BASE_BOUGHT

.equ    WARP_FLAG_BASE_VANILLA, 574     @ + level: the destination is open, which the map reads
.equ    WARP_FLAG_BASE_BOUGHT,  1696    @ + level: the point was paid for
.equ    entity_set_gfx,     0x02084F28  @ (entity, set, 1): graphics set of an entity

        .org    0x0206DF1C
@ was:  .word   WARP_FLAG_BASE_VANILLA  @ flag base of the paid activation and of the "already active" test
        .word   WARP_FLAG_BASE_BOUGHT

        .org    0x0206DFC4
@ was:  .word   WARP_FLAG_BASE_VANILLA  @ flag base of the free activation
        .word   WARP_FLAG_BASE_BOUGHT

        .org    0x0206EE04
@ was:  .word   WARP_FLAG_BASE_VANILLA  @ flag base read by the init
init_flag_base:
        .word   WARP_FLAG_BASE_BOUGHT

        .org    0x0206ED22
@ Init of the point (0x0206EC10), "for sale" branch; r4 = entity.
@ was:  movs    r0, #0xc
@ was:  strb    r0, [r4, #0x11]
        bl      arrival_init

        .org    0x0206DABE
@ End of the arrival state (state 0xE, 0x0206D9F8): the beam is over, the player is released; r4 = entity.
@ was:  movs    r0, #0xd
@ was:  strb    r0, [r4, #0x11]
        bl      arrival_exit

        .org    0x021A2800
arrival_init:
        push    {lr}
        movs    r0, #0xc
        strb    r0, [r4, #0x11]         @ for sale, as the displaced pair did
        ldr     r0, lit_player_ptr
        ldr     r0, [r0]
        ldr     r1, [r0, #0x60]
        ldr     r0, [r4, #0x60]
        subs    r1, r1, r0              @ player x - point x
        ldr     r0, lit_near
        cmp     r1, r0
        bhs     init_done               @ not standing on the point (unsigned, as the init tests it)
        ldr     r3, lit_save
        ldrb    r1, [r3, #0x13]
        movs    r0, #1
        adds    r2, r1, #0
        ands    r2, r2, r0
        beq     init_done               @ not arriving by transport
        bics    r1, r1, r0
        strb    r1, [r3, #0x13]         @ the arrival is being served
        ldr     r2, lit_arriving
        strb    r0, [r2]                @ arrival in progress: the player waits for it to clear
        ldr     r3, lit_scene_flags
        ldrb    r2, [r3, #0x16]
        movs    r0, #2
        orrs    r2, r2, r0
        strb    r2, [r3, #0x16]
        movs    r0, #0xe
        strb    r0, [r4, #0x11]         @ the arrival state
        adds    r0, r4, #0
        ldr     r1, lit_active_gfx
        movs    r2, #1
        bl      entity_set_gfx          @ the beam animations live in the active set
init_done:
        pop     {pc}
lit_player_ptr:     .word 0x02125F20
lit_near:           .word 0x3000
lit_save:           .word 0x021212D0
lit_arriving:       .word 0x02125EF0
lit_scene_flags:    .word 0x0210BB6C
lit_active_gfx:     .word 0x020F4494

        .org    0x021A2870
arrival_exit:
        push    {lr}
        ldrb    r0, [r4, #0x15]         @ level index
        ldr     r1, [pc, #0x2c]         @ lit_flag_base (written by hand: a register shift below makes keystone relax labelled loads to Thumb-2)
        ldr     r1, [r1]                @ the init's copy of the flag base
        adds    r0, r0, r1
        lsrs    r2, r0, #3
        ldr     r1, [pc, #0x28]         @ lit_flags
        ldrb    r1, [r1, r2]
        movs    r2, #7
        ands    r0, r0, r2
        movs    r2, #1
        lsls    r2, r2, r0
        ands    r1, r1, r2
        beq     exit_for_sale
        movs    r0, #0xd
        strb    r0, [r4, #0x11]         @ active, as before
        pop     {pc}
exit_for_sale:
        movs    r0, #0xc
        strb    r0, [r4, #0x11]         @ still for sale: the check stays reachable
        adds    r0, r4, #0
        movs    r1, #0
        movs    r2, #1
        bl      entity_set_gfx          @ the inactive look, as the init gives it
        pop     {pc}
        mov     r8, r8                  @ pad to a word
lit_flag_base:      .word init_flag_base
lit_flags:          .word 0x02121270

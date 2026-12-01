@ Refill cut guard (rom/pickups.py).
@ A weapon hit breaks a large refill into small pieces (the refill think's cut block: break sound,
@ one drop per piece through the enemy drop spawner FUN_02070f30, release). The hit test is
@ bit 0 and bit 16 of the entity's word +0xA0 (0x02070768); the block starts at 0x0207077A with
@ `movs r0, #0x28; bl play_sfx`. Roles 1, 2, 4 and 6 break (pieces per role at 0x020F4CEC, piece
@ types at 0x020F4E14, piece speeds at 0x020F4E4C); Model L's halberd and Model ZX's saber hit.
@ A refill standing for a pending location would vanish without its check, so the block's first
@ call goes through the cave: for a pending location the hit is forgotten (the record the block's
@ own hit_record_clear FUN_02084f08 zeroes: +0xA0, +0xA4, +0xA8) and the think continues on its
@ no-hit path; otherwise the sound plays and the vanilla cut follows.
@ The cave lives in the pickup table section and asks its `gate` (pickup_table.s).

        .thumb

.equ play_sfx,              0x0207B870  @ (id)
.equ refill_no_hit,         0x02070866  @ the refill think's path when the refill was not hit
.equ SFX_BREAK,             0x28

        .org    0x0207077C
@ Refill think (0x02070604), first call of the cut block after `movs r0, #0x28`; r5 = entity.
@ was:  bl      play_sfx
        bl      refill_cut

        .org    0x021A2570
refill_cut:                             @ replaces `bl play_sfx` (r5 = entity)
        push    {lr}
        movs    r0, r5
        ldr     r1, lit_gate
        blx     r1                      @ gate(ent): 1 while the location is pending
        cmp     r0, #0
        bne     pending
        movs    r0, #SFX_BREAK
        ldr     r1, lit_sfx
        blx     r1                      @ the displaced call: vanilla cut follows
        pop     {pc}
pending:
        movs    r0, #0
        movs    r1, #0xa0
        str     r0, [r5, r1]            @ forget the hit, as hit_record_clear does before releasing
        movs    r1, #0xa4
        str     r0, [r5, r1]
        movs    r1, #0xa8
        strb    r0, [r5, r1]
        pop     {r0}                    @ drop the return address
        ldr     r0, lit_no_hit
        bx      r0                      @ continue as if nothing had touched the refill
lit_gate:       .word pickup_gate + 1
lit_sfx:        .word play_sfx + 1
lit_no_hit:     .word refill_no_hit + 1

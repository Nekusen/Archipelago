@ Pickup mailbox (rom/pickups.py).
@ The animation-advance call of the refill think handler goes through the cave, which calls the
@ original and, when the entity was just collected, records the pickup in the `collected` bitmap
@ of the pickup table section (pickup_table.s), which the client polls. The think tests the same
@ two fields right after this call: bit 2 of its word +0xA0 (touched) and its word +0xCC (the
@ collider, the player) non-zero; both are already set when the call runs, and the think moves the
@ entity to its collected state in the same frame, so the cave sees each pickup exactly once.
@ The cave lives in the pickup table section and calls its `collect` (pickup_table.s).

        .thumb

.equ entity_anim_tick,      0x02087200  @ (ent, 0xFFFF): per-frame animation advance

        .org    0x0207060C
@ Prologue of the refill think handler (0x02070604); r5 = entity, r0 = entity, r1 = 0xFFFF.
@ was:  bl      entity_anim_tick
        bl      pickup_mailbox

        .org    0x021A2540
pickup_mailbox:
        push    {r4, lr}
        bl      entity_anim_tick        @ the displaced call, with the caller's r0 and r1
        movs    r0, #0xa0
        ldr     r0, [r5, r0]            @ entity +0xA0: hit record (bit 2 = touched by the player)
        lsrs    r0, r0, #3
        bcc     done                    @ bit 2 clear: not collected this frame
        movs    r0, #0xcc
        ldr     r0, [r5, r0]            @ entity +0xCC: collider pointer (the player)
        cmp     r0, #0
        beq     done
        movs    r0, r5
        ldr     r1, lit_collect
        blx     r1                      @ a drop without a spawn record has no entry: nothing recorded
done:   pop     {r4, pc}
        mov     r8, r8                  @ pad to a word
lit_collect:    .word pickup_collect + 1
